"""Bounded serial dispatch for trusted local producers, never for dataset commands."""

import fcntl
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time

from ..common import digest, file_hash, read_json, write_json


def dispatch(root, jobs, deadline, stops):
    """Run (name, local Python file, args, seconds, prerequisites) in order.

    The caller supplies the trusted list and enforces resource limits including
    cgroup cleanup on supervisor loss. Each producer must checkpoint its work.
    An expired or failed job is terminal. An interrupted job keeps its cutoff.
    """
    root = Path(root)
    root.mkdir(mode=0o700, exist_ok=True, parents=True)
    with (root / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        plan = {}
        for name, script, args, seconds, parents in jobs:
            if not (
                re.fullmatch(r"[a-z][a-z0-9-]*", name)
                and name not in plan
                and set(parents) <= plan.keys()
                and 0 < seconds <= 86400
            ):
                raise ValueError("invalid stage")
            plan[name] = dict(
                script=str(script),
                sha=file_hash(script),
                args=list(args),
                seconds=seconds,
                parents=list(parents),
            )
        manifest = dict(deadline=deadline, jobs=plan, order=list(plan), uses=[])
        path = root / "plan.json"
        if not path.exists():
            write_json(path, manifest)
        if read_json(path) != manifest:
            raise ValueError("plan changed")
        state = root / "state.json"
        key = digest(manifest)
        data = read_json(state) if state.exists() else dict(plan=key, stages={})
        if data["plan"] != key:
            raise ValueError("wrong state")
        stages = data["stages"]

        def record(name, status, **values):
            stages.setdefault(name, {}).update(status=status, at=time.time(), **values)
            write_json(state, data)
            print(name, stages[name], flush=True)

        def stopped():
            return time.time() >= deadline or any(Path(p).exists() for p in stops)

        for name, job in plan.items():
            if stopped():
                return
            old = stages.get(name, {})
            if old.get("status") in ("done", "held", "skipped"):
                continue
            if any(stages[p]["status"] != "done" for p in job["parents"]):
                record(name, "skipped")
                continue
            cutoff = old.get("cutoff", min(deadline, time.time() + job["seconds"]))
            if time.time() >= cutoff or file_hash(job["script"]) != job["sha"]:
                record(name, "held")
                continue
            record(name, "running", cutoff=cutoff, attempts=old.get("attempts", 0) + 1)
            with subprocess.Popen(
                [sys.executable, "-u", job["script"], *job["args"]],
                start_new_session=True,
            ) as child:
                while child.poll() is None:
                    if stopped() or time.time() >= cutoff:
                        try:
                            os.killpg(child.pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        child.wait()
                        if stopped():
                            record(name, "interrupted")
                            return
                        record(name, "held", reason="timeout")
                        break
                    time.sleep(0.5)
                else:
                    record(
                        name,
                        "done" if child.returncode == 0 else "held",
                        code=child.returncode,
                    )
