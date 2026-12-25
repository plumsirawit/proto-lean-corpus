"""Append-only, per-reader validity activation. Handles contain no proof text.

The caller pins a private single-writer directory and immutable lineage,
verifies every original and its complete successor chain on every use,
and independently reconstructs membership and clean reload evidence.
"""
import fcntl
import hashlib
import json
import os
from pathlib import Path

from .formalmath_admission import digest, pin, require
from .formalmath_queue import seal


def _entries(folder, base):
    entries = []
    prior = base
    names = sorted(folder.glob("term-*.json"))
    for i, path in enumerate(names, 1):
        require(path.name == f"term-{i:08d}.json" and not path.is_symlink(), "missing term")
        raw = path.read_bytes()
        obj = json.loads(raw)
        require(digest(obj) == hashlib.sha256(raw).hexdigest()
                and obj["previous"] == prior and obj["generation"] == i
                and obj["base"] == base and obj["uses"] == [] and obj["admitted"] == 0,
                "receipt chain")
        prior = digest(obj)
        entries.append(obj)
    return entries


def checked_term(folder, *, baseline, predecessor, tips, verify, reload, guard, clock, adopt):
    """Return the checked term. A failed call never authorizes any reader use.

    Baseline commits to the reader, original sources, exclusion graph, exact
    family, occurrence and identity sets, and clean reload. Source keys include
    every transitive dependency. verify(source, tip, now) checks the complete
    accepted history including historical original and current status, returning
    (previous signed digest, previous expiry, verification second, expiry).
    Pin predecessor and intended tips independently of this directory.
    """
    guard()
    base = digest(baseline)
    path = Path(folder)
    sources = baseline["sources"]
    require(sources and tips.keys() == sources.keys() and pin(predecessor)
            and len(set(tips.values())) == len(tips) and all(map(pin, tips.values()))
            and all(map(pin, sources.values())) and pin(baseline["reload"])
            and type(adopt) is bool, "incomplete reader")
    require(path.is_dir() and not path.is_symlink() and not path.stat().st_mode & 0o077,
            "private activation directory")
    with (path / "writer.lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        guard()
        entries = _entries(path, base)
        retry = bool(entries and entries[-1]["tips"] == tips)
        require(adopt or retry, "inactive tip")
        old = entries[:-1] if retry else entries
        prev = old[-1] if old else None
        require(predecessor == (digest(prev) if prev else base), "fork or rollback")
        expected = prev["tips"] if prev else sources
        until = prev["expires"] if prev else baseline["expires"]
        start = clock()
        require(type(start) is int and (retry or start < until), "expired predecessor")
        require(reload() == baseline["reload"], "reader changed")
        guard()
        verified = {}
        for k, tip in sorted(tips.items()):
            guard()
            before, expiry, seen, end = verify(k, tip, clock())
            require(before == expected[k] and before != tip
                    and all(type(x) is int for x in (expiry, seen, end))
                    and (prev["activated"] if prev else baseline["issued"]) <= seen
                    < until <= expiry < end, "discontinuous source")
            verified[k] = (seen, end)
        guard()
        now = clock()
        stamp = entries[-1]["activated"] if retry else now
        expiry = min(end for _, end in verified.values())
        require(type(now) is type(stamp) is int and start <= now < expiry
                and max(t for t, _ in verified.values()) <= stamp < until
                and stamp <= now, "invalid activation time")
        obj = dict(base=base, generation=len(old)+1, previous=predecessor, tips=tips,
                   activated=stamp, expires=expiry, uses=[], admitted=0)
        if retry:
            require(entries[-1] == obj, "receipt disagreement")
        else:
            seal(path / f"term-{len(old)+1:08d}.json", obj)
        guard()
        require(_entries(path, base) == old + [obj] and stamp <= clock() < expiry,
                "activation readback")
        return obj
