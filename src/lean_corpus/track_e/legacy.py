"""Expand only the pinned producer inspector for historical Lean 4.24 modules."""

from pathlib import Path
import re

from ..common import file_hash
from .native import DRIVER

LEAN = "8fadc3ed92cc9decb94c96ee9c0876e91e03a3a5e69138f32114f02789e2766c"


def driver(toolchain, module):
    source = Path(__file__).with_name("Inspect.lean")
    if (
        not re.fullmatch(r"Init\.Data\.(?:[A-Za-z]+\.)*[A-Za-z]+", module)
        or file_hash(source) != DRIVER
        or file_hash(toolchain / "bin/lean") != LEAN
    ):
        raise ValueError("unapproved legacy module or compiler")
    audit = source.with_name("ImportAudit.lean.inc")
    if (
        file_hash(audit)
        != "172e9132c6d0f8b87ea0e47f73b00bf9f7189717f475e7396e02c639957c2710"
    ):
        raise ValueError("import audit drift")
    # In 4.24 CoreM.toIO returns the new state as a second component.
    # Carry the exact original module identity in the frontend context.
    program = source.read_text().replace(
        "let axioms ← (collectAxioms key : CoreM _).toIO'",
        "let (axioms, _) ← (collectAxioms key : CoreM _).toIO",
    )
    program = (
        program.replace(
            "def collect (before", "def collect (imports : Array Import) (before"
        )
        .replace("← collect prev", "← collect (HeaderSyntax.imports imports) prev")
        .replace("  return Json.mkObj [", audit.read_text() + "  return Json.mkObj [")
        .replace(
            '("axioms", toJson (axioms.map (·.toString)))',
            '("interface_axioms", toJson (axioms.map (·.toString))), ("axioms", toJson effective)',
        )
    )
    return program.replace("mainModule := `Task", "mainModule := `" + module).replace(
        '"Task.lean"', '"' + module.replace(".", "/") + '.lean"'
    )
