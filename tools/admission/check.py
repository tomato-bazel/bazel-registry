#!/usr/bin/env python3
"""Check the module versions a pull request publishes.

A version in this registry is a promise: this URL serves these bytes, and they
are module X at version Y. `rels release` computes that once, on the machine of
whoever publishes. Nothing looked at it again until now, so a wrong hash or a
moved tag was found by the first person whose build broke.

For every version directory that is new in the pull request:

  * metadata.json lists it, and MODULE.bazel declares that name and version;
  * the archive downloads and has the recorded integrity;
  * the archive's own MODULE.bazel, with any patches applied, is the one here;
  * the checks on the released commit are reported (see RELEASE_CHECK).

For every version that was already published:

  * MODULE.bazel, patches and integrity never change, and it is never removed.
    A lockfile somewhere points at it. Publish a new version, and add the bad
    one to `yanked_versions` in metadata.json. The rest of source.json may
    change, for a repository that moved, if it still leads to the same bytes.

Usage:
  check.py --base <registry tree> --head <registry tree> [--summary FILE]
  check.py --all  --head <registry tree>      # every version, for an audit

Standard library only. `git` applies the patches. Set GITHUB_TOKEN to raise the
limit on reading check results; it is never sent with an archive download.
"""

import argparse
import ast
import base64
import concurrent.futures
import dataclasses
import hashlib
import io
import json
import os
import pathlib
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

# The rules are public, so their archives have to download without credentials.
# Some other modules here are private; those are reported, not refused.
PUBLIC = re.compile(r"^https://github\.com/tomato-bazel/rules_")

# The one check every rules repository reports (setup-tbzl's rules-ci workflow).
# A release whose commit has it, and where it did not pass, is refused. Without
# it the release is only reported, until every repository runs the workflow.
RELEASE_CHECK = "rules gate"

MAX_ARCHIVE = 512 * 1024 * 1024
TAG_ARCHIVE = re.compile(r"^https://github\.com/([^/]+)/([^/]+)/archive/refs/tags/(.+)\.(?:tar\.gz|zip)$")


@dataclasses.dataclass
class Result:
    version: str
    errors: list = dataclasses.field(default_factory=list)
    warnings: list = dataclasses.field(default_factory=list)


class Unavailable(Exception):
    """The archive can't be read without credentials, or isn't there."""


def versions(root):
    """{"name/version": directory} for every published version in a tree."""
    return {
        f"{d.parent.name}/{d.name}": d
        for d in sorted((root / "modules").glob("*/*"))
        if d.is_dir()
    }


def files(directory):
    return {
        str(p.relative_to(directory)): p.read_bytes()
        for p in sorted(directory.rglob("*"))
        if p.is_file()
    }


def sri_matches(data, integrity):
    """Whether data has one of the hashes in a subresource integrity string."""
    for item in integrity.split():
        algorithm, _, digest = item.partition("-")
        if algorithm in ("sha256", "sha384", "sha512"):
            if base64.b64encode(hashlib.new(algorithm, data).digest()).decode() == digest:
                return True
    return False


def request(url, headers=(), attempts=3):
    for attempt in range(attempts):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "registry-admission", **dict(headers)})
            with urllib.request.urlopen(req, timeout=60) as response:
                data = response.read(MAX_ARCHIVE + 1)
            if len(data) > MAX_ARCHIVE:
                raise Unavailable(f"{url} is larger than {MAX_ARCHIVE} bytes")
            return data
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise Unavailable(f"HTTP {error.code} from {url}") from error
            problem = error
        except (urllib.error.URLError, TimeoutError, ConnectionError) as error:
            problem = error
        if attempt + 1 < attempts:
            time.sleep(2 ** attempt * 2)
    raise Unavailable(f"{url}: {problem}")


