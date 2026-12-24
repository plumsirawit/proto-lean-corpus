"""Private reference intake framing. Only the isolated importer calls this.

The caller authenticates the exact plan separately and pins the executable.
Passing transport checks gives no semantic, signing or screening authority.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import stat


TYPES = dict(mini_native=488, mini_common=486, putnam_native=685, putnam_common=662)
GROUPS = dict(mini_surface=481, putnam_surface=640,
              scoped_native=55, scoped_common=6, fallback=2)
NAMES = tuple(GROUPS) + tuple(TYPES)


def _require(ok):
    if not ok:
        raise ValueError("reference intake rejected")


def _unique(items):
    value = dict(items)
    _require(len(items) == len(value))
    return value


def _line(raw):
    _require(raw.endswith(b"\n") and b"\r" not in raw and b"\0" not in raw)
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique,
                      parse_constant=lambda _: _require(False))


def _type(value):
    _require(type(value) is list and len(value) == 2)
    name, graph = value
    _require(type(name) is str and name and type(graph) is list and len(graph) == 2)
    root, nodes = graph
    _require(type(root) is int and root >= 0 and type(nodes) is list and nodes)


def _surface(value):
    # Opaque source group commitment, diagnostic count, ordered token lists.
    _require(type(value) is list and len(value) == 3)
    group, count, rows = value
    _require(re.fullmatch("[0-9a-f]{64}", group) and type(count) is int and count >= 0)
    _require(type(rows) is list)
    for tokens in rows:
        _require(type(tokens) is list and tokens and all(
            type(tok) is str and tok and tok != "by" and "\0" not in tok for tok in tokens))
    return group


def intake(directory, raw_plan, *, expected, guard):
    """Check nine ordered streams against a separately bound plan.

    Hold files inside the isolated job. Never expose rows or raw diagnostics.
    This profile covers only the specified increment's supplement groups.
    Recheck the same commitments when opening the files for normalization.
    """
    guard()
    _require(len(raw_plan) <= 16384 and hashlib.sha256(raw_plan).hexdigest() == expected)
    plan = _line(raw_plan)
    _require(set(plan) == {"schema", "streams"} and plan["schema"] == "reference-intake/1")
    streams = plan["streams"]
    _require(set(streams) == set(NAMES))
    folder = Path(directory)
    _require(folder.is_dir() and not folder.is_symlink())
    _require({f.name for f in folder.iterdir()} == {n + ".jsonl" for n in NAMES})
    total = 0
    for name in NAMES:
        guard()
        meta = streams[name]
        is_type = name in TYPES
        _require(set(meta) == ({"sha256", "bytes", "modules"} if is_type else {"sha256", "bytes"}))
        _require(type(meta["bytes"]) is int and 0 < meta["bytes"] <= 256 * 2**20)
        total += meta["bytes"]
        _require(total <= 512 * 2**20)
        if is_type:
            _require(type(meta["modules"]) is int and meta["modules"] > 0)
        path = folder / (name + ".jsonl")
        _require(stat.S_ISREG(path.lstat().st_mode))
        h = hashlib.sha256()
        seen = set()
        count = TYPES[name] + 1 if is_type else GROUPS[name]
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
            info = os.fstat(f.fileno())
            _require(stat.S_ISREG(info.st_mode) and info.st_size == meta["bytes"] and info.st_nlink == 1)
            for i in range(count):
                if i % 32 == 0:
                    guard()
                raw = f.readline(8 * 2**20 + 1)
                _require(0 < len(raw) <= 8 * 2**20)
                h.update(raw)
                value = _line(raw)
                if not is_type:
                    group = _surface(value)
                    _require(group not in seen)
                    seen.add(group)
                elif i < TYPES[name]:
                    _type(value)
                else:
                    _require(value == [TYPES[name], meta["modules"], meta["modules"]]
                             and all(type(x) is int for x in value))
            _require(not f.read(1) and h.hexdigest() == meta["sha256"])
    guard()
    return len(NAMES), sum(TYPES.values()), sum(GROUPS.values())
