"""Verify an exact library inventory for a coordinated read-only worker group."""

import hashlib
import os
from pathlib import Path

from ..common import digest, file_hash


def check_inventory(base, roots, expected, guard):
    """Rehash regular library members, matching the existing producer inventory.

    The caller owns the immutable environment and excludes concurrent writers.
    Invoke before and after the group, with each Lean mount read-only, and
    publish staged output only after the final check succeeds.
    """
    base = Path(base)
    actual = {}
    guard()
    for root in map(Path, roots):
        if not root.is_dir() or not root.is_relative_to(base):
            raise ValueError("unexpected environment root")
        guard()
        for index, path in enumerate(root.rglob("*")):
            if index % 4096 == 0:
                guard()
            if path.is_file() and not path.is_symlink():
                relative = str(path.relative_to(base))
                if relative in actual:
                    raise ValueError("overlapping environment roots")
                actual[relative] = file_hash(path)
    if actual != expected:
        raise ValueError("environment inventory drift")
    return dict(library=digest(actual), count=len(actual))


def check_inventory_scandir(base, roots, expected, guard, *, reuse_buffer=False):
    """Experimental exact inventory rehash with fewer per-entry filesystem calls.

    Retain the full path set and content SHA-256 checks, including detection
    of extra files. Directory symlinks are not followed, regular-file
    symlinks are not hashed, and overlapping roots remain an error.
    """
    base = Path(base)
    actual = {}
    buffer = memoryview(bytearray(1024 * 1024)) if reuse_buffer else None
    guard()
    for root in map(Path, roots):
        if not root.is_dir() or not root.is_relative_to(base):
            raise ValueError("unexpected environment root")
        relative_root = root.relative_to(base)
        prefix = "" if relative_root == Path(".") else str(relative_root) + "/"
        pending = [(root, prefix)]
        visited = 0
        guard()
        while pending:
            directory, relative_directory = pending.pop()
            with os.scandir(directory) as entries:
                for entry in entries:
                    if visited % 4096 == 0:
                        guard()
                    visited += 1
                    relative = relative_directory + entry.name
                    if entry.is_dir(follow_symlinks=False):
                        pending.append((entry.path, relative + "/"))
                    elif entry.is_file(follow_symlinks=False):
                        if relative in actual:
                            raise ValueError("overlapping environment roots")
                        if buffer is None:
                            actual[relative] = file_hash(entry.path)
                            continue
                        hasher = hashlib.sha256()
                        with open(entry.path, "rb", buffering=0) as stream:
                            while count := stream.readinto(buffer):
                                hasher.update(buffer[:count])
                        actual[relative] = hasher.hexdigest()
    if actual != expected:
        raise ValueError("environment inventory drift")
    return dict(library=digest(actual), count=len(actual))
