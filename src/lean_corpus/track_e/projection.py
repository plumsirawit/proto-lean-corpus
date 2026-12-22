"""Private candidate-side screening features. No protected input or admissions.

Keep the crosswalk on the producer. The two handle-sorted views are for the
custodian only. Neither view is a student representation or an authorization.
"""

from collections import Counter
from pathlib import Path
import re
import unicodedata

from ..common import canonical, digest, file_hash
from . import bridge, library
from .logic import require

PROFILE = "track-e/statement-features-v1"
STRICT = "proof_supervision"
CONTEXT = "context_only"
HEX = re.compile("[0-9a-f]{64}")
CHILDREN = {
    "app": (1, 2),
    "forall": (2, 3),
    "lam": (2, 3),
    "let": (1, 2, 3),
    "proj": (3,),
    "sort": (),
    "b": (),
    "const": (),
    "n": (),
    "str": (),
}


def pins(compiler=None):
    base = Path(__file__).parent
    serializer = bridge.pins()
    if compiler is not None:
        require(
            set(compiler) == {"release", "lean", "lake", "version", "uses"}
            and all(HEX.fullmatch(compiler[k]) for k in ("release", "lean", "lake"))
            and isinstance(compiler["version"], str)
            and compiler["uses"] == [],
            "invalid released compiler pin",
        )
        serializer["tools"] = compiler
    return dict(
        profile=PROFILE,
        serializer=serializer,
        driver=file_hash(base / "Candidate.lean"),
        renderer=file_hash(Path(__file__)),
        normalization=unicodedata.unidata_version,
        window=5,
        subtree_nodes=[3, 32],
    )


def tokens(raw, start, end, ranges):
    """Check exact coverage of the syntax between the name and outer assignment."""
    require(0 <= start < end and raw[end : end + 2] == b":=", "assignment drift")
    out = []
    pos = start
    for a, b in sorted(set(map(tuple, ranges))):
        if a == b:
            continue
        require(pos <= a < b <= end and not raw[pos:a].strip(), "syntax gap or overlap")
        out.append(unicodedata.normalize("NFC", raw[a:b].decode()))
        pos = b
    require(out and not raw[pos:end].strip(), "incomplete statement")
    return out


def trees(tagged):
    """D2 typed subexpressions of size 3 through 32, counting expression nodes."""
    found = set()

    def walk(node):
        require(
            type(node) is list and node and node[0] in CHILDREN, "unknown type node"
        )
        size = 1 + sum(walk(node[i]) for i in CHILDREN[node[0]])
        if 3 <= size <= 32:
            found.add(digest(node))
        return size

    require(
        len(tagged) == 2 and type(tagged[0]) is int and tagged[0] >= 0, "invalid arity"
    )
    walk(tagged[1])
    return sorted(found)


def features(raw, row, obs, expected_type):
    local = row["local_receipt"]
    syntax = row["syntax"]
    start, end = local["offsets"]
    assign, after = syntax["assignment"]
    require(
        0 <= start < assign < after <= end <= len(raw)
        and after == assign + 2
        and syntax["statement"] == [start, assign]
        and syntax["proof"] == [after, end]
        and local["key"] == syntax["key"]
        and obs["assignment"] == assign
        and obs["stop"] == end
        and obs["name"] == local["name"]
        and library.sha(raw[start:end].decode()) == local["declaration"]
        and library.sha(raw[after:end].decode()) == local["body"]
        and library.sha(raw[:start].decode()) == local["prefix"],
        "source binding",
    )
    head = raw[start:assign].decode()
    match = library.PROOF_START.match(head)
    require(
        match
        and match["name"] == obs["name"].split(".")[-1]
        and start + len(head[: match.end("name")].encode()) == obs["nameEnd"],
        "name binding",
    )
    ts = tokens(raw, obs["nameEnd"], assign, obs["ranges"])
    require(digest(obs["type"]) == expected_type, "structural key drift")
    return dict(
        statement=digest(ts),
        structural=expected_type,
        windows=sorted({digest(ts[i : i + 5]) for i in range(max(1, len(ts) - 4))}),
        subtrees=trees(obs["type"]),
    )


