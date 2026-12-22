"""Confirm original theorem spans using the outer Lean declaration node.

The producer's lexical proposal pass is deliberately narrower. This audit
neither changes historical splits nor approves labels or exposure.
"""

import json
from pathlib import Path
import re

from ..common import digest, file_hash
from . import cold, library
from .fixture import PINS, sha
from .logic import require


def parse(raw: bytes, output: str):
    prefix = "BOUNDARIES "
    require(
        output.startswith(prefix) and output.count("\n") == 1 and output.endswith("\n"),
        "unexpected output",
    )
    spans = json.loads(output[len(prefix) :])
    require(type(spans) is list, "invalid boundaries")
    by_end = {}
    prior = 0
    for span in spans:
        require(
            type(span) is list
            and len(span) in (2, 5)
            and all(type(x) is int for x in span),
            "invalid offsets",
        )
        if len(span) == 2:
            start, end = span
            require(
                prior <= start < end <= len(raw)
                and raw.startswith((b"theorem", b"lemma"), start),
                "invalid equation",
            )
            by_end[end] = span
            prior = end
            continue
        start, assign, after, term, end = span
        require(
            prior <= start < assign < after <= term < end <= len(raw)
            and raw.startswith((b"theorem", b"lemma"), start)
            and raw[assign:after] == b":=",
            "assignment mismatch",
        )
        by_end[end] = span
        prior = end
    return by_end


def outer_proposals(raw: bytes, module: str, output: str, *, nested_only=False):
    """Use the Lean driver's exact outer node for original proof proposals."""
    for span in parse(raw, output).values():
        if len(span) != 5:
            continue
        start, assign, after, term, stop = span
        decl = raw[start:stop].decode()
        match = library.PROOF_START.match(decl)
        if (
            not match
            or (nested_only and decl.count(":=") < 2)
            or stop - start > 4096
            or library.UNSAFE.search(decl)
            or raw[after:term].strip()
            or re.search(
                r"(?<!\w)" + re.escape(match["name"]) + r"(?!\w)",
                decl[match.end("name") :],
            )
        ):
            continue
        yield dict(
            module=module,
            name=match["name"],
            start=start,
            stop=stop,
            declaration=sha(decl),
            prefix=sha(raw[:start].decode()),
            name_offset=match.start("name"),
            header=sha(raw[start:assign].decode()),
            body=sha(raw[after:stop].decode()),
            body_bytes=stop - after,
            source_bytes=stop - start,
            outer=span,
        )


def nested_proposals(raw: bytes, module: str, output: str):
    """Recover original targets missed by the single-assignment scan."""
    yield from outer_proposals(raw, module, output, nested_only=True)


def reconcile(raw: bytes, row, by_end):
    start, stop = row["offsets"]
    decl = raw[start:stop].decode()
    match = library.PROOF_START.match(decl)
    require(
        match
        and row["name"].split(".")[-1] == match["name"]
        and sha(decl) == row["declaration"]
        and len(decl.encode()) == row["source_bytes"]
        and not library.UNSAFE.search(decl)
        and stop in by_end,
        "target mismatch",
    )
    span = by_end[stop]
    require(len(span) == 5, "equation has no simple assignment")
    thm, assign, after, term, end = span
    require(
        start <= thm
        and thm == start + len(decl[: match.start("keyword")].encode())
        and end == stop
        and not raw[after:term].strip()
        and sha(raw[after:end].decode()) == row["body"]
        and end - after == row["body_bytes"],
        "body mismatch",
    )
    return dict(
        key=row["key"],
        statement=[start, assign],
        assignment=[assign, after],
        proof=[after, end],
        term=[term, end],
        uses=[],
    )


def inspect(
    tools, raw, rows, libraries=(), *, expected_lean_sha256=None, semantic_module=None,
    address_space_limit=None,
):
    # External projects may have a separately verified compiler release.
    # Existing callers retain the original compiler pin.
    pin = PINS["lean_sha256"] if expected_lean_sha256 is None else expected_lean_sha256
    require(
        rows
        and isinstance(pin, str)
        and re.fullmatch(r"[0-9a-f]{64}", pin)
        and file_hash(tools / "bin/lean") == pin,
        "missing rows or toolchain drift",
    )
    src = raw[: max(row["offsets"][1] for row in rows)]
    require(len(set(x["key"] for x in rows)) == len(rows), "duplicate key")
    output, cost = cold.run(
        tools, src.decode(), libraries, compact_stack=True, boundaries=True,
        **(dict(semantic_module=semantic_module) if semantic_module is not None else {}),
        **(dict(address_space_limit=address_space_limit) if address_space_limit is not None else {}),
    )
    by_end = parse(src, output)
    simple = []
    held = []
    for row in rows:
        end = row["offsets"][1]
        if end not in by_end or len(by_end[end]) != 5:
            held.append(
                dict(
                    key=row["key"],
                    reason="equation" if end in by_end else "unresolved",
                    uses=[],
                )
            )
        else:
            simple.append(reconcile(src, row, by_end))
    return dict(
        prefix=sha(src.decode()),
        inputs=digest(rows),
        output=sha(output),
        cost=cost,
        driver=file_hash(Path(__file__).with_name("Boundary.lean")),
        runner=file_hash(Path(cold.__file__)),
        implementation=file_hash(Path(__file__)),
        **(dict(semantic_module=semantic_module) if semantic_module is not None else {}),
        spans=simple,
        held=held,
        uses=[],
    )
