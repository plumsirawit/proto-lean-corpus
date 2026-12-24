"""Resumable custody-only transport. No network locations or keys are stored.

The caller authenticates a private delivery and independently commits to
its exact inventory and predecessor. The opaque byte stream callback is
only for that delivery. Never stage in a checkout or shared corpus. Only an
isolated importer may interpret the staged streams, even after verification.
"""
import fcntl
import hashlib
import os
from pathlib import Path
import stat
from tempfile import NamedTemporaryFile

from .formalmath_admission import require, pin
from .formalmath_queue import digest, seal, wire
from .formalmath_reference_ingress import NAMES

STREAMS = tuple(name + ".jsonl" for name in NAMES)
CAPS = {"plan.json": 16384, "inventory.json": 16384, "sources.json": 262144}
LIMITS = {**CAPS, **dict.fromkeys(STREAMS, 256 * 2**20)}


def _directory(path):
    mode = path.lstat()
    require(stat.S_ISDIR(mode.st_mode) and mode.st_uid == os.getuid()
            and stat.S_IMODE(mode.st_mode) == 0o700, "private directory")


def _binding(files, manifest, previous):
    require(files.keys() == LIMITS.keys() and pin(manifest) and pin(previous)
            and manifest != previous, "transfer scope")
    for name, item in files.items():
        require(set(item) == {"bytes", "sha256"} and pin(item["sha256"])
                and type(item["bytes"]) is int and 0 < item["bytes"] <= LIMITS[name],
                "transfer member")
    require(sum(files[n]["bytes"] for n in STREAMS) <= 512 * 2**20, "transport limit")
    return dict(schema="private-reference-stage/1", files=files, manifest=manifest,
                previous=previous)


def _copy(source, item, guard, output=None):
    h = hashlib.sha256()
    left = item["bytes"]
    while left:
        guard()
        chunk = source.read(min(left, 1024 * 1024))
        require(type(chunk) is bytes and 0 < len(chunk) <= left, "short or oversized transfer")
        h.update(chunk)
        if output is not None:
            require(output.write(chunk) == len(chunk), "short write")
        left -= len(chunk)
    require(source.read(1) == b"" and h.hexdigest() == item["sha256"], "digest or length")
    guard()


def _readback(path, item, guard):
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        st = os.fstat(f.fileno())
        require(stat.S_ISREG(st.st_mode) and st.st_uid == os.getuid() and st.st_nlink == 1
                and stat.S_IMODE(st.st_mode) == 0o400 and st.st_size == item["bytes"],
                "unsafe staged member")
        _copy(f, item, guard)


def _store(path, work, item, open_member, guard):
    # Work files never appear in the read-only worker input directory.
    with NamedTemporaryFile(dir=work, prefix="pending-") as tmp:
        with open_member(path.name) as remote:
            _copy(remote, item, guard, tmp)
        tmp.flush()
        os.fchmod(tmp.fileno(), 0o400)
        os.fsync(tmp.fileno())
        guard()
        os.link(tmp.name, path)
    fd = os.open(path.parent, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def receive(directory, files, *, manifest, previous, expected, open_member, guard):
    """Only reopen incomplete members. Rehash all completed data on every use.

    A missing or changed file after finalization is a hard failure. The
    immutable reservation also prevents mixing generations across retries.
    """
    root = Path(directory)
    guard()
    _directory(root)
    binding = _binding(files, manifest, previous)
    require(digest(binding) == expected, "untrusted delivery")
    inbox, work = root / "streams", root / "work"
    complete, reserved = root / "complete.json", root / "reservation.json"
    lock = os.open(root, os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        guard()
        closed = os.path.lexists(complete)
        if not os.path.lexists(reserved):
            require(not any(root.iterdir()), "unreserved data")
            seal(reserved, binding)
        require(stat.S_ISREG(reserved.lstat().st_mode) and reserved.read_bytes() == wire(binding),
                "reservation changed")
        for folder in (inbox, work):
            if not closed:
                folder.mkdir(mode=0o700, exist_ok=True)
            _directory(folder)
        permitted = {*CAPS, inbox.name, work.name, reserved.name, complete.name}
        require({f.name for f in root.iterdir()} <= permitted
                and {f.name for f in inbox.iterdir()} <= set(STREAMS), "unexpected member")
        for name in LIMITS:
            guard()
            path = (inbox if name in STREAMS else root) / name
            if not os.path.lexists(path):
                require(not closed, "completed member missing")
                _store(path, work, files[name], open_member, guard)
            _readback(path, files[name], guard)
        guard()
        require(digest(binding) == expected and reserved.read_bytes() == wire(binding),
                "delivery changed")
        receipt = dict(binding=expected, members=len(files), activated=False)
        if closed:
            require(stat.S_ISREG(complete.lstat().st_mode)
                    and complete.read_bytes() == wire(receipt), "completion drift")
        else:
            seal(complete, receipt)
        guard()
        return receipt
    finally:
        os.close(lock)