def assemble(stage, staging_hash, handles, observations, sources, *, compiler=None):
    """Bind roles and all private evidence. Handles must be independently random."""
    rows = stage["rows"]
    keys = {r["local_receipt"]["key"] for r in rows}
    require(
        keys
        and len(keys) == len(rows)
        and keys == handles.keys() == observations.keys()
        and len(set(handles.values())) == len(keys)
        and all(HEX.fullmatch(v) for v in handles.values())
        and HEX.fullmatch(staging_hash)
        and library.sha(canonical(stage) + "\n") == staging_hash
        and not stage["uses"],
        "inventory drift",
    )
    classes = {}
    for row in rows:
        x = row["local_receipt"]
        c = row["compiled_keys"]
        require(
            not any(obj["uses"] for obj in (x, row, row["syntax"])), "unexpected use"
        )
        if row["role"] == "context":
            require(
                c is None and not (x["compiled"] and x["stable"]), "invalid context"
            )
            continue
        require(
            row["role"] == "strict"
            and x["compiled"]
            and x["paired"]
            and x["stable"]
            and c
            and c["key"] == x["key"]
            and not c["uses"]
            and c["local"] == x["normalized"]
            and HEX.fullmatch(c["tagged"]),
            "invalid strict role",
        )
        require(
            classes.setdefault(c["local"], c["tagged"]) == c["tagged"], "split type"
        )
    require(
        len(set(classes.values())) == len(classes)
        and {x["local_receipt"]["normalized"] for x in rows} == classes.keys(),
        "unlinked type",
    )
    # Equality is the initial review unit. Similarity is a separate custodian check.
    members = []
    views = []
    private = {}
    if compiler is not None:
        require(
            all(
                isinstance(source["environment"], list)
                and source["environment"][0] == compiler
                for source in stage["source_reviews"].values()
            ),
            "released compiler and source environment mismatch",
        )
    software = pins(compiler)
    for row in rows:
        x = row["local_receipt"]
        source = stage["source_reviews"][row["parent"]]
        file = source["files"][x["path"]]
        raw = sources[x["path"]]
        require(
            x["revision"] == source["revision"]
            and x["environment"] == digest(source["environment"])
            and library.sha(raw.decode()) == file["sha256"]
            and not file["uses"],
            "source drift",
        )
        key = x["key"]
        handle = handles[key]
        tagged = classes[x["normalized"]]
        view = features(raw, row, observations[key], tagged)
        role = STRICT if row["role"] == "strict" else CONTEXT
        family = digest(["exact-class", staging_hash, tagged])
        opaque = digest(["type", staging_hash, tagged])
        evidence = dict(
            staging=staging_hash,
            member=digest(row),
            parent=row["parent"],
            source=digest(source),
            environment=x["environment"],
            context=x["prefix"],
            dependencies=digest([x["refs"], x["proof"], x["axioms"]]),
            rights=digest(
                [source["license"], file, source["permission"], source["teacher"]]
            ),
            software=digest(software),
            features=digest(view),
            role=role,
            handle=handle,
            family=family,
            type_key=opaque,
        )
        members.append(
            dict(
                handle=handle,
                family=family,
                type_key=opaque,
                role=role,
                binding=digest(evidence),
            )
        )
        views.append(dict(handle=handle, **view))
        private[handle] = dict(key=key, evidence=evidence)
    members.sort(key=lambda x: x["handle"])
    views.sort(key=lambda x: x["handle"])
    commitment = dict(
        profile=PROFILE,
        staging=staging_hash,
        members=digest(members),
        features=digest(views),
        private=digest(private),
        software=software,
        counts=dict(Counter(x["role"] for x in members)),
        types=len(classes),
        uses=[],
    )
    return commitment, members, views, private
