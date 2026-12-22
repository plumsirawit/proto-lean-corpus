"""Receipt-bound single-shard dispatch for trusted Track E production scripts.

The caller allocates private storage, a scheduler cgroup and a reviewed manifest.
Stage scripts retain their existing isolated Lean and rights policies. This
module never submits jobs, chooses candidates or grants student use.
"""

import argparse
import fcntl
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import time
from contextlib import contextmanager

from ..common import canonical, digest, file_hash, read_json, safe_relative


SCHEMA = "track-e/portable-work-1"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked_file(root, relative, checksum):
    path = root / safe_relative(relative)
    require(path.resolve(strict=True) == path and path.is_file(), "nonregular or linked file")
    require(file_hash(path) == checksum, "file checksum mismatch")
    return path


def publish(path, value):
    """Publish an immutable receipt under the shard lock, with durable readback."""
    require(not path.exists(), "receipt already exists")
    temporary = path.with_suffix(".tmp")
    with temporary.open("x") as stream:
        stream.write(canonical(value) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    require(read_json(path) == value, "receipt readback mismatch")


def validate_result(attempt):
    path = attempt / "result.json"
    require(path.resolve(strict=True) == path and path.is_file(), "unsafe output manifest")
    result = read_json(path)
    require(result["uses"] == [] and result["training_authorization"] is False, "unexpected use grant")
    files = result["files"]
    require(isinstance(files, dict) and files, "empty output manifest")
    require("result.json" not in files, "recursive result manifest")
    for name, checksum in files.items():
        checked_file(attempt, name, checksum)
    return file_hash(path)


def validate_done(task_dir, manifest, task):
    receipt = read_json(task_dir / "done.json")
    require(receipt["plan"] == manifest and receipt["task"] == digest(task), "wrong task receipt")
    require(receipt["status"] == "done", "wrong completion status")
    attempt = task_dir / f"attempt-{receipt['attempt']:03d}"
    require(read_json(attempt / "receipt.json") == receipt, "attempt receipt mismatch")
    require(validate_result(attempt) == receipt["result"], "result receipt mismatch")
    return receipt


@contextmanager
def interruption():
    signals = (signal.SIGTERM, signal.SIGINT, signal.SIGUSR1)
    previous = {signum: signal.getsignal(signum) for signum in signals}
    received = []

    def handle(signum, _frame):
        received.append(signum)

    try:
        for signum in signals:
            signal.signal(signum, handle)
        yield received
    finally:
        for signum, handler in previous.items():
            signal.signal(signum, handler)


def terminate(child):
    try:
        os.killpg(child.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(child.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        child.wait()


def run(root, code_root, manifest_path, manifest_sha, index, *, cpus, stopfiles=(), resume=False):
    """Run one indexed shard, or return its already checked completion status.

    The manifest uses absolute UTC Unix deadlines and per-shard runtime limits.
    A deliberate interrupted retry uses the original frozen cutoff. Failed,
    timed-out and uncertain supervisor-loss attempts require a new reviewed plan
    or explicit reconciliation, never automatic replay.
    """
    root = Path(root).resolve(strict=True)
    code_root = Path(code_root).resolve(strict=True)
    require(root.is_dir() and root.stat().st_uid == os.getuid(), "wrong private workspace owner")
    require(root.stat().st_mode & 0o077 == 0, "workspace is not private")
    manifest_path = Path(manifest_path).resolve(strict=True)
    require(manifest_path.is_relative_to(root), "manifest outside private workspace")
    require(file_hash(manifest_path) == manifest_sha, "manifest drift")
    manifest = read_json(manifest_path)
    require(manifest["schema"] == SCHEMA and manifest["uses"] == [] and manifest["training_authorization"] is False,
            "wrong manifest schema or authorization")
    require(re.fullmatch(manifest["host_pattern"], socket.gethostname().split(".")[0]), "wrong host")
    tasks = manifest["tasks"]
    names = [task["id"] for task in tasks]
    require(len(set(names)) == len(names) and all(re.fullmatch(r"[a-z][a-z0-9-]{0,95}", name) for name in names),
            "invalid or duplicate task ID")
    require(0 <= index < len(tasks), "invalid array index")
    task = tasks[index]
    require(type(task["threads"]) is int and 0 < task["threads"] <= cpus, "CPU allocation insufficient")
    require(type(task["seconds"]) is int and 0 < task["seconds"] <= 86400, "invalid runtime limit")
    deadline = task["deadline_utc"]
    require(type(deadline) is int and deadline <= manifest["expires_utc"], "invalid absolute cutoff")
    require(set(task["parents"]) <= set(names[:index]), "unknown or forward dependency")
    require(isinstance(task["args"], list) and all(isinstance(arg, str) for arg in task["args"]), "invalid trusted args")
    script = checked_file(code_root, task["script"], task["script_sha256"])
    require(script.suffix == ".py", "unapproved stage executable")
    for name, checksum in task["inputs"].items():
        checked_file(root, name, checksum)
    stops = [root / "STOP", *map(Path, stopfiles)]

    def stopped():
        return any(path.exists() for path in stops)

    if stopped() or time.time() >= deadline:
        return "stopped"
    run_dir = root / "runs" / manifest_sha
    task_dir = run_dir / task["id"]
    task_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    require(task_dir.resolve(strict=True) == task_dir, "linked task directory")
    with (task_dir / "lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if (task_dir / "done.json").exists():
            validate_done(task_dir, manifest_sha, task)
            return "done"
        if stopped() or time.time() >= deadline:
            return "stopped"
        for parent in task["parents"]:
            parent_dir = run_dir / parent
            if not (parent_dir / "done.json").is_file():
                return "waiting"
            validate_done(parent_dir, manifest_sha, tasks[names.index(parent)])
        attempts = sorted(task_dir.glob("attempt-*"))
        now = time.time()
        cutoff = min(deadline, now + task["seconds"])
        prior = None
        if attempts:
            prior = attempts[-1]
            started = read_json(prior / "started.json")
            require(started["plan"] == manifest_sha and started["task"] == digest(task), "attempt drift")
            cutoff = started["cutoff_utc"]
            if not (prior / "receipt.json").is_file():
                return "uncertain"
            old = read_json(prior / "receipt.json")
            require(old["plan"] == manifest_sha and old["task"] == digest(task), "attempt receipt drift")
            if old["status"] == "done":
                require(validate_result(prior) == old["result"], "result receipt drift")
                publish(task_dir / "done.json", old)
                return "done"
            if old["status"] != "interrupted" or not resume or now >= cutoff:
                return old["status"] if now < cutoff else "expired"
        number = len(attempts) + 1
        attempt = task_dir / f"attempt-{number:03d}"
        attempt.mkdir(mode=0o700)
        start = dict(plan=manifest_sha, task=digest(task), attempt=number,
                     started_utc=now, cutoff_utc=cutoff, uses=[], training_authorization=False)
        publish(attempt / "started.json", start)
        env = dict(os.environ, TRACK_E_TASK_DIR=str(attempt), TRACK_E_WORKSPACE=str(root),
                   TRACK_E_THREADS=str(task["threads"]), TRACK_E_DEADLINE_UTC=str(cutoff),
                   OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", LEAN_NUM_THREADS="1")
        env.pop("TRACK_E_PREVIOUS_ATTEMPT", None)
        if prior is not None:
            env["TRACK_E_PREVIOUS_ATTEMPT"] = str(prior)
        result = None
        reason = None
        with interruption() as received, (attempt / "worker.log").open("xb") as log:
            with subprocess.Popen([sys.executable, "-u", str(script), *task["args"]], cwd=attempt,
                                  env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True) as child:
                while child.poll() is None:
                    if received or stopped() or time.time() >= cutoff:
                        reason = "interrupted" if received or stopped() else "timeout"
                        terminate(child)
                        break
                    time.sleep(0.25)
                code = child.returncode
        status = "interrupted" if reason == "interrupted" else "held"
        if reason is None and code == 0 and time.time() < cutoff and not stopped():
            try:
                result = validate_result(attempt)
            except (ValueError, KeyError, OSError, TypeError):
                reason = "invalid-output-receipt"
            else:
                status = "done"
        receipt = dict(start, status=status, code=code, reason=reason, result=result,
                       finished_utc=time.time(), log=file_hash(attempt / "worker.log"))
        publish(attempt / "receipt.json", receipt)
        if status == "done":
            publish(task_dir / "done.json", receipt)
        return status


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--code-root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--index", type=int, default=None)
    parser.add_argument("--cpus", type=int, required=True)
    parser.add_argument("--stop", type=Path, action="append", default=[])
    parser.add_argument("--resume-interrupted", action="store_true")
    args = parser.parse_args()
    manifest = read_json(args.manifest)
    require(file_hash(args.manifest) == args.manifest_sha256, "manifest drift")
    revision = subprocess.check_output(["git", "-C", str(args.code_root), "rev-parse", "HEAD"], text=True).strip()
    require(revision == manifest["software_commit"], "wrong software revision")
    require(not subprocess.check_output(["git", "-C", str(args.code_root), "status", "--porcelain", "--untracked-files=no"]),
            "modified tracked software")
    cpus = min(args.cpus, len(os.sched_getaffinity(0)), int(os.environ.get("SLURM_CPUS_PER_TASK", args.cpus)))
    index = args.index if args.index is not None else int(os.environ["SLURM_ARRAY_TASK_ID"])
    status = run(args.workspace, args.code_root, args.manifest, args.manifest_sha256, index,
                 cpus=cpus, stopfiles=args.stop, resume=args.resume_interrupted)
    print(status, flush=True)
    return 0 if status == "done" else 1


if __name__ == "__main__":
    sys.exit(main())
