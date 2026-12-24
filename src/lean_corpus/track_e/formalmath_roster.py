"""Reproduce a pinned upstream assignment only inside the isolated custodian.

The caller independently pins the archive, revision, assignment and module
digest. Never infer the assignment from the hash split. No archive member is
executed, extracted to disk or returned in a diagnostic.
"""
from hashlib import sha1, sha256
import io
import json
import re
import tarfile

from .formalmath_admission import pin, require


def source_tree(archive, *, archive_pin, revision, count, guard):
    """Return the internal path to Git blob mapping for the locked Mathlib tree."""
    guard()
    require(pin(archive_pin) and sha256(archive).hexdigest() == archive_pin
            and re.fullmatch("[0-9a-f]{40}", revision) and type(count) is int
            and count > 0, "archive binding")
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r|gz") as package:
        for i, item in enumerate(package):
            if i % 128 == 0:
                guard()
            prefix, _, path = item.name.partition("/")
            require(prefix == "mathlib4-" + revision, "source revision")
            if not path.startswith("Mathlib/") or not path.endswith(".lean"):
                continue
            require(item.isfile() and not item.mode & 0o111
                    and all(p not in ("", ".", "..") for p in path.split("/"))
                    and not any(c in path for c in "\x00\r\n\\")
                    and path not in result and len(result) < count
                    and 0 <= item.size <= 16 * 1024**2, "source member")
            data = package.extractfile(item).read(item.size + 1)
            require(len(data) == item.size, "truncated source")
            # Git's object format and the historical partition both use SHA-1.
            header = f"blob {len(data)}\0".encode()
            result[path] = sha1(header + data, usedforsecurity=False).hexdigest()
    require(len(result) == count, "tree coverage")
    guard()
    return result


def module_list(tree, assignment, *, assignment_pin, modules_pin,
                assigned_count, reference_count, guard):
    """Reproduce exact module bytes in memory. Nothing here grants eligibility."""
    guard()
    require(pin(assignment_pin) and pin(modules_pin)
            and 0 < len(assignment) <= 4 * 1024**2
            and sha256(assignment).hexdigest() == assignment_pin, "assignment pin")
    rows = json.loads(assignment)
    require(type(rows) is list and type(assigned_count) is type(reference_count) is int
            and len(rows) == assigned_count > 0 and reference_count > 0
            and len(tree) == assigned_count + reference_count, "assignment coverage")
    pending = set(tree)
    for i, row in enumerate(rows):
        if i % 128 == 0:
            guard()
        require(type(row) is list and len(row) == 3, "assignment shape")
        path, blob, commitment = row
        require(isinstance(path, str) and path in pending and tree[path] == blob
                and pin(commitment), "assignment identity")
        require(int(sha1(path.encode(), usedforsecurity=False).hexdigest(), 16) % 100 < 90,
                "assignment partition")
        pending.remove(path)
    names = sorted(path[:-5].replace("/", ".") for path in pending)
    require(len(set(names)) == reference_count, "module collision")
    raw = "".join(name + "\n" for name in names).encode()
    require(sha256(raw).hexdigest() == modules_pin, "reference commitment")
    guard()
    return raw
