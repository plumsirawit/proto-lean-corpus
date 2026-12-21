"""Bounded, quarantine-only public object survey. Never execute or emit text."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

import pyarrow.parquet as pq
import requests

from ..common import file_hash
from .rights import classify

OPROOFS = "OProver/OProofs"
MATHCORPUS = "MathCorpus/lean-source"
PROJECTS = {
    "girving/ray",
    "imperialcollegelondon/flt",
    "leanprover-community/sphere-eversion",
    "teorth/pfr",
    "taucetiproject/tauceti",
}


def fetch(lock, root, online=False):
    objects = defaultdict(list)
    total = 0
    for repo, revision, name, oid, lo, hi, checksum in lock:
        total += hi - lo
        if (
            repo not in (OPROOFS, MATHCORPUS)
            or not re.fullmatch("[0-9a-f]{40}", revision)
            or not re.fullmatch(r"[a-zA-Z0-9_/-]+\.parquet", name)
            or not all(re.fullmatch("[a-f0-9]{64}", h) for h in (oid, checksum))
            or not 0 <= lo < hi <= 1024**3
            or hi - lo > 64 * 1024**2
            or total > 256 * 1024**2
        ):
            raise ValueError("outside survey budget or invalid identity")
        dest = root / f"{oid}-{lo}-{hi}"
        if online and not dest.exists():
            url = f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{name}"
            headers = {"Accept-Encoding": "identity"}
            if repo == OPROOFS:
                headers["Range"] = f"bytes={lo}-{hi - 1}"
            with requests.get(
                url, stream=True, headers=headers, timeout=40
            ) as response:
                if repo == MATHCORPUS and response.status_code != 200:
                    raise ValueError("object unavailable")
                if repo == OPROOFS and (
                    response.status_code != 206
                    or not response.headers.get("Content-Range", "").startswith(
                        f"bytes {lo}-{hi - 1}/"
                    )
                ):
                    raise ValueError("range unavailable")
                data = response.raw.read(hi - lo + 1)
                if len(data) != hi - lo or hashlib.sha256(data).hexdigest() != checksum:
                    raise ValueError("range mismatch")
                with dest.open("xb") as out:
                    out.write(data)
        if (
            dest.is_symlink()
            or dest.stat().st_size != hi - lo
            or file_hash(dest) != checksum
        ):
            raise ValueError("changed input range")
        if repo == MATHCORPUS and (lo != 0 or oid != checksum):
            raise ValueError("missing full index")
        objects[repo, name].append((lo, hi, dest))
    return objects


def formal_chunks(ranges):
    """Supply only two compressed columns and the metadata of one row group."""
    first, second, tail = sorted(ranges)
    if first[0] != 0 or first[1] != second[0] or second[1] > tail[0]:
        raise ValueError("bad range layout")
    with tempfile.TemporaryFile() as f:
        for lo, _, path in (first, second, tail):
            f.seek(lo)
            f.write(path.read_bytes())
        f.seek(0)
        pf = pq.ParquetFile(f)
        rg = pf.metadata.row_group(0)
        if pf.num_row_groups != 1 or pf.schema.names != [
            "formal_statement",
            "formal_proof",
            "cot_proof",
            "prompt",
        ]:
            raise ValueError("unsupported layout")
        for i, (_, end, _) in enumerate((first, second)):
            col = rg.column(i)
            if (
                col.dictionary_page_offset + col.total_compressed_size != end
                or rg.column(i + 1).dictionary_page_offset != end
            ):
                raise ValueError("projection drift")
        for batch in pf.iter_batches(
            batch_size=512, columns=pf.schema.names[:2], use_threads=False
        ):
            yield from zip(*(c.to_pylist() for c in batch.columns))


def key(t):
    return hashlib.sha256(t.encode()).digest()


def profiles(objects):
    labels = re.compile(r"(?i)\b(?:putnam(?:bench)?|minif2f|proofnet|mathlibtest)")
    decl = re.compile(r"\b(?:theorem|lemma|example)\b")
    sorry = re.compile(r"\b(?:sorry|admit|sorryAx)\b")
    sets = [set(), set(), set()]
    totals = Counter()
    report = {}
    for (repo, name), ranges in sorted(objects.items()):
        if repo != OPROOFS:
            continue
        counts = Counter()
        for s, t in formal_chunks(ranges):
            counts["rows"] += 1
            if not s or not t:
                counts["missing"] += 1
                continue
            if labels.search(s) or labels.search(t):
                counts["label_quarantine"] += 1
                continue
            counts["pairs"] += 1
            a, b = key(s), key(t)
            for seen, k in zip(sets, [a, b, a + b]):
                seen.add(k)
            if decl.search(t):
                counts["declaration_marker"] += 1
            if t.lstrip().startswith("by"):
                counts["by_prefix"] += 1
            if sorry.search(t):
                counts["admission_marker"] += 1
            if re.search(r"(?m)^\s*import\s", s):
                counts["explicit_import"] += 1
            length = len(t.encode())
            counts[
                "lt128" if length < 128 else "ge2048" if length >= 2048 else "mid"
            ] += 1
        totals.update(counts)
        report[name] = dict(counts)
    return dict(
        shards=report,
        totals=dict(totals),
        distinct_statement_body_pair=list(map(len, sets)),
        approved=0,
    )


def projects(objects):
    repos = pq.read_table(objects[MATHCORPUS, "repos.parquet"][0][2]).to_pylist()
    inventory = Counter(classify(r["license"]) for r in repos)
    result = {}
    union = set()
    for r in repos:
        name = r["repo"].removeprefix("https://github.com/")
        if name not in PROJECTS:
            continue
        if name in result:
            raise ValueError("ambiguous revision")
        path = objects[MATHCORPUS, r["manifest"]][0][2]
        rows = pq.read_table(
            path, filters=[("repo", "=", r["repo"]), ("commit", "=", r["commit"])]
        ).to_pylist()
        if len(rows) != r["n_published"] or len({x["path"] for x in rows}) != len(rows):
            raise ValueError("incomplete manifest")
        hashes = {x["hash"] for x in rows}
        union.update(hashes)
        result[name] = dict(
            revision=r["commit"],
            license_hint=r["license"],
            paths=len(rows),
            distinct_hashes=len(hashes),
            bytes=sum(x["size"] for x in rows),
        )
    return dict(
        rows=len(repos),
        unique_repos=len({r["repo"] for r in repos}),
        license_hints=dict(inventory),
        projects=result,
        distinct_across_projects=len(union),
        approved=0,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--fetch", action="store_true")
    args = parser.parse_args()
    os.umask(0o077)
    lock = json.loads(Path("configs/track_e_survey.json").read_bytes())
    objects = fetch(lock, args.root, args.fetch)
    print(
        json.dumps(
            dict(mathcorpus=projects(objects), oproofs=profiles(objects)),
            sort_keys=True,
        )
    )
