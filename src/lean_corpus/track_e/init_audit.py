"""Offline receipt and history reconciliation for the pinned Lean Init sample.

All counts are diagnostic. Earlier literal evidence does not confer rights.
Never emit a declaration, proof, family identifier or student record here.
"""

from collections import Counter
from pathlib import Path
import re

from ..common import digest, file_hash, read_json
from . import internal, library, structure
from .library import require, sha
from .logic import AXIOMS

RUN = "f263017aa3f461b0dda2738296ece232e36e5d8574aacf4787d06df72fa41d5b"
OLDER = {
    "dc2533473114eb8656439ff2b9335209784aa640": "00a078a360ea10e0b7a2f311071109e5f4a92bd436b7f75ac73e7d452af5b9a1",
    "77cfc4d1a4f6ef6651792b781eaa6676b4f3f060": "e3987104b43d1aba6d1afebf838afe7d24da1df62fc62060ca744315c6f6e2b1",
}
SIGNALS = re.compile(
    r"\b(?:no.ai|do not use|licensing|copied|ported|adapted|attribution|https?)\b",
    re.I,
)


def earlier(text, notice, spans):
    if not text:
        return "absent", set()
    if library.screen(text) != "permissive_candidate" or SIGNALS.search(text):
        return "held", set()
    if text.partition("-/")[0] + "-/" != notice:
        return "notice_change", set()
    hits = set()
    for key, span in spans.items():
        require(span and sha(span) == key, "span drift")
        if text.count(span) != 1:
            continue
        i = text.index(span)
        j = i + len(span)
        if (not i or text[i - 1] == "\n") and (j == len(text) or text[j] == "\n"):
            hits.add(key)
    return "screened", hits


def source(raw, row, fresh):
    text, name = library.source_for(raw, row, fresh)
    tail = "\n" + library.PROBE.replace("NAME", name)
    require(text.endswith(tail), "probe drift")
    return text.removesuffix(tail), name


def read_call(folder, key, fresh, src, name):
    call = digest([key, fresh])
    obj = read_json(folder / (call + ".json"))
    r = obj["result"]
    require(
        obj["binding"] == digest([call, r])
        and r["source"] == sha(src)
        and r["uses"] == [],
        "call drift",
    )
    if "error" not in r:
        full = r["qualified"]
        require(
            (full == name or full.endswith("." + name))
            and set(r["axioms"]) <= set(AXIOMS)
            and full not in r["proof_refs"] + r["type_refs"],
            "unexpected target",
        )
    return r


def pair(folder, raw, row):
    key = digest([folder.name, row])
    calls = []
    for fresh in (False, True):
        src, name = source(raw, row, fresh)
        result = read_call(folder, key, fresh, src, name)
        calls.append(result)
        if "error" in result:
            return dict(key=key, status="error", calls=calls)
    a, b = calls
    require(
        a["qualified"].removesuffix(row["name"]) + name == b["qualified"], "name drift"
    )
    status = "drift"
    if internal.paired(a, b):
        status = "pair" if a["proof_refs"] == b["proof_refs"] else "support"
    return dict(key=key, status=status, calls=calls)


def census(items):
    require(len({x["key"] for x in items}) == len(items), "repeated key")
    clusters = structure.groups(items)
    names = {x["name"] for x in items}
    return dict(
        stable=len(items),
        signatures=len({x["normalized"] for x in items}),
        files=len({x["file"] for x in items}),
        bodies=len({x["body"] for x in items}),
        body_bytes=sum(x["size"] for x in items),
        components=len(clusters),
        singletons=sum(len(x) == 1 for x in clusters),
        largest=max(map(len, clusters), default=0),
        direct_links=sum(len(names.intersection(x["proof"])) for x in items),
        history=dict(Counter(x["history"] for x in items)),
        uses=[],
    )


def _validated(root: Path, tools: Path, limit: int):
    folder = root / RUN
    meta = read_json(folder / "manifest.json")
    require(
        digest(meta) == RUN
        and (limit == 1919 or 0 < limit <= 1919 and limit % 128 == 0),
        "pin",
    )
    files = meta["files"]
    rows = [
        f["rows"][i]
        for i in range(max(len(f["rows"]) for f in files))
        for f in files
        if i < len(f["rows"])
    ]
    require(digest(rows) == meta["order"], "row order")
    raw = {}
    history = []
    for f in files:
        path = f["file"]
        blob = tools / "src/lean/Init/Data" / path
        require(file_hash(blob) == f["sha256"], "source drift")
        raw[path] = blob.read_bytes()
    for rev in OLDER:
        require(
            file_hash(root / rev / "LICENSE") == meta["rights"]["grant"],
            "older license",
        )
        evidence = read_json(root / (rev + "-full.json"))
        require(
            digest(evidence) == OLDER[rev]
            and evidence["historical"] == rev
            and evidence["uses"] == [],
            "historical identity",
        )
        by_name = {x["file"]: x for x in evidence["files"]}
        prior = set()
        for f in files:
            path = f["file"]
            old = (
                (root / rev / ("src-Init-Data-" + path.replace("/", "-")))
                .read_bytes()
                .decode()
            )
            rec = by_name[path]
            require(
                (not old and rec["status"] == "absent")
                or sha(old) == rec.get("source"),
                "older file drift",
            )
            spans = {
                r["declaration"]: raw[path][r["start"] : r["stop"]].decode()
                for r in f["rows"]
            }
            _, matched = earlier(old, f["notice"], spans)
            expected = {
                x["sha"] for x in rec.get("spans", []) if rec.get("same_notice")
            }
            require(matched == expected, "history drift")
            prior.update((path, key) for key in matched)
        history.append(prior)
    records = [pair(folder, raw[row["module"]], row) for row in rows[:limit]]
    summary = read_json(folder / f"summary-{limit}.json")
    require(
        summary["receipts"] == digest(records) and summary["uses"] == [],
        "summary drift",
    )
    items = []
    for row, r in zip(rows, records):
        if r["status"] != "pair":
            continue
        call = r["calls"][0]
        hit = tuple((row["module"], row["declaration"]) in prior for prior in history)
        items.append(
            dict(
                key=r["key"],
                normalized=call["type_sha256"],
                file=row["module"],
                name=call["qualified"],
                axioms=call["axioms"],
                refs=call["type_refs"],
                proof=call["proof_refs"],
                body=row["body"],
                size=row["body_bytes"],
                history=(
                    "both"
                    if all(hit)
                    else "4.12 only"
                    if hit[0]
                    else "4.20 only"
                    if hit[1]
                    else "neither"
                ),
            )
        )
    return items


def review(root: Path, tools: Path, limit: int):
    return census(_validated(root, tools, limit))
