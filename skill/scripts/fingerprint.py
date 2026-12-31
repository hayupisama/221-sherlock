#!/usr/bin/env python3
"""Read-only fingerprints for a review: file hashes, repository id, commit.

Standard library only. Reads files; writes nothing; runs no other program.

Usage:
    python3 -I fingerprint.py hash <file> [<file> ...]
    python3 -I fingerprint.py repo <repository root>

`hash` prints a JSON list of {"path", "sha256"}.
`repo` prints a JSON object {"name", "commit", "repo_id"}. The remote URL is
never printed: only a hash of its normalised form is used, because a URL can
hold credentials. "commit" or "repo_id" is null when it cannot be read.

Exit code 0 on success, 2 on a usage error or an unreadable path.
"""

import hashlib
import json
import os
import re
import sys


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_dir(root):
    """Return the .git directory of a repository root, or None."""
    path = os.path.join(root, ".git")
    if os.path.isdir(path):
        return path
    if os.path.isfile(path):  # worktree or submodule: "gitdir: <path>"
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            line = handle.readline().strip()
        if line.startswith("gitdir:"):
            target = line[len("gitdir:"):].strip()
            if not os.path.isabs(target):
                target = os.path.join(root, target)
            if os.path.isdir(target):
                return target
    return None


def read_commit(gitdir):
    """Return the commit hash HEAD points to, or None."""
    try:
        with open(os.path.join(gitdir, "HEAD"), "r", encoding="utf-8") as handle:
            head = handle.read().strip()
    except OSError:
        return None
    if not head.startswith("ref:"):
        return head if re.fullmatch(r"[0-9a-f]{40,64}", head) else None
    ref = head[len("ref:"):].strip()
    common = gitdir
    commondir_file = os.path.join(gitdir, "commondir")
    if os.path.isfile(commondir_file):
        with open(commondir_file, "r", encoding="utf-8") as handle:
            common = os.path.normpath(os.path.join(gitdir, handle.read().strip()))
    for base in (gitdir, common):
        ref_path = os.path.join(base, *ref.split("/"))
        if os.path.isfile(ref_path):
            with open(ref_path, "r", encoding="utf-8") as handle:
                value = handle.read().strip()
            if re.fullmatch(r"[0-9a-f]{40,64}", value):
                return value
    packed = os.path.join(common, "packed-refs")
    if os.path.isfile(packed):
        with open(packed, "r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                parts = line.strip().split(" ")
                if len(parts) == 2 and parts[1] == ref:
                    return parts[0]
    return None


def read_origin_url(gitdir):
    """Return the URL of the remote named origin, or None."""
    common = gitdir
    commondir_file = os.path.join(gitdir, "commondir")
    if os.path.isfile(commondir_file):
        with open(commondir_file, "r", encoding="utf-8") as handle:
            common = os.path.normpath(os.path.join(gitdir, handle.read().strip()))
    try:
        with open(os.path.join(common, "config"), "r", encoding="utf-8", errors="replace") as handle:
            lines = handle.readlines()
    except OSError:
        return None
    in_origin = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("["):
            in_origin = re.fullmatch(r'\[remote\s+"origin"\]', stripped) is not None
            continue
        if in_origin:
            match = re.match(r"url\s*=\s*(.+)$", stripped)
            if match:
                return match.group(1).strip()
    return None


def normalise_url(url):
    """Reduce a remote URL to host/path: no scheme, no credentials, no .git."""
    value = url.strip()
    value = re.sub(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", "", value)  # scheme
    value = re.sub(r"^[^/@]*@", "", value)  # credentials or user
    value = re.sub(r"^([^/:]+):(?!\d+/)", r"\1/", value)  # scp-like host:path
    value = re.sub(r"^([^/:]+):\d+/", r"\1/", value)  # port
    value = value.rstrip("/")
    if value.endswith(".git"):
        value = value[:-4]
    return value.lower()


def repo_info(root):
    root = os.path.abspath(root)
    if not os.path.isdir(root):
        raise OSError("not a directory: %s" % root)
    name = os.path.basename(root.rstrip(os.sep))
    info = {"name": name, "commit": None, "repo_id": None}
    gitdir = git_dir(root)
    if gitdir is None:
        return info
    info["commit"] = read_commit(gitdir)
    url = read_origin_url(gitdir)
    if url:
        digest = hashlib.sha256(normalise_url(url).encode("utf-8")).hexdigest()[:12]
        safe = re.sub(r"[^A-Za-z0-9._-]", "-", name)
        info["repo_id"] = "%s-%s" % (safe, digest)
    return info


def main(argv):
    if len(argv) >= 3 and argv[1] == "hash":
        result = []
        for path in argv[2:]:
            try:
                result.append({"path": path, "sha256": sha256_file(path)})
            except OSError as error:
                sys.stderr.write("cannot read %s: %s\n" % (path, error.strerror))
                return 2
        sys.stdout.write(json.dumps(result) + "\n")
        return 0
    if len(argv) == 3 and argv[1] == "repo":
        try:
            sys.stdout.write(json.dumps(repo_info(argv[2])) + "\n")
        except OSError as error:
            sys.stderr.write("%s\n" % error)
            return 2
        return 0
    sys.stderr.write("usage: fingerprint.py hash <file>... | fingerprint.py repo <root>\n")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
