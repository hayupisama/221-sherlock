"""Tests for skill/scripts/fingerprint.py.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import hashlib
import io
import json
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "skill", "scripts"))

import fingerprint  # noqa: E402

COMMIT = "0123456789abcdef0123456789abcdef01234567"


def make_repo(parent, name, url, packed=False):
    root = os.path.join(parent, name)
    git = os.path.join(root, ".git")
    os.makedirs(os.path.join(git, "refs", "heads"))
    with open(os.path.join(git, "HEAD"), "w", encoding="utf-8") as handle:
        handle.write("ref: refs/heads/main\n")
    if packed:
        with open(os.path.join(git, "packed-refs"), "w", encoding="utf-8") as handle:
            handle.write("# pack-refs with: peeled fully-peeled sorted\n%s refs/heads/main\n" % COMMIT)
    else:
        with open(os.path.join(git, "refs", "heads", "main"), "w", encoding="utf-8") as handle:
            handle.write(COMMIT + "\n")
    if url is not None:
        with open(os.path.join(git, "config"), "w", encoding="utf-8") as handle:
            handle.write('[core]\n\tbare = false\n[remote "origin"]\n\turl = %s\n\tfetch = +refs/heads/*:refs/remotes/origin/*\n' % url)
    return root


class Hashing(unittest.TestCase):
    def test_file_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "a.txt")
            with open(path, "wb") as handle:
                handle.write(b"hello\n")
            self.assertEqual(fingerprint.sha256_file(path), hashlib.sha256(b"hello\n").hexdigest())

    def test_cli_hash_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "a.txt")
            with open(path, "wb") as handle:
                handle.write(b"x")
            out = io.StringIO()
            with redirect_stdout(out):
                code = fingerprint.main(["fingerprint.py", "hash", path])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out.getvalue())[0]["sha256"], hashlib.sha256(b"x").hexdigest())
            err = io.StringIO()
            with redirect_stderr(err):
                code = fingerprint.main(["fingerprint.py", "hash", os.path.join(tmp, "missing")])
            self.assertEqual(code, 2)


class Repository(unittest.TestCase):
    def test_commit_from_loose_and_packed_refs(self):
        with tempfile.TemporaryDirectory() as tmp:
            loose = make_repo(tmp, "loose", "https://example.com/acme/app.git")
            packed = make_repo(tmp, "packed", "https://example.com/acme/app.git", packed=True)
            self.assertEqual(fingerprint.repo_info(loose)["commit"], COMMIT)
            self.assertEqual(fingerprint.repo_info(packed)["commit"], COMMIT)

    def test_same_id_for_equivalent_urls(self):
        urls = [
            "https://example.com/acme/app.git",
            "https://user:secret-token@example.com/acme/app",
            "git@example.com:acme/app.git",
            "ssh://git@example.com/acme/App.git/",
        ]
        normalised = {fingerprint.normalise_url(url) for url in urls}
        self.assertEqual(normalised, {"example.com/acme/app"})

    def test_same_name_different_remote_gives_different_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = make_repo(os.path.join(tmp, "x"), "app", "https://example.com/acme/app.git")
            second = make_repo(os.path.join(tmp, "y"), "app", "https://example.com/other/app.git")
            self.assertNotEqual(fingerprint.repo_info(first)["repo_id"], fingerprint.repo_info(second)["repo_id"])

    def test_output_never_contains_url_or_credentials(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = make_repo(tmp, "app", "https://user:secret-token@example.com/acme/app.git")
            out = io.StringIO()
            with redirect_stdout(out):
                code = fingerprint.main(["fingerprint.py", "repo", root])
            self.assertEqual(code, 0)
            text = out.getvalue()
            self.assertNotIn("secret-token", text)
            self.assertNotIn("example.com", text)
            self.assertRegex(json.loads(text)["repo_id"], r"^app-[0-9a-f]{12}$")

    def test_no_remote_and_no_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            no_remote = make_repo(tmp, "noremote", None)
            info = fingerprint.repo_info(no_remote)
            self.assertEqual(info["commit"], COMMIT)
            self.assertIsNone(info["repo_id"])
            plain = os.path.join(tmp, "plain")
            os.makedirs(plain)
            info = fingerprint.repo_info(plain)
            self.assertIsNone(info["commit"])
            self.assertIsNone(info["repo_id"])


if __name__ == "__main__":
    unittest.main()
