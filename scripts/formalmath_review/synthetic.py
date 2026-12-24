#!/usr/bin/env python3
"""Invented controls for the reviewer. Requires the pinned Lean sysroot and Linux isolation."""

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from review import HERE, REFERENCE_PROJECTION, digest, load_json, write_json


def add_blob(root, text):
    data = text.encode()
    sha = hashlib.sha256(data).hexdigest()
    (root / f"{sha}.txt").write_bytes(data)
    return sha


def obligation(
    blobs, module, target, proof, type_text, *, prefix="", binders="", export=False
):
    declaration = "theorem Placeholder"
    raw = f"{prefix}{declaration}{binders} : {type_text} := by sorry\n"
    return {
        "module": module,
        "target": target,
        "proof_sha256": add_blob(blobs, proof),
        "statement_sha256": add_blob(blobs, raw),
        "prefix_end": len(prefix.encode()),
        "type_start": len((prefix + declaration).encode()),
        "type_end": len(raw.partition(" := by sorry")[0].encode()),
        "suffix_start": len(raw.encode()),
        "expected_axioms": [],
        "export_dependency": export,
    }


def case(name, *episodes, control=False):
    return {
        "id": name,
        "control": control,
        "lanes": [
            {"name": "original", "definitions": [], "obligations": list(episodes)}
        ],
    }


