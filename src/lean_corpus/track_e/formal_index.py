"""Private, fixed-size OProofs digest index. Never emit Lean text or open trajectory columns."""

from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from ..common import file_hash
from .logic import require
from .survey import OPROOFS, formal_chunks, key

REVISION = "3bae0c06157639c0a673679635c669d19c99e906"
LABEL = re.compile(r"(?i)\b(?:putnam(?:bench)?|minif2f|proofnet|mathlibtest)")


def index(rows, output):
    counts = dict(rows=0, masked=0, missing=0)
    for statement, proof in rows:
        counts["rows"] += 1
        if not statement or not proof:
            counts["missing"] += 1
        elif LABEL.search(statement) or LABEL.search(proof):
            counts["masked"] += 1
        else:
            output.write(
                (key(statement).hex() + key(proof).hex() + "\n").encode("ascii")
            )
    return counts


def replay(job):
    """Rebuild from a separately pinned discovery receipt and cached compressed byte ranges."""
    receipt, roots, destination = job
    oid = receipt["oid"]
    require(
        receipt["repo"] == OPROOFS
        and receipt["revision"] == REVISION
        and re.fullmatch("[0-9a-f]{64}", oid)
        and len(receipt["ranges"]) == 3,
        "bad inventory",
    )
    ranges = []
    for lo, hi, checksum in receipt["ranges"]:
        require(
            type(lo) is int
            and type(hi) is int
            and 0 <= lo < hi <= 2**30
            and hi - lo <= 96 * 2**20,
            "bad column bounds",
        )
        paths = [root / f"{oid}-{lo}-{hi}" for root in roots]
        path = next((p for p in paths if p.is_file()), None)
        require(
            path
            and not path.is_symlink()
            and path.stat().st_size == hi - lo
            and file_hash(path) == checksum,
            "range drift",
        )
        ranges.append((lo, hi, path))
    out = destination / (oid + ".keys")
    if not out.exists():
        with TemporaryDirectory(dir=destination) as tmp:
            stage = Path(tmp) / "keys"
            with stage.open("xb") as f:
                counts = index(formal_chunks(ranges), f)
            require(
                all(receipt[k] == v for k, v in counts.items())
                and file_hash(stage) == receipt["keys"],
                "projection drift",
            )
            stage.rename(out)
    require(
        not out.is_symlink()
        and file_hash(out) == receipt["keys"]
        and out.stat().st_size
        == (receipt["rows"] - receipt["masked"] - receipt["missing"]) * 129,
        "index drift",
    )
    return receipt["rows"]


def rebuild(receipts, roots, destination, pin, workers=6):
    """Bounded, parallel offline reconstruction. Resume only exact matching keys."""
    records = [json.loads(p.read_bytes()) for p in sorted(receipts.glob("*.json"))]
    require(
        1 <= workers <= 12
        and len(records) == 73
        and len({r["oid"] for r in records}) == 73
        and {r["name"] for r in records}
        == {f"data/train-{i:05d}-of-00073.parquet" for i in range(73)}
        and sha256(json.dumps(records, sort_keys=True).encode()).hexdigest() == pin,
        "receipt set drift",
    )
    destination.mkdir(mode=0o700, parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers) as pool:
        return sum(pool.map(replay, ((r, roots, destination) for r in records)))
