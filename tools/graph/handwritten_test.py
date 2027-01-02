#!/usr/bin/env python3
"""Tests for handwritten.py: python3 tools/graph/handwritten_test.py"""

import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import handwritten  # noqa: E402

MODULE = 'module(\n    name = "rules_x",\n    version = "1.0.0",\n)\n'
DOWNLOAD = "def _impl(rctx):\n    rctx.download_and_extract(url = rctx.attr.url)\n"
PLATFORM = "def _host(rctx):\n    return rctx.os.name.lower() + rctx.os.arch\n"
LAUNCHER = 'def _impl(ctx):\n    ctx.actions.write(output = ctx.outputs.out, content = "#!/bin/sh", is_executable = True)\n'
OWN_LOOKUP = '_RUN = """#!/usr/bin/env bash\nRUNFILES_DIR="${RUNFILES_DIR:-$0.runfiles}"\n"""\n'
BAZELS_LOOKUP = (
    "f=bazel_tools/tools/bash/runfiles/runfiles.bash\n"
    'source "${RUNFILES_DIR:-/dev/null}/$f" 2>/dev/null || source "$0.runfiles/$f"\n'
)
CONTRACT = "x_contract_test = rule(implementation = _impl, test = True)\n"


class HandwrittenTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = pathlib.Path(tmp.name) / "rules_x"
        self.repo.mkdir()
        self.git("init", "-q")

    def git(self, *args):
        identity = ["-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]
        subprocess.run(["git", "-C", str(self.repo), *identity, *args], check=True, capture_output=True)

    def commit(self, files):
        for path, text in {"MODULE.bazel": MODULE, **files}.items():
            target = self.repo / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", "x")

    def counts(self, files):
        self.commit(files)
        return {job: len(places) for job, places in handwritten.scan(self.repo)[1].items() if places}

    def test_counts_each_job(self):
        found = self.counts(
            {"a.bzl": DOWNLOAD + PLATFORM, "b.bzl": OWN_LOOKUP + LAUNCHER + CONTRACT, "run.sh": "cd $0.runfiles\n"}
        )
        self.assertEqual(found, {"download": 1, "platform": 1, "runfiles": 2, "launcher": 1, "contract": 1})

    def test_bazels_own_runfiles_library_is_not_by_hand(self):
        self.assertEqual(self.counts({"run.sh": BAZELS_LOOKUP, "a.bzl": f'_RUN = r"""{BAZELS_LOOKUP}"""\n'}), {})

    def test_comments_docs_and_tests_do_not_count(self):
        docs = '"""Like rctx.download(), with $0.runfiles."""\n# rctx.download(x)\ndef f():\n    """RUNFILES_DIR"""\n    return 1\n'
        self.assertEqual(self.counts({"a.bzl": docs, "tests/a.bzl": DOWNLOAD, "examples/b/run.sh": "$0.runfiles"}), {})

    def test_the_home_of_a_shared_part_may_do_it(self):
        self.assertEqual(self.counts({"MODULE.bazel": MODULE.replace("rules_x", "rules_github"), "a.bzl": DOWNLOAD}), {})
        module = MODULE.replace("rules_x", "tbzl_rules_jsonschema")
        self.assertEqual(self.counts({"MODULE.bazel": module, "a.bzl": CONTRACT}), {})

    def test_one_more_fails_and_says_what_to_use(self):
        self.commit({"a.bzl": DOWNLOAD})
        self.commit({"b.bzl": DOWNLOAD})
        _, failures, _ = handwritten.compare(self.repo, "HEAD^1")
        self.assertEqual(len(failures), 1)
        self.assertIn("(b.bzl:2)", failures[0])
        self.assertIn("rules_github", failures[0])

    def test_moving_or_removing_one_passes(self):
        self.commit({"a.bzl": DOWNLOAD})
        self.commit({"a.bzl": "", "b.bzl": "X = 1\n\n" + DOWNLOAD})
        self.assertEqual(handwritten.compare(self.repo, "HEAD^1")[1], [])
        self.commit({"b.bzl": ""})
        self.assertEqual(handwritten.compare(self.repo, "HEAD^1")[1], [])

    def test_a_launcher_is_only_noted(self):
        self.commit({})
        self.commit({"a.bzl": LAUNCHER})
        _, failures, notes = handwritten.compare(self.repo, "HEAD^1")
        self.assertEqual((failures, len(notes)), ([], 1))

    def test_an_exception_needs_a_reason(self):
        self.commit({})
        self.commit({"a.bzl": DOWNLOAD.replace("    rctx", "    # handwritten: signed addresses\n    rctx")})
        report, failures, _ = handwritten.compare(self.repo, "HEAD^1")
        self.assertEqual(failures, [])
        self.assertIn("Exception for download: a.bzl:3", report)
        self.commit({"a.bzl": DOWNLOAD.replace("    rctx", "    # handwritten:\n    rctx")})
        self.assertEqual(len(handwritten.compare(self.repo, "HEAD^1")[1]), 1)

    def test_a_new_repository_starts_at_zero(self):
        self.commit({"a.bzl": DOWNLOAD})
        self.assertEqual(len(handwritten.compare(self.repo, "HEAD^1")[1]), 1)

    def test_a_clone_without_the_parent_is_an_error(self):
        self.commit({})
        self.commit({"a.bzl": DOWNLOAD})
        shallow = self.repo.parent / "shallow"
        subprocess.run(["git", "clone", "-q", "--depth=1", f"file://{self.repo}", str(shallow)], check=True)
        with self.assertRaisesRegex(SystemExit, "fetch-depth"):
            handwritten.compare(shallow, "HEAD^1")

    def test_table(self):
        self.commit({"a.bzl": DOWNLOAD})
        self.assertIn("| rules_x | 1 |", handwritten.table(self.repo.parent, "HEAD"))


if __name__ == "__main__":
    unittest.main()
