"""Candidate-only source coverage for simple mathematical definitions."""

import json
import re
import unicodedata

from ..common import digest
from . import cold, library, projection
from .logic import AXIOMS, require

RENDER = "original-simple-definition-v1"
START = re.compile(r"(?:(?:public|noncomputable)\s+)*(?:def|abbrev)\s+")
NAME = re.compile(r"[A-Za-z_][\w'?!]*")
SPANS = {
    "start", "stop", "name_start", "name_end", "name", "assignment",
    "after_assignment", "signature_ranges", "header_ranges", "body_ranges",
}


def _rows(output):
    rows = []
    for line in output.splitlines():
        require(line.startswith("DEFINITION "), "unexpected definition output")
        rows.append(json.loads(line[len("DEFINITION "):]))
    return rows


def canonical_ranges(ranges, start, stop):
    """Sort and collapse identical source ranges from Lean's syntax traversal."""
    unique = set()
    for a, b in ranges:
        require(
            type(a) is int and type(b) is int and start <= a <= b <= stop,
            "invalid definition token range",
        )
        if a < b:
            unique.add((a, b))
    return [list(pair) for pair in sorted(unique)]


def _tokens(raw, start, stop, ranges):
    position = start
    tokens = []
    for a, b in canonical_ranges(ranges, start, stop):
        require(
            position <= a and not raw[position:a].strip(),
            "definition token gap",
        )
        tokens.append(unicodedata.normalize("NFC", raw[a:b].decode()))
        position = b
    require(not raw[position:stop].strip(), "incomplete definition token range")
    return tokens


def spans(raw, output):
    previous = 0
    for row in _rows(output):
        require(set(row) == SPANS, "invalid span")
        start, stop, a, b = (row[k] for k in ("start", "stop", "name_start", "name_end"))
        assignment, after = row["assignment"], row["after_assignment"]
        require(
            all(type(x) is int for x in (start, stop, a, b, assignment, after))
            and previous <= start <= a < b <= assignment < after < stop <= len(raw)
            and raw[a:b].decode() == row["name"],
            "definition offset drift",
        )
        require(raw[assignment:after] == b":=", "definition assignment drift")
        previous = stop
        declaration = raw[start:stop].decode()
        if (
            NAME.fullmatch(row["name"])
            and START.match(declaration)
            and not library.UNSAFE.search(declaration)
            and stop - start <= 4096
        ):
            try:
                header_ranges = canonical_ranges(row["header_ranges"], start, assignment)
                body_ranges = canonical_ranges(row["body_ranges"], after, stop)
                signature = _tokens(raw, start, assignment, header_ranges)
                body = _tokens(raw, after, stop, body_ranges)
                parameters = _tokens(
                    raw, b, assignment,
                    [r for r in header_ranges if r[0] >= b],
                )
                require(signature and body, "empty definition token surface")
            except ValueError:
                continue
            yield dict(
                row, declaration=library.sha(declaration), prefix=library.sha(raw[:start].decode()),
                header_ranges=header_ranges, body_ranges=body_ranges,
                token_profile="lean-parser-token-arrays-v1", signature_tokens=signature,
                parameter_type_tokens=parameters, body_tokens=body,
            )


def _receipt(output, name):
    rows = _rows(output)
    require(len(rows) == 1, "nonunique definition receipt")
    row = rows[0]
    require(
        set(row) == {"qualified", "type", "value", "type_refs", "value_refs", "dependencies", "axioms"}
        and (row["qualified"] == name or row["qualified"].endswith("." + name))
        and not row["qualified"].startswith("_private")
        and set(row["axioms"]) <= set(AXIOMS),
        "unreviewed definition",
    )
    for field in ("type_refs", "value_refs", "dependencies", "axioms"):
        require(
            isinstance(row[field], list) and all(isinstance(v, str) for v in row[field]),
            "invalid dependency receipt",
        )
        row[field] = sorted(set(row[field]))
    require(
        set(row["type_refs"] + row["value_refs"]) <= set(row["dependencies"])
        and row["qualified"] not in row["dependencies"],
        "definition dependency drift",
    )
    return row


def inspect(tools, raw, row, libraries=(), *, semantic_module=None, address_space_limit=None):
    """Re-elaborate the exact rendered declaration and its independent fresh name."""
    start, stop, a, b = (row[k] for k in ("start", "stop", "name_start", "name_end"))
    declaration = raw[start:stop]
    require(
        library.sha(declaration.decode()) == row["declaration"]
        and library.sha(raw[:start].decode()) == row["prefix"]
        and raw[a:b].decode() == row["name"],
        "definition source drift",
    )
    fresh = "teDefinition_" + row["declaration"][:24]
    require(fresh.encode() not in raw[:stop], "definition name collision")
    replaced = raw[:a] + fresh.encode() + raw[b:stop]
    checks = []
    for source, name in ((raw[:stop], row["name"]), (replaced, fresh)):
        output, cost = cold.run(
            tools, str(len(source)) + "\n" + source.decode(), libraries,
            compact_stack=True, observation="definitions",
            semantic_module=semantic_module,
            **(dict(address_space_limit=address_space_limit) if address_space_limit is not None else {}),
        )
        checks.append(dict(receipt=_receipt(output, name), cost=cost))
    original, renamed = (x["receipt"] for x in checks)
    require(
        renamed["qualified"] == original["qualified"].removesuffix(row["name"]) + fresh
        and all(original[k] == renamed[k] for k in original if k != "qualified"),
        "definition replay changed type, value or dependencies",
    )
    formal = declaration.decode()
    result = dict(
        span=row,
        rendered_sha256=library.sha(formal),
        family=digest([RENDER, original["type"], original["value"]]),
        structural=dict(type=digest(original["type"]), value=digest(original["value"]),
                        type_subtrees=projection.trees(original["type"]),
                        value_subtrees=projection.trees(original["value"])),
        checks=checks,
        uses=[],
    )
    if semantic_module is not None:
        result["semantic_module"] = semantic_module
    return result
