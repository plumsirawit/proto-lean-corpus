"""Measure path multiplicity and conflicting license hints without opening source blobs."""

from collections import Counter

import pyarrow.parquet as pq

from .logic import require
from .rights import classify

BANDS = {"GREEN": 1, "YELLOW": 2, "RED": 4}


def census(repositories, manifests):
    """Consume verified (manifest name, path) pairs once. Counts convey no permission."""
    records = {}
    partial = 0
    for entry in repositories:
        pair = entry["repo"], entry["commit"]
        require(pair not in records, "ambiguous revision")
        count = entry.get("n_files", entry["n_published"])
        require(0 <= entry["n_published"] <= count, "invalid publication count")
        incomplete = entry["n_published"] != count
        partial += int(incomplete)
        records[pair] = (
            entry["manifest"],
            count,
            8 if incomplete else BANDS[classify(entry["license"])],
        )
    loaded = set()
    paths = Counter()
    occurrences = Counter()
    seen = {}
    for name, path in manifests:
        require(name not in loaded, "duplicate manifest")
        loaded.add(name)
        for batch in pq.ParquetFile(path).iter_batches(
            batch_size=8192, columns=["repo", "commit", "hash", "size"]
        ):
            for repo, revision, checksum, size in zip(
                *(c.to_pylist() for c in batch.columns), strict=True
            ):
                pair = repo, revision
                require(
                    pair in records and records[pair][0] == name,
                    "unexpected repository",
                )
                require(type(size) is int and size >= 0, "bad size")
                occurrences[pair] += 1
                flag = records[pair][2]
                paths[flag] += 1
                key = bytes.fromhex(checksum)
                require(len(key) == 32, "bad content digest")
                old = seen.get(key, 0)
                require(not old or old >> 4 == size, "size disagreement")
                # Keep all conflicting hints. Upper bits store size without a tuple per hash.
                seen[key] = (size << 4) | flag | old
    require(
        all(occurrences[k] == v[1] for k, v in records.items()),
        "missing manifest entries",
    )
    totals = Counter()
    sizes = Counter()
    for entry in seen.values():
        totals[entry & 15] += 1
        sizes[entry & 15] += entry >> 4
    return dict(
        rows=len(records),
        partial_revisions=partial,
        paths=dict(paths),
        distinct=dict(totals),
        bytes=dict(sizes),
        total=len(seen),
        uses=[],
    )
