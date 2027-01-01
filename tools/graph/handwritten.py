#!/usr/bin/env python3
"""Count the jobs a rules repository does by hand although a shared part exists.

  download   a repository rule fetches a tool itself
  platform   a function works out the host's operating system or processor
  runfiles   a shell script finds its runfiles without Bazel's own library
  contract   a rule compares generated code with a contract
  launcher   a rule writes an executable script (only counted, see SHARED)

With --base it is a ratchet: it fails when a job is done by hand in more places
than at that commit. A repository's first commit has no parent, so it starts at
zero. Files for tests and examples don't count.

Where the shared part really doesn't fit, a comment on the line, or right above
it, makes an exception. A shell script can have it on any line:

  # handwritten: <why the shared part doesn't fit>

Pure stdlib. It reads committed files and runs nothing from the repository.
Usage:
  handwritten.py --repo <clone> --base HEAD^1     what CI runs for a pull request
  handwritten.py --repos-root <dir of clones>     one table for all of them
"""

import argparse
import ast
import collections
import os
import pathlib
import re
import subprocess
import sys
import warnings

from graph import MOD, RULES

# Job -> (what to use instead, or None while there is nothing, its home). A job
# without a shared part is counted and never fails.
SHARED = {
    "download": ("rules_github for a GitHub release, or Bazel's http_archive and http_file", "rules_github"),
    "platform": ("repo_utils.platform from @bazel_lib//lib:repo_utils.bzl", "rules_github"),
    "runfiles": ("BASH_RLOCATION_FUNCTION from @bazel_lib//lib:paths.bzl", None),
    "contract": ("jsonschema_plugin_contract_test from rules_jsonschema", "rules_jsonschema"),
    "launcher": (None, None),
}
SCRIPTS = (".sh", ".bash", ".sh.tpl", ".sh.tmpl", ".sh.template")
NOT_COUNTED = {"test", "tests", "testdata", "example", "examples", "e2e", "node_modules", "third_party", "vendor"}
LOOKUP = re.compile(r"RUNFILES_DIR|RUNFILES_MANIFEST_FILE|\$\{?0\}?\.runfiles")
LIBRARY = re.compile(r"(bash|shell)/runfiles/runfiles\.bash")
EXCEPTION = re.compile(r"#\s*handwritten:\s*\S")


def git(repo, *args, stdin=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=stdin, capture_output=True, check=True).stdout


def files(repo, commit):
    """{path: text} of the files at a commit that can contain one of the jobs."""
    paths = {}
    for entry in git(repo, "ls-tree", "-rz", commit).decode(errors="replace").split("\0"):
        if not entry:
            continue
        meta, path = entry.split("\t", 1)
        mode, kind, blob = meta.split()
        wanted = path == "MODULE.bazel" or path.endswith((".bzl", *SCRIPTS))
        if kind == "blob" and mode != "120000" and wanted and not NOT_COUNTED & set(path.split("/")[:-1]):
            paths[path] = blob
    data, out, at = git(repo, "cat-file", "--batch", stdin="\n".join(paths.values()).encode()), {}, 0
    for path in paths:
        end = data.index(b"\n", at)
        size = int(data[at:end].split()[2])
        out[path] = data[end + 1 : end + 1 + size].decode(errors="replace")
        at = end + 1 + size + 1
    return out


