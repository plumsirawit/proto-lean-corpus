"""Local, bounded, content-addressed work. Workers supply the evidence validators.

A failed or interrupted claim leaves its attempt receipt and no stage credit.
Only an independently rechecked local release to the screening queue counts.
This module issues no clearance and performs no automatic transfers.
"""
import fcntl
import hashlib
import json
import os
import time
import uuid
from contextlib import contextmanager
from pathlib import Path


def wire(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(wire(value)).hexdigest()


def seal(path, value):
    data = wire(value)
    tmp = path.with_name(path.name + "." + uuid.uuid4().hex + ".partial")
    with tmp.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.link(tmp, path)
    except FileExistsError:
        if path.is_symlink() or path.read_bytes() != data:
            raise ValueError("immutable receipt conflict")
    finally:
        tmp.unlink()
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class Queue:
    def __init__(self, root, plan, *, pin, deadline, guard, clock=time.time):
        self.root = Path(root)
        self.pin = pin
        self.deadline = deadline
        self.guard = guard
        self.clock = clock
        if digest(plan) != pin or not plan["units"]:
            raise ValueError("wrong plan")
        self.check()
        self.root.mkdir(mode=0o700, exist_ok=True)
        seal(self.root / "plan.json", plan)
        self.units = tuple(digest(unit) for unit in plan["units"])
        if len(set(self.units)) != len(self.units):
            raise ValueError("duplicate work")

    def check(self):
        self.guard()
        if self.clock() >= self.deadline or self.root.is_symlink() or any(
                os.path.lexists(self.root / flag) for flag in ("STOP", "REVOKED")):
            raise InterruptedError("window or stop guard")

    @contextmanager
    def claim(self, shard):
        self.check()
        path = self.root / (digest(shard) + ".lock")
        fd = os.open(path, os.O_RDWR | os.O_NOFOLLOW | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            self.check()
            yield
        finally:
            os.close(fd)

    def run(self, index, stage, execute, validate, *, revision, upstream=()):
        """Reopen an exact hit. Retry an interrupted attempt only with a repair reason."""
        if type(index) is not int or not 0 <= index < len(self.units):
            raise ValueError("foreign unit")
        binding = [self.pin, self.units[index], stage, list(upstream)]
        label = digest(binding)
        receipt = self.root / (label + ".json")
        with self.claim(label):
            if receipt.is_symlink():
                raise ValueError("redirected receipt")
            if receipt.exists():
                data = json.loads(receipt.read_bytes())
                if data["binding"] != binding or digest(data["value"]) != data["checksum"]:
                    raise ValueError("damaged receipt")
                validate(data["value"])
                self.check()
                return data["value"], False
            if not revision:
                raise ValueError("missing attempt revision")
            attempt = self.root / (label + "-" + digest(revision) + ".attempt")
            if os.path.lexists(attempt):
                raise ValueError("attempt already consumed")
            seal(attempt, dict(binding=binding, revision=revision, started=self.clock()))
            self.check()
            value = execute()
            validate(value)
            self.check()
            seal(receipt, dict(binding=binding, revision=revision, value=value, checksum=digest(value)))
            return value, True

    def publish_local(self, ready, validate, *, limit):
        """Atomically persist a whole linked group or return backpressure.

        Use a single queue for the complete production campaign. Incoming
        groups with changed membership require reconciliation before reuse.
        """
        with self.claim("screening"):
            validate(ready)
            ids = ready["pairs"]
            if not ids or len(ids) != len(set(ids)) or not ready["family"]:
                raise ValueError("invalid group")
            key = digest(ready)
            backlog = 0
            for path in self.root.glob("screen-*.json"):
                if path.is_symlink():
                    raise ValueError("redirected queue entry")
                prior = json.loads(path.read_bytes())
                old = prior["group"]
                stamp = digest(old)
                if path.name != "screen-" + stamp + ".json":
                    raise ValueError("damaged group")
                if key == stamp:
                    return 0
                if old["family"] == ready["family"] or set(ids).intersection(old["pairs"]):
                    raise ValueError("changed family or repeated identity")
                if not (self.root / ("consumed-" + stamp)).exists():
                    backlog += len(old["pairs"])
            self.check()
            if backlog + len(ids) > limit:
                raise BlockingIOError("screening queue full")
            seal(self.root / ("screen-" + key + ".json"), dict(group=ready, at=self.clock()))
            return len(ids)
