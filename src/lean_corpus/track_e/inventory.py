"""Measure exact formal spans and current-profile evidence offline.

The grouping is a review queue. No rights, fidelity, or benchmark pass is
inferred from a theorem key or a successful compiler check.
"""

from collections import Counter

from ..common import digest
from . import boundary, internal, library, structure
from .init_audit import source
from .logic import AXIOMS, require


def observation(raw, row, calls, compiled, *, revision, path, environment):
    """Join independently bound compiler and fresh-name receipts to a span."""
    require(len(calls) == 2, "missing pair")
    for fresh, call in enumerate(calls):
        text, name = source(raw, row, bool(fresh))
        require(
            call["source"] == library.sha(text)
            and call["uses"] == []
            and "error" not in call
            and set(call["axioms"]) <= set(AXIOMS),
            "check mismatch",
        )
        qualified = call["qualified"]
        require(qualified == name or qualified.endswith("." + name), "name mismatch")
    original, renamed = calls
    if original.get("semantic_module") is not None or renamed.get("semantic_module") is not None:
        require(
            original.get("semantic_module") == renamed.get("semantic_module")
            == path.removesuffix(".lean").replace("/", "."),
            "main module drift",
        )
    require(
        renamed["qualified"] == original["qualified"].removesuffix(row["name"]) + name,
        "scope changed",
    )
    span = raw[row["start"] : row["stop"]].decode()
    if "outer" in row:
        # The caller still replays boundary.inspect independently before staging.
        node = row["outer"]
        require(
            isinstance(node, list)
            and len(node) == 5
            and all(type(x) is int for x in node),
            "invalid outer node",
        )
        start, assign, after, term, end = node
        require(
            (start, end) == (row["start"], row["stop"])
            and 0 <= start < assign < after <= term < end <= len(raw)
            and raw[assign:after] == b":=",
            "outer node drift",
        )
        boundary.reconcile(
            raw,
            dict(row, offsets=[start, end], key=row["declaration"]),
            {end: node},
        )
        header = raw[start:assign].decode()
        body = raw[after:end].decode()
    else:
        header, body = span.split(":=")
    require(
        library.sha(header) == row["header"]
        and library.sha(body) == row["body"]
        and len(span.encode()) == row["source_bytes"]
        and len(body.encode()) == row["body_bytes"]
        and not library.UNSAFE.search(span),
        "formal span mismatch",
    )
    offset = row["name_offset"]
    anonymous = header[:offset] + "_" + header[offset + len(row["name"]) :]
    # Cosmetic candidate key only. Structural equality is checked separately.
    surface = digest(anonymous.split())
    paired = internal.paired(original, renamed)
    stable = paired and original["proof_refs"] == renamed["proof_refs"]
    if compiled:
        require(
            compiled["name"] == original["qualified"]
            and compiled["body"] == row["body"]
            and sorted(compiled["refs"]) == original["type_refs"]
            and sorted(compiled["proof"]) == original["proof_refs"]
            and compiled["signature"]
            and compiled["support"],
            "compiled join mismatch",
        )
    return dict(
        key=digest([revision, path, row["start"], row["declaration"]]),
        path=path,
        revision=revision,
        environment=environment,
        declaration=row["declaration"],
        prefix=row["prefix"],
        offsets=[row["start"], row["stop"]],
        surface=surface,
        normalized=original["type_sha256"],
        name=original["qualified"],
        refs=original["type_refs"],
        proof=original["proof_refs"],
        axioms=original["axioms"],
        body=row["body"],
        body_bytes=row["body_bytes"],
        source_bytes=row["source_bytes"],
        paired=paired,
        stable=stable,
        compiled=bool(compiled),
        evidence=digest([calls, compiled]),
        uses=[],
    )


def summarize(items):
    require(len({r["key"] for r in items}) == len(items), "duplicate span")
    clusters = structure.groups(items)
    names = {r["name"] for r in items}
    counts = Counter(len(group) for group in clusters)
    return dict(
        statements=len(items),
        modules=len({(r["revision"], r["path"]) for r in items}),
        surfaces=len({r["surface"] for r in items}),
        types=len({r["normalized"] for r in items}),
        bodies=len({r["body"] for r in items}),
        body_bytes=sum(r["body_bytes"] for r in items),
        source_bytes=sum(r["source_bytes"] for r in items),
        direct_proof_constants=len({c for r in items for c in r["proof"]}),
        direct_type_constants=len({c for r in items for c in r["refs"]}),
        internal_links=sum(len(names.intersection(r["proof"])) for r in items),
        components=len(clusters),
        singletons=counts[1],
        largest=max(counts, default=0),
        uses=[],
    )


def type_components(items):
    """Retain each complete structural class across sources in one Lean profile.

    The caller must align the expression encoding, universe policy and constant
    identities first. Never infer a common origin from shared premises.
    """
    by_type = {}
    seen = set()
    for item in items:
        key, signature = item["key"], item["normalized"]
        require(key and signature and key not in seen, "invalid structural member")
        by_type.setdefault(signature, []).append(key)
        seen.add(key)
    return {k: sorted(v) for k, v in sorted(by_type.items())}


def overlap(left, right):
    """Measure overlap before split or candidate selection. No admission path."""
    groups = type_components([*left, *right])
    a, b = set(type_components(left)), set(type_components(right))
    return dict(
        left=len(a),
        right=len(b),
        shared=len(a & b),
        union=len(groups),
        repeated=sum(len(v) > 1 for v in groups.values()),
        repeated_members=sum(len(v) for v in groups.values() if len(v) > 1),
        largest=max(map(len, groups.values()), default=0),
        uses=[],
    )
