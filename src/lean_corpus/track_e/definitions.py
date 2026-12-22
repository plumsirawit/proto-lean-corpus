"""Candidate-only source coverage for simple mathematical definitions."""

import json
import re

from ..common import digest
from . import cold, library, projection
from .logic import AXIOMS, require

RENDER = "original-simple-definition-v1"
START = re.compile(r"(?:(?:public|noncomputable)\s+)*(?:def|abbrev)\s+")
NAME = re.compile(r"[A-Za-z_][\w'?!]*")


def _rows(output):
    rows = []
    for line in output.splitlines():
        require(line.startswith("DEFINITION "), "unexpected definition output")
        rows.append(json.loads(line[len("DEFINITION "):]))
    return rows


def spans(raw, output):
    previous = 0
    for row in _rows(output):
        require(set(row) == {"start", "stop", "name_start", "name_end", "name"}, "invalid span")
        start, stop, a, b = (row[k] for k in ("start", "stop", "name_start", "name_end"))
        require(
            all(type(x) is int for x in (start, stop, a, b))
            and previous <= start <= a < b <= stop <= len(raw)
            and raw[a:b].decode() == row["name"],
            "definition offset drift",
        )
        previous = stop
        declaration = raw[start:stop].decode()
        if (
            NAME.fullmatch(row["name"])
            and START.match(declaration)
            and not library.UNSAFE.search(declaration)
            and stop - start <= 4096
        ):
            yield dict(row, declaration=library.sha(declaration), prefix=library.sha(raw[:start].decode()))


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


def inspect(tools, raw, row, libraries=()):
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
        )
        checks.append(dict(receipt=_receipt(output, name), cost=cost))
    original, renamed = (x["receipt"] for x in checks)
    require(
        renamed["qualified"] == original["qualified"].removesuffix(row["name"]) + fresh
        and all(original[k] == renamed[k] for k in original if k != "qualified"),
        "definition replay changed type, value or dependencies",
    )
    formal = declaration.decode()
    return dict(
        span=row,
        rendered_sha256=library.sha(formal),
        family=digest([RENDER, original["type"], original["value"]]),
        structural=dict(type=digest(original["type"]), value=digest(original["value"]),
                        type_subtrees=projection.trees(original["type"]),
                        value_subtrees=projection.trees(original["value"])),
        checks=checks,
        uses=[],
    )