def member(archive, name):
    """One file out of a tar or zip archive, without unpacking the rest."""
    if zipfile.is_zipfile(io.BytesIO(archive)):
        with zipfile.ZipFile(io.BytesIO(archive)) as z:
            return z.read(name) if name in z.namelist() else None
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:*") as tar:
        for entry in tar:
            if entry.isfile() and os.path.normpath(entry.name) == os.path.normpath(name):
                return tar.extractfile(entry).read()
    return None


def patched(module_bazel, patches, strip):
    """MODULE.bazel after the registry's patches. Hunks for other files are skipped."""
    with tempfile.TemporaryDirectory() as tmp:
        target = pathlib.Path(tmp, "MODULE.bazel")
        target.write_bytes(module_bazel)
        for name, body in patches:
            done = subprocess.run(
                ["git", "apply", f"-p{strip}", "--include=MODULE.bazel", "-"],
                cwd=tmp,
                input=body,
                capture_output=True,
                env={**os.environ, "GIT_CEILING_DIRECTORIES": str(pathlib.Path(tmp).parent)},
            )
            if done.returncode:
                raise ValueError(f"patch {name} does not apply: {done.stderr.decode().strip()}")
        return target.read_bytes()


def declared(module_bazel):
    """(name, version) from the module() call."""
    for node in ast.walk(ast.parse(module_bazel)):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "module":
            args = {k.arg: k.value.value for k in node.keywords if isinstance(k.value, ast.Constant)}
            return args.get("name"), args.get("version")
    return None, None


def check_archive(directory, source, result):
    """The recorded URL serves the recorded bytes, and they hold this MODULE.bazel."""
    url = source["url"]
    if not url.startswith("https://"):
        result.errors.append(f"url is not https: {url}")
        return
    try:
        archive = request(url)
    except Unavailable as error:
        if PUBLIC.match(url):
            result.errors.append(f"archive can't be downloaded without credentials: {error}")
        else:
            result.warnings.append(f"archive not checked, it isn't public: {error}")
        return

    if not sri_matches(archive, source["integrity"]):
        actual = base64.b64encode(hashlib.sha256(archive).digest()).decode()
        result.errors.append(f"integrity is {source['integrity']}, but {url} serves sha256-{actual}")
        return

    path = os.path.join(source.get("strip_prefix", ""), "MODULE.bazel")
    try:
        inside = member(archive, path)
    except (tarfile.TarError, zipfile.BadZipFile, EOFError) as error:
        result.errors.append(f"archive can't be read: {error}")
        return
    if inside is None:
        result.errors.append(f"archive has no {path}; is strip_prefix right?")
        return

    patches = []
    for name, integrity in source.get("patches", {}).items():
        file = directory / "patches" / name
        if not file.is_file():
            result.errors.append(f"patches/{name} is in source.json but not in the registry")
            return
        body = file.read_bytes()
        if not sri_matches(body, integrity):
            result.errors.append(f"patches/{name} does not have the integrity in source.json")
            return
        patches.append((name, body))
    try:
        expected = patched(inside, patches, source.get("patch_strip", 0))
    except ValueError as error:
        result.errors.append(str(error))
        return
    if expected != (directory / "MODULE.bazel").read_bytes():
        result.errors.append("MODULE.bazel differs from the one in the archive")


def check_release(source, result):
    """What CI said about the commit that was released."""
    match = TAG_ARCHIVE.match(source["url"])
    if not match:
        return
    owner, repo, tag = match.groups()
    token = os.environ.get("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        runs = json.loads(request(
            f"https://api.github.com/repos/{owner}/{repo}/commits/{tag}/check-runs?per_page=100",
            headers.items(),
        ))["check_runs"]
    except (Unavailable, KeyError, ValueError) as error:
        result.warnings.append(f"check results of the released commit can't be read: {error}")
        return

    # A reusable workflow's job is named "<caller job> / rules gate".
    gate = [r for r in runs if r["name"].split(" / ")[-1] == RELEASE_CHECK]
    if gate:
        if not any(r["conclusion"] == "success" for r in gate):
            states = ", ".join(sorted({r["conclusion"] or r["status"] for r in gate}))
            result.errors.append(f"`{RELEASE_CHECK}` did not pass on the released commit ({states})")
        return
    failed = sorted({r["name"] for r in runs if r["conclusion"] in ("failure", "timed_out", "cancelled")})
    if failed:
        result.warnings.append("released commit has failing checks: " + ", ".join(failed))
    elif not runs:
        result.warnings.append("released commit has no checks at all")