def create_fixture(root, lean):
    root.mkdir(mode=0o700)
    blobs, runtime = root / "blobs", root / "runtime"
    blobs.mkdir()
    runtime.mkdir()
    lock, inventory = runtime / "lock.json", runtime / "inventory.json"
    write_json(lock, {})
    write_json(inventory, [])
    linked = obligation(
        blobs,
        "Link",
        "link",
        "theorem link : True := True.intro\n",
        "True",
        export=True,
    )
    positive = obligation(
        blobs,
        "Target",
        "target",
        "import Link\ntheorem target : True := link\n",
        "True",
        prefix="import Link\n",
    )
    wrong_type = obligation(
        blobs, "Wrong", "wrong", "theorem wrong : 0 = 0 := rfl\n", "True"
    )
    illicit = obligation(
        blobs,
        "Illicit",
        "illicit",
        "axiom hidden : False\ntheorem illicit : True := False.elim hidden\n",
        "True",
    )
    incomplete = obligation(
        blobs,
        "Incomplete",
        "incomplete",
        "theorem helper : True := by sorry\ntheorem incomplete : True := helper\n",
        "True",
    )
    no_proof = obligation(
        blobs,
        "Broken",
        "broken",
        "theorem broken : True := by exact False.elim\n",
        "True",
    )
    fake_binding = dict(wrong_type, statement_sha256="0" * 64)
    section_cases = []
    for label, instance in (
        ("unused-decidable", "[DecidableEq X]"),
        ("unused-inhabited", "[Inhabited X]"),
        ("without-instance", ""),
    ):
        prefix = f"variable {{X : Type}} {instance}\n"
        target = obligation(
            blobs,
            "Section",
            "sectionExample",
            prefix + "theorem sectionExample (x : X) : x = x := rfl\n",
            "x = x",
            prefix=prefix,
            binders=" (x : X)",
        )
        section_cases.append(case(label, target))
    strict_prefix = (
        "set_option warningAsError true\nvariable {X : Type} [DecidableEq X]\n"
    )
    strict_source = (
        strict_prefix
        + "theorem strictExample (x : X) : x = x := by\n"
        + "  cases (inferInstance : DecidableEq X) x x with\n"
        + "  | isTrue h => exact h\n"
        + "  | isFalse h => exact False.elim (h rfl)\n"
    )
    strict_warning = obligation(
        blobs,
        "StrictWarning",
        "strictExample",
        strict_source,
        "x = x",
        prefix=strict_prefix,
        binders=" (x : X)",
    )
    doc_prefix = (
        strict_prefix + "/-- An invented theorem with a declaration docstring. -/\n"
    )
    documented = obligation(
        blobs,
        "Documented",
        "strictExample",
        strict_source.replace(strict_prefix, doc_prefix, 1),
        "x = x",
        prefix=doc_prefix,
        binders=" (x : X)",
    )
    explicit = obligation(
        blobs,
        "Explicit",
        "explicitExample",
        "theorem explicitExample {X : Type} [DecidableEq X] (x : X) : x = x := rfl\n",
        "x = x",
        binders=" {X : Type} [DecidableEq X] (x : X)",
    )
    universe = obligation(
        blobs,
        "Universe",
        "universeExample",
        "universe u\ntheorem universeExample {X : Type u} : ∀ x : X, x = x := fun _ => rfl\n",
        "∀ x : X, x = x",
        prefix="universe u\n",
        binders=" {X : Type u}",
    )
    different_hypothesis = obligation(
        blobs,
        "Hypothesis",
        "hypothesisExample",
        "variable {X : Type} [Inhabited X]\ntheorem hypothesisExample (x : X) (_ : True) : x = x := rfl\n",
        "x = x",
        prefix="variable {X : Type} [Inhabited X]\n",
        binders=" (x : X) (_ : False)",
    )
    missing_instance = obligation(
        blobs,
        "MissingInstance",
        "missingInstance",
        "variable {X : Type}\ntheorem missingInstance (x : X) : x = x := rfl\n",
        "x = x",
        prefix="variable {X : Type} [DecidableEq X]\n",
        binders=" (x : X)",
    )
    plan = {
        "schema": "formalmath-private-replay-plan-v1",
        "reference_projection": REFERENCE_PROJECTION,
        "input_commitments": {"synthetic": True},
        "packet_sha256": {},
        "checker_sha256": {
            name: digest(HERE / name) for name in ("review.py", "ReadType.lean")
        },
        "runtime": {
            "lean_sha256": digest(lean / "bin/lean"),
            "lock_path": lock.name,
            "lock_sha256": digest(lock),
            "inventory_path": inventory.name,
            "inventory_sha256": digest(inventory),
            "libraries": [],
        },
        "cases": [
            case("positive-linked", linked, positive, control=True),
            case("wrong-type", wrong_type),
            case("forbidden-axiom", illicit),
            case("admitted-dependency", incomplete),
            case("proof-compile-failure", no_proof),
            case("statement-binding-missing", fake_binding),
            *section_cases,
            case("warnings-as-errors", strict_warning),
            case("documented-reference", documented),
            case("explicit-instance", explicit),
            case("polymorphic-nested-forall", universe),
            case("different-hypothesis", different_hypothesis),
            case("missing-section-instance", missing_instance),
        ],
        "grants": 0,
        "release": False,
        "uses": [],
        "training": False,
    }
    path = root / "plan.json"
    write_json(path, plan)
    return path, blobs, runtime


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lean_sysroot", type=Path)
    parser.add_argument("fresh_scratch", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    lean, root = args.lean_sysroot.resolve(), args.fresh_scratch.resolve()
    plan, blobs, runtime = create_fixture(root, lean)
    output = root / "receipts"
    stop = root / "STOP"
    command = [
        sys.executable,
        str(HERE / "review.py"),
        str(plan),
        digest(plan),
        str(blobs),
        str(runtime),
        str(lean),
        str(output),
        "--deadline",
        (datetime.now(timezone.utc) + timedelta(minutes=4)).isoformat(),
        "--stop",
        str(stop),
    ]
    subprocess.run(command, check=True)
    actual = []
    for path in sorted(output.glob("case-*/receipt.json")):
        receipt = load_json(path)
        actual.append((receipt["case"], receipt["lanes"][0]["units"][-1]["reason"]))
    expected = [
        ("positive-linked", "exact_type_and_transitive_axioms"),
        ("wrong-type", "elaborated_type_mismatch"),
        ("forbidden-axiom", "disallowed_transitive_axiom"),
        ("admitted-dependency", "disallowed_transitive_axiom"),
        ("proof-compile-failure", "proof_compile_failed"),
        ("statement-binding-missing", "pin is not a regular file"),
        ("unused-decidable", "exact_type_and_transitive_axioms"),
        ("unused-inhabited", "exact_type_and_transitive_axioms"),
        ("without-instance", "exact_type_and_transitive_axioms"),
        ("warnings-as-errors", "exact_type_and_transitive_axioms"),
        ("documented-reference", "exact_type_and_transitive_axioms"),
        ("explicit-instance", "exact_type_and_transitive_axioms"),
        ("polymorphic-nested-forall", "exact_type_and_transitive_axioms"),
        ("different-hypothesis", "elaborated_type_mismatch"),
        ("missing-section-instance", "elaborated_type_mismatch"),
    ]
    if actual != expected:
        raise SystemExit(json.dumps({"actual": actual, "expected": expected}))
    stop.touch()
    blocked = command[:]
    blocked[7] = str(root / "guard-probe")
    probe = subprocess.run(blocked, capture_output=True, text=True, check=False)
    if (
        probe.returncode == 0
        or "STOP" not in probe.stderr
        or (root / "guard-probe").exists()
    ):
        raise SystemExit("STOP was not enforced before replay")
    print(json.dumps(dict(actual), sort_keys=True))


if __name__ == "__main__":
    main()
