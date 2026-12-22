"""Exact-prefix structural cross-checks. No authority to grant student use."""

import json
from pathlib import Path
import re

from ..common import digest, file_hash
from . import cold
from .fixture import sha
from .logic import AXIOMS, require


def pins():
    return dict(
        runner=file_hash(Path(cold.__file__)),
        frontend=file_hash(Path(__file__).with_name("Inspect.lean")),
        probe=file_hash(Path(__file__)),
    )


def inspect(
    tools, source, name, libs=(), *, native_binary=None, legacy_module=None,
    semantic_module=None, address_space_limit=None,
):
    require(
        re.fullmatch(r"[\w'?!]+(?:\.[\w'?!]+)*", name) and "\0" not in source,
        "invalid request",
    )
    output, cost = cold.run(
        tools,
        name + "\n" + source,
        libs,
        compact_stack=native_binary is None,
        structural=True,
        native_binary=native_binary,
        legacy_module=legacy_module,
        **(dict(semantic_module=semantic_module) if semantic_module is not None else {}),
        **(dict(address_space_limit=address_space_limit) if address_space_limit is not None else {}),
    )
    require(
        output.startswith("TRACK_E ")
        and output.count("\n") == 1
        and output.endswith("\n"),
        "unexpected diagnostics",
    )
    result = json.loads(output[8:])
    full = result["qualified"]
    require(
        (full == name or full.endswith("." + name))
        and result["end"] == len(source.encode()),
        "boundary or target",
    )
    require(set(result["axioms"]) <= set(AXIOMS), "denied axiom")
    require(
        full not in result["proof_refs"] + result["type_refs"]
        and result["signature"]
        and "…" not in result["signature"],
        "invalid type",
    )
    if legacy_module:
        require("interface_axioms" in result, "missing import audit")
    return dict(
        **(
            dict(interface_axioms=sorted(result["interface_axioms"]))
            if legacy_module
            else {}
        ),
        **(dict(semantic_module=semantic_module) if semantic_module is not None else {}),
        source=sha(source),
        output=sha(output),
        cost=cost,
        qualified=full,
        axioms=sorted(result["axioms"]),
        type_sha256=digest([result["universe_count"], result["signature"]]),
        type_refs=sorted(result["type_refs"]),
        proof_refs=sorted(result["proof_refs"]),
        uses=[],
    )


def paired(original, fresh):
    return (
        original.get("semantic_module") == fresh.get("semantic_module")
        and original["source"] != fresh["source"]
        and original["qualified"] != fresh["qualified"]
        and all(original[k] == fresh[k] for k in ("axioms", "type_sha256", "type_refs"))
    )
