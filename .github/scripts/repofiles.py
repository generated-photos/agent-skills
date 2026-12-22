"""Which files the plugin ships, and with what mode.

The checkers read "the tracked files". In CI and in any clone that is `git ls-files`. Before the
first commit there is no git checkout, and the drafts still have to be checkable, so this module
falls back to the files on disk, minus what `.gitignore` leaves out. The fallback is a stand-in for
the draft stage only: once the folder is a checkout of its own repository, git is the one answer.

Standard library only.
"""

import fnmatch
import os
import subprocess
from pathlib import Path


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, encoding="utf-8")


def in_checkout(repo):
    """True when `repo` is the top level of a git work tree, not a folder inside someone else's."""
    out = _git(repo, "rev-parse", "--show-toplevel")
    return out.returncode == 0 and Path(out.stdout.strip()).resolve() == Path(repo).resolve()


def _patterns(repo):
    path = Path(repo) / ".gitignore"
    if not path.is_file():
        return []
    lines = (line.strip() for line in path.read_text(encoding="utf-8").splitlines())
    return [line for line in lines if line and not line.startswith("#")]


def _ignored(rel, patterns):
    parts = rel.split("/")
    for pattern in patterns:
        name = pattern.strip("/")
        if pattern.startswith("/"):
            if rel == name or rel.startswith(name + "/"):
                return True
        elif pattern.endswith("/"):
            if any(fnmatch.fnmatch(part, name) for part in parts[:-1]):
                return True
        elif any(fnmatch.fnmatch(part, name) for part in parts):
            return True
    return False


def _walk(repo):
    patterns = _patterns(repo)
    found = []
    for root, dirs, files in os.walk(repo):
        rel_root = Path(root).relative_to(repo).as_posix()
        dirs[:] = [d for d in dirs if d != ".git"
                   and not _ignored((d if rel_root == "." else f"{rel_root}/{d}") + "/x", patterns)]
        for name in files + [d for d in dirs if os.path.islink(os.path.join(root, d))]:
            rel = name if rel_root == "." else f"{rel_root}/{name}"
            if not _ignored(rel, patterns):
                found.append(rel)
    return sorted(found)


def tracked_files(repo):
    """Every shipped path, relative to `repo`, with forward slashes."""
    if in_checkout(repo):
        out = _git(repo, "ls-files", "-z").stdout
        return [p for p in out.split("\0") if p]
    return _walk(repo)


def modes(repo):
    """{path: git mode}: `100644` for a regular file, `120000` for a symlink."""
    if in_checkout(repo):
        out = _git(repo, "ls-files", "-s", "-z").stdout
        return dict((line.split("\t", 1)[1], line.split(" ", 1)[0])
                    for line in out.split("\0") if "\t" in line)
    return {rel: "120000" if os.path.islink(Path(repo) / rel) else "100644"
            for rel in _walk(repo)}
