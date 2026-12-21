"""Candidate metadata for the private zahedi-screen/2 channel only."""

import gzip
import re

from ..common import canonical, digest
from . import library, projection
from .logic import require


def header(raw, row):
    """Keep the formal theorem signature. Withhold embedded proof syntax."""
    a, b = row["syntax"]["statement"]
    require(
        [b, b + 2] == row["syntax"]["assignment"] and raw[b : b + 2] == b":=",
        "operator drift",
    )
    s = raw[a:b].decode()
    m = library.START.match(s)
    require(
        m and m["name"] == row["local_receipt"]["name"].split(".")[-1], "name drift"
    )
    # Omit command modifiers, including tactic-like attribute arguments.
    start = s.rindex("theorem ", 0, m.start("name"))
    s = s[start:].rstrip()
    if library.UNSAFE.search(s) or re.search(r"\b(?:by|exact|calc|have|show)\b|:=", s):
        return None
    return s


def record(row, member, feature, raw, observation, source):
    """Allowlist only the requested fields. Never serialize the private row."""
    x = row["local_receipt"]
    require(
        member["handle"] == feature["handle"]
        and member["role"]
        == {"strict": projection.STRICT, "context": projection.CONTEXT}[row["role"]]
        and feature
        == dict(
            handle=member["handle"],
            **projection.features(raw, row, observation, feature["structural"]),
        ),
        "projection drift",
    )
    path = x["path"]
    if source["origin"] == "leanprover/lean4":
        require(path.startswith("src/Init/Data/") and path.endswith(".lean"), "source")
    else:
        require(
            source["origin"] == "leanprover-community/batteries"
            and path in library.MODULES,
            "source",
        )
        path = "Batteries/Data/" + path.replace(".", "/") + ".lean"
    require(
        ".." not in path.split("/") and source["revision"] == x["revision"], "locator"
    )
    return dict(
        handle=member["handle"],
        family=member["family"],
        binding=member["binding"],
        role=member["role"],
        name=x["name"],
        statement=header(raw, row),
        type=observation["type"],
        source=source["origin"],
        revision=x["revision"],
        path=path,
        dependencies=sorted(set(x["refs"] + x["proof"])),
        origins=[digest([source["origin"], x["revision"], path]), x["key"]],
    )


def encode(rows):
    require(
        bool(rows) and len({r["handle"] for r in rows}) == len(rows),
        "duplicate or empty",
    )
    data = "".join(
        canonical(row) + "\n" for row in sorted(rows, key=lambda r: r["handle"])
    ).encode()
    return data, gzip.compress(data, compresslevel=9, mtime=0)


def digest_record(row, member, feature, private, source):
    """A separate, strictly digest-only projection for the screening custodian."""
    x = row["local_receipt"]
    ev = private["evidence"]
    require(
        private["key"] == x["key"]
        and ev["member"] == digest(row)
        and ev["source"] == digest(source)
        and ev["features"]
        == digest({k: v for k, v in feature.items() if k != "handle"})
        and ev["dependencies"] == digest([x["refs"], x["proof"], x["axioms"]])
        and ev["role"]
        == (projection.STRICT if row["role"] == "strict" else projection.CONTEXT)
        and ev["handle"] == feature["handle"]
        and member
        == {
            **{k: ev[k] for k in ("handle", "family", "type_key", "role")},
            "binding": digest(ev),
        },
        "unbound projection",
    )
    result = dict(
        handle=member["handle"],
        family=member["family"],
        binding=member["binding"],
        role=member["role"],
        surface=feature["statement"],
        structural=feature["structural"],
        windows=feature["windows"],
        subtrees=feature["subtrees"],
        name_hash=digest(x["name"]),
        dependencies=sorted({digest(n) for n in x["refs"] + x["proof"]}),
        origins=[
            digest([source["origin"], x["revision"], x["path"]]),
            digest([x["revision"], x["path"], x["offsets"]]),
        ],
        source_review=ev["rights"],
        environment=ev["environment"],
    )
    for k, v in result.items():
        if k == "role":
            continue
        require(
            all(
                projection.HEX.fullmatch(h) for h in (v if isinstance(v, list) else [v])
            ),
            "non-digest field",
        )
    return result