def check_new(key, directory, release=True):
    result = Result(key)
    name, version = key.split("/")
    try:
        source = json.loads((directory / "source.json").read_bytes())
        module_bazel = (directory / "MODULE.bazel").read_text()
        metadata = json.loads((directory.parent / "metadata.json").read_bytes())
        missing = [k for k in ("url", "integrity") if not source.get(k)]
        if missing:
            result.errors.append("source.json has no " + " and no ".join(missing))
            return result
    except (OSError, ValueError) as error:
        result.errors.append(str(error).replace(str(directory.parent.parent) + "/", ""))
        return result

    if version not in metadata.get("versions", []):
        result.errors.append("metadata.json does not list this version, so Bazel's tools won't find it")
    try:
        found = declared(module_bazel)
    except SyntaxError as error:
        result.errors.append(f"MODULE.bazel can't be parsed: {error}")
    else:
        if found != (name, version):
            result.errors.append(f"MODULE.bazel declares {found[0]} {found[1]}")
    check_archive(directory, source, result)
    if release:
        check_release(source, result)
    return result


def check_published(key, before, after):
    """A version that consumers may already use."""
    result = Result(key)
    if after is None:
        result.errors.append("a published version was removed; add it to yanked_versions instead")
        return result
    old, new = files(before), files(after)
    changed = sorted(n for n in old.keys() | new.keys() if old.get(n) != new.get(n))
    if changed != ["source.json"]:
        result.errors.append(f"a published version changed ({', '.join(changed)}); publish a new one")
        return result
    was, now = json.loads(old["source.json"]), json.loads(new["source.json"])
    if any(was.get(k) != now.get(k) for k in ("integrity", "patches", "patch_strip")):
        result.errors.append("a published version points at different content; publish a new one")
        return result
    check_archive(after, now, result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--head", type=pathlib.Path, required=True)
    parser.add_argument("--base", type=pathlib.Path)
    parser.add_argument("--all", action="store_true", help="check every version, not only new ones")
    parser.add_argument("--summary", type=pathlib.Path, help="append a markdown summary to this file")
    args = parser.parse_args()
    if bool(args.base) == args.all:
        parser.error("give either --base or --all")

    head = versions(args.head)
    base = versions(args.base) if args.base else {}
    jobs = []
    with concurrent.futures.ThreadPoolExecutor(8) as pool:
        for key, directory in head.items():
            if key not in base:
                jobs.append(pool.submit(check_new, key, directory, not args.all))
            elif files(base[key]) != files(directory):
                jobs.append(pool.submit(check_published, key, base[key], directory))
        for key in base.keys() - head.keys():
            jobs.append(pool.submit(check_published, key, base[key], None))
        results = sorted((job.result() for job in jobs), key=lambda r: r.version)

    lines = [f"## Published versions: {len(results)} checked", ""]
    for result in results:
        mark = "failed" if result.errors else "ok"
        lines.append(f"- `{result.version}`: {mark}")
        lines += [f"  - {e}" for e in result.errors]
        lines += [f"  - note: {w}" for w in result.warnings]
    report = "\n".join(lines) + "\n"
    print(report)
    if args.summary:
        with args.summary.open("a") as f:
            f.write(report + "\n")
    if os.environ.get("GITHUB_ACTIONS"):
        for result in results:
            for level, messages in (("error", result.errors), ("warning", result.warnings)):
                for message in messages:
                    print(f"::{level} title={result.version}::{message}")
    return 1 if any(r.errors for r in results) else 0


if __name__ == "__main__":
    sys.exit(main())
