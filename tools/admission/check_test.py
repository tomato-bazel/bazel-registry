#!/usr/bin/env python3
"""Tests for check.py: python3 tools/admission/check_test.py"""

import base64
import hashlib
import io
import json
import pathlib
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import check  # noqa: E402

URL = "https://github.com/tomato-bazel/rules_x/archive/refs/tags/v1.0.0.tar.gz"
MODULE = '"""rules_x"""\nmodule(\n    name = "rules_x",\n    version = "1.0.0",\n)\n'


def sri(data):
    return "sha256-" + base64.b64encode(hashlib.sha256(data).digest()).decode()


def tarball(module_bazel=MODULE, prefix="rules_x-1.0.0"):
    out = io.BytesIO()
    with tarfile.open(fileobj=out, mode="w:gz") as tar:
        entry = tarfile.TarInfo(f"{prefix}/MODULE.bazel")
        entry.size = len(module_bazel)
        tar.addfile(entry, io.BytesIO(module_bazel.encode()))
    return out.getvalue()


class AdmissionTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name)
        self.archive = tarball()
        self.runs = [{"name": "ci / rules gate", "status": "completed", "conclusion": "success"}]
        self.web = {URL: self.archive}
        patch = mock.patch.object(check, "request", self.request)
        patch.start()
        self.addCleanup(patch.stop)

    def request(self, url, headers=(), attempts=3):
        if url.startswith("https://api.github.com/"):
            return json.dumps({"check_runs": self.runs}).encode()
        if url not in self.web:
            raise check.Unavailable(f"HTTP 404 from {url}")
        return self.web[url]

    def tree(self, side, module_bazel=MODULE, versions=("1.0.0",), patches=None, **source):
        directory = self.tmp / side / "modules" / "rules_x" / "1.0.0"
        directory.mkdir(parents=True)
        (directory / "MODULE.bazel").write_text(module_bazel)
        body = {"url": URL, "integrity": sri(self.archive), "strip_prefix": "rules_x-1.0.0", **source}
        (directory / "source.json").write_text(json.dumps(body))
        (directory.parent / "metadata.json").write_text(json.dumps({"versions": list(versions)}))
        for name, text in (patches or {}).items():
            (directory / "patches").mkdir(exist_ok=True)
            (directory / "patches" / name).write_text(text)
        return directory

    def new(self, **kwargs):
        return check.check_new("rules_x/1.0.0", self.tree("head", **kwargs))

    def published(self, **kwargs):
        return check.check_published("rules_x/1.0.0", self.tree("base"), self.tree("head", **kwargs))

    def assertRefused(self, result, text):
        self.assertIn(text, "\n".join(result.errors))

    def test_good_version(self):
        result = self.new()
        self.assertEqual((result.errors, result.warnings), ([], []))

    def test_wrong_integrity(self):
        self.assertRefused(self.new(integrity=sri(b"other")), "integrity is")

    def test_missing_archive(self):
        self.web = {}
        self.assertRefused(self.new(), "can't be downloaded")

    def test_private_module_is_reported(self):
        result = self.new(url="https://github.com/fastverk/x/archive/refs/tags/v1.0.0.tar.gz")
        self.assertEqual(result.errors, [])
        self.assertIn("isn't public", result.warnings[0])

    def test_wrong_strip_prefix(self):
        self.assertRefused(self.new(strip_prefix="rules_x-v1.0.0"), "is strip_prefix right?")

    def test_edited_module_bazel(self):
        self.assertRefused(self.new(module_bazel=MODULE + "# edited\n"), "differs from the one in the archive")

    def test_wrong_version_declared(self):
        module = MODULE.replace("1.0.0", "0.9.0")
        self.archive = self.web[URL] = tarball(module)
        self.assertRefused(self.new(module_bazel=module), "declares rules_x 0.9.0")

    def test_not_in_metadata(self):
        self.assertRefused(self.new(versions=["0.9.0"]), "metadata.json does not list")

    def test_missing_source_json(self):
        directory = self.tree("head")
        (directory / "source.json").unlink()
        self.assertRefused(check.check_new("rules_x/1.0.0", directory), "source.json")

    def test_patches(self):
        diff = (
            "--- a/MODULE.bazel\n+++ b/MODULE.bazel\n@@ -3,3 +3,3 @@\n"
            '     name = "rules_x",\n-    version = "1.0.0",\n+    version = "1.0.0.tbzl.1",\n )\n'
            "--- a/other.bzl\n+++ b/other.bzl\n@@ -1 +1 @@\n-a\n+b\n"
        )
        upstream = {"p.patch": sri(diff.encode())}
        patched = MODULE.replace("1.0.0", "1.0.0.tbzl.1")
        directory = self.tree("ok", patched, patches={"p.patch": diff}, patch_strip=1) / "source.json"
        source = {**json.loads(directory.read_text()), "patches": upstream}
        result = check.Result("x")
        check.check_archive(directory.parent, source, result)
        self.assertEqual(result.errors, [])
        source["patches"] = {"p.patch": sri(b"other")}
        check.check_archive(directory.parent, source, result)
        self.assertRefused(result, "patches/p.patch does not have the integrity")

    def test_release_with_failed_gate(self):
        self.runs[0]["conclusion"] = "failure"
        self.assertRefused(self.new(), "`rules gate` did not pass")

    def test_release_without_gate_is_reported(self):
        self.runs = [{"name": "buildifier", "status": "completed", "conclusion": "failure"}]
        result = self.new()
        self.assertEqual(result.errors, [])
        self.assertIn("failing checks: buildifier", result.warnings[0])

    def test_published_version_is_final(self):
        self.assertRefused(self.published(module_bazel=MODULE + "\n"), "a published version changed (MODULE.bazel)")

    def test_published_integrity_is_final(self):
        self.assertRefused(self.published(integrity=sri(b"other")), "points at different content")

    def test_published_version_stays(self):
        result = check.check_published("rules_x/1.0.0", self.tree("base"), None)
        self.assertRefused(result, "yanked_versions")

    def test_repository_moved(self):
        moved = URL.replace("rules_x/", "rules_y/")
        self.web[moved] = self.archive
        self.assertEqual(self.published(url=moved).errors, [])

    def test_repository_moved_to_other_bytes(self):
        moved = URL.replace("rules_x/", "rules_y/")
        self.web[moved] = tarball(prefix="rules_y-1.0.0")
        self.assertRefused(self.published(url=moved), "integrity is")

    def test_exit_status(self):
        self.tree("head", integrity=sri(b"other"))
        (self.tmp / "base").mkdir()
        script = [sys.executable, check.__file__]
        both = ["--base", str(self.tmp / "base"), "--head", str(self.tmp / "base")]
        self.assertEqual(subprocess.run(script + both, capture_output=True).returncode, 0)
        with mock.patch.object(sys, "argv", ["check", "--all", "--head", str(self.tmp / "head")]):
            with mock.patch("builtins.print"):
                self.assertEqual(check.main(), 1)


if __name__ == "__main__":
    unittest.main()
