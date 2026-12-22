"""Verify an exact library inventory for a coordinated read-only worker group."""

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