def jobs_in_bzl(text):
    """(job, line) for each place in a Starlark file."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)  # Starlark and Python differ on "\\c"
        tree = ast.parse(text)
    for statement in tree.body:
        docs = {
            id(node.body[0].value)
            for node in ast.walk(statement)
            if isinstance(node, ast.FunctionDef) and isinstance(node.body[0], ast.Expr)
        }
        if isinstance(statement, ast.Expr):
            docs.add(id(statement.value))
        strings = [
            node
            for node in ast.walk(statement)
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs
        ]
        lookups = [s for s in strings if LOOKUP.search(s.value)]
        if lookups and not any(LIBRARY.search(s.value) for s in strings):
            yield "runfiles", statement.lineno
        if (
            isinstance(statement, ast.Assign)
            and isinstance(statement.value, ast.Call)
            and ast.unparse(statement.value.func) == "rule"
            and ast.unparse(statement.targets[0]).endswith("contract_test")
        ):
            yield "contract", statement.lineno
        for node in ast.walk(statement):
            if isinstance(node, ast.FunctionDef):
                if any(
                    isinstance(n, ast.Attribute)
                    and n.attr in ("name", "arch")
                    and isinstance(n.value, ast.Attribute)
                    and n.value.attr == "os"
                    for n in ast.walk(node)
                ):
                    yield "platform", node.lineno
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Attribute) and node.func.attr in ("download", "download_and_extract"):
                    yield "download", node.lineno
                if any(
                    k.arg == "is_executable" and isinstance(k.value, ast.Constant) and k.value.value is True
                    for k in node.keywords
                ):
                    yield "launcher", node.lineno


def scan(repo, commit="HEAD"):
    """(module name, {job: [place]}, [place with an exception])."""
    places, exceptions, name = collections.defaultdict(list), [], pathlib.Path(repo).resolve().name
    for path, text in sorted(files(repo, commit).items()):
        lines = text.splitlines()
        if path == "MODULE.bazel":
            module = MOD.search(text)
            name = module.group(1) if module else name
        elif path.endswith(".bzl"):
            try:
                found = sorted(set(jobs_in_bzl(text)))
            except SyntaxError as error:
                print(f"{path}: not read, {error}", file=sys.stderr)
                continue
            for job, line in found:
                excepted = any(EXCEPTION.search(near) for near in lines[max(0, line - 2) : line])
                (exceptions if excepted else places[job]).append((job, path, line))
        elif LOOKUP.search(text) and not LIBRARY.search(text):
            line = next(i for i, t in enumerate(lines, 1) if LOOKUP.search(t))
            (exceptions if EXCEPTION.search(text) else places["runfiles"]).append(("runfiles", path, line))
    plain = name.removeprefix("tbzl_")
    return name, {job: places[job] for job, (_, home) in SHARED.items() if home != plain}, exceptions


def parent(repo, base):
    """The commit to compare with, or None for the first commit of a repository."""
    if base == "HEAD^1" and b"\nparent " not in git(repo, "cat-file", "commit", "HEAD").split(b"\n\n")[0]:
        return None
    found = subprocess.run(
        ["git", "-C", str(repo), "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"], capture_output=True
    )
    if found.returncode:
        sys.exit(f"{base} is not in this clone. Check out with fetch-depth: 2")
    return found.stdout.decode().strip()


def compare(repo, base):
    """(report, [failure], [note]) for a repository against an earlier commit of it."""
    name, now, exceptions = scan(repo)
    commit = parent(repo, base)
    before = scan(repo, commit)[1] if commit else {}
    rows, failures, notes = [], [], []
    for job, (instead, _) in SHARED.items():
        old, new = len(before.get(job, [])), len(now.get(job, []))
        rows.append(f"| {job} | {old} | {new} |")
        if new > old:
            known = {(path, line) for _, path, line in before.get(job, [])}
            where = ", ".join(f"{p}:{l}" for _, p, l in now[job] if (p, l) not in known)
            text = f"{job}: {new} places do this by hand, {old} before ({where})."
            if instead:
                failures.append(f"{text} Use {instead}, or explain why not in a `# handwritten:` comment.")
            else:
                notes.append(f"{text} There is no shared part for this yet.")
    report = [f"## Written by hand in {name}", "", "| Job | Before | Now |", "|---|---|---|", *rows, ""]
    report += [f"- {item}" for item in failures + notes]
    report += [f"- Exception for {job}: {path}:{line}" for job, path, line in exceptions]
    return "\n".join(report) + "\n", failures, notes


def table(root, commit):
    """One line for each rules repository under root, most places first."""
    rows = []
    for repo in sorted(p.parent for p in pathlib.Path(root).glob("*/.git")):
        name, now, exceptions = scan(repo, commit)
        if name.startswith(RULES):
            rows.append((name, [len(now.get(job, [])) for job in SHARED], len(exceptions)))
    rows.sort(key=lambda row: (-sum(row[1]), row[0]))
    out = ["| Rule set | " + " | ".join(SHARED) + " | exceptions |", "|---|" + "---|" * (len(SHARED) + 1)]
    out += [f"| {name} | " + " | ".join(str(c or "") for c in counts) + f" | {e or ''} |" for name, counts, e in rows if sum(counts) or e]
    totals = [sum(row[1][i] for row in rows) for i in range(len(SHARED))]
    repositories = [sum(1 for row in rows if row[1][i]) for i in range(len(SHARED))]
    out += ["| **Places** | " + " | ".join(map(str, totals)) + f" | {sum(row[2] for row in rows)} |"]
    out += ["| **Repositories** | " + " | ".join(map(str, repositories)) + f" | {sum(1 for row in rows if row[2])} |"]
    return f"{len(rows)} rule sets. Those without an entry do none of this by hand.\n\n" + "\n".join(out) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--repo", type=pathlib.Path)
    which.add_argument("--repos-root", type=pathlib.Path)
    parser.add_argument("--base", default="HEAD^1")
    parser.add_argument("--commit", default="HEAD", help="for --repos-root, the commit to read in each clone")
    parser.add_argument("--summary", type=pathlib.Path)
    args = parser.parse_args()

    failures, notes = [], []
    if args.repo:
        text, failures, notes = compare(args.repo, args.base)
    else:
        text = table(args.repos_root, args.commit)
    print(text)
    if args.summary:
        with args.summary.open("a") as f:
            f.write(text + "\n")
    if os.environ.get("GITHUB_ACTIONS"):
        for item in failures:
            print(f"::error title=Written by hand::{item}")
        for item in notes:
            print(f"::warning title=Written by hand::{item}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
