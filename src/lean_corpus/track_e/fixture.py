"""Exact, closed-world track-e/v1 fixture. No admission of arbitrary Lean or pilots."""

import argparse
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import tempfile
import json

import pyarrow as pa
import pyarrow.parquet as pq

from ..common import canonical, digest, file_hash, identity, write_json
from ..schema import write_tables
from .cold import run

BATCH = "e-fixture-20261221-01"
RENDER = "lean-core-prefix-v1"
PINS = dict(
    lean="leanprover/lean4:v4.37.0-rc2",
    dependencies={},
    release_sha256="21f6c1950765a2fcfd34d9925904fe0032f85ca0601df147037b38b3fe0a1ce6",
    lean_sha256="d42bdbe506509e88ecadfef183c0df6f55ddb4dd0c7a9933cb224000c0688490",
)
ENV = identity("environment", PINS)
HEADER = "theorem fixture_swap (P Q : Prop) (h : P ∧ Q) : Q ∧ P"
TYPE = "∀ (a b : Nat), a + b = b + a"
GOAL = "theorem fixture_sum : " + TYPE
ACTION = "apply And.intro"
BODY = "by\n  " + ACTION + "\n  exact h.right\n  exact h.left"
BEFORE = "P Q : Prop\nh : P ∧ Q\n⊢ Q ∧ P"
AFTER = (
    "case left\nP Q : Prop\nh : P ∧ Q\n⊢ Q\n\ncase right\nP Q : Prop\nh : P ∧ Q\n⊢ P"
)
EXAMPLE = "example_id family_id environment_id kind input_lean problem_id proof_id target_lean"
AUDIT = (
    "example_id source_id source_revision location rights permitted_use split exclusion "
    "teacher semantic_review original_sha256 rendered_sha256 context_sha256 "
    "checker_environment result axioms receipt_sha256"
)
FILES = ("audit.parquet", "evidence.json", "examples.parquet")


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def checks():
    def proof(name, body=BODY, trace=""):
        source = HEADER.replace("fixture_swap", name) + " := " + body
        return dict(
            source=source + "\n#print axioms " + name + "\n",
            output=trace + f"'{name}' does not depend on any axioms\n",
        )

    return {
        "original": proof("fixture_swap"),
        "fresh": proof("fixture_swap_fresh"),
        "statement": dict(source=f"#check ({TYPE})\n", output=TYPE + " : Prop\n"),
        "trace": proof(
            "fixture_swap",
            BODY.replace(ACTION, "trace_state\n  " + ACTION + "\n  trace_state"),
            BEFORE + "\n" + AFTER + "\n",
        ),
    }


def replay(toolchain):
    if file_hash(toolchain / "bin/lean") != PINS["lean_sha256"]:
        raise ValueError("unexpected Lean")
    costs = {}
    for key, check in checks().items():
        out, costs[key] = run(toolchain, check["source"])
        if out != check["output"]:
            raise ValueError(f"unexpected result for {key}: {out[:200]}")
    return costs


def schema(columns):
    return pa.schema(
        [
            pa.field(k, pa.string(), k in {"problem_id", "proof_id", "target_lean"})
            for k in columns.split()
        ]
    )


def rows(commit):
    if not re.fullmatch("[0-9a-f]{40}", commit):
        raise ValueError("expected full producer revision")
    source = dict(
        dataset_name="synthetic", revision=commit, license_refs=["fixture_only"]
    )
    sid = identity("source", source)
    canonical_tables = dict(
        problems=[],
        proofs=[],
        provenance=[
            dict(
                **source,
                id=sid,
                manifest_hash=digest(source),
                acquired_at=datetime.now(timezone.utc),
            )
        ],
    )
    examples, audits, receipts = [], [], []
    for kind, header, target, result in [
        ("statement", GOAL, None, "elaborated"),
        ("proof", HEADER, BODY, "valid"),
        ("transition", HEADER, ACTION, "checked_step"),
    ]:
        name = header.split()[1]
        task = header + " := by sorry"
        pid = identity("problem", dict(source=task, target=name, environment=ENV))
        proof_id = identity("proof", dict(problem=pid, term=BODY)) if target else None
        location = "fixture/" + name
        refs = [dict(source_id=sid, upstream_id=name, location=location)]
        if kind != "transition":
            canonical_tables["problems"].append(
                dict(
                    id=pid,
                    formal_statement=task,
                    target_name=name,
                    environment_id=ENV,
                    source_refs=refs,
                )
            )
        if kind == "proof":
            canonical_tables["proofs"].append(
                dict(
                    id=proof_id,
                    problem_id=pid,
                    formal_proof=BODY,
                    verification_status="valid",
                    source_refs=refs,
                )
            )
        prefix = header + (" := " if target else "")
        if kind == "transition":
            prefix += BODY[: BODY.index(ACTION)]
        row = dict(
            family_id=identity("family", header),
            environment_id=ENV,
            kind=kind,
            input_lean=prefix,
            problem_id=pid,
            proof_id=proof_id,
            target_lean=target,
        )
        eid = identity(
            "example", dict(**row, context_sha256=sha(""), render_policy_id=RENDER)
        )
        examples.append(dict(example_id=eid, **row))
        keys = {
            "proof": ["original", "fresh"],
            "statement": ["statement"],
            "transition": ["trace"],
        }[kind]
        receipt = dict(
            example_id=eid,
            problem_id=pid,
            proof_id=proof_id,
            checks={k: checks()[k] for k in keys},
        )
        if kind == "transition":
            start = len(BODY.split(ACTION)[0].encode())
            receipt.update(
                before=BEFORE, after=AFTER, span=[start, start + len(ACTION.encode())]
            )
        receipts.append(receipt)
        audits.append(
            dict(
                example_id=eid,
                source_id=sid,
                source_revision=commit,
                location=location,
                rights="synthetic",
                permitted_use="fixture_only",
                split="fixture",
                exclusion="synthetic_only",
                teacher="none",
                semantic_review="formal_origin",
                original_sha256=sha(header + (" := " + BODY if target else "")),
                rendered_sha256=digest([prefix, target]),
                context_sha256=sha(""),
                checker_environment=ENV,
                result=result,
                axioms="[]",
                receipt_sha256=digest(receipt),
            )
        )
    for table in (examples, audits, receipts):
        table.sort(key=lambda r: r["example_id"])
    return examples, audits, receipts, canonical_tables


def manifest(directory, commit):
    sid = rows(commit)[1][0]["source_id"]
    return dict(
        schema="track-e/v1",
        batch_id=BATCH,
        kind="fixture",
        producer_commit=commit,
        supersedes=None,
        source_revisions={sid: commit},
        environment_pins={ENV: PINS},
        split_policy_id="fixture-only-v1",
        exclusion_digest=digest(["synthetic_only"]),
        render_policy_id=RENDER,
        counts=dict(
            source=0, statement=1, proof=1, segment=0, transition=1, families=2
        ),
        files=[
            dict(
                path=f,
                sha256=file_hash(directory / f),
                bytes=(directory / f).stat().st_size,
                rows=3,
            )
            for f in FILES
        ],
    )


def validate(directory, commit, expected_hash):
    if directory.is_symlink() or {p.name for p in directory.iterdir()} != {
        *FILES,
        "manifest.json",
    }:
        raise ValueError("bad inventory")
    for p in directory.iterdir():
        if p.is_symlink() or not p.is_file() or p.stat().st_size > 1024**2:
            raise ValueError("unsafe file")
    path = directory / "manifest.json"
    if (
        file_hash(path) != expected_hash
        or path.read_bytes() != (canonical(manifest(directory, commit)) + "\n").encode()
    ):
        raise ValueError("manifest or shard mismatch")
    examples, audits, receipts, _ = rows(commit)
    if (directory / "evidence.json").read_bytes() != (
        canonical(receipts) + "\n"
    ).encode():
        raise ValueError("receipt mismatch")
    for f, columns, want in [
        ("examples.parquet", EXAMPLE, examples),
        ("audit.parquet", AUDIT, audits),
    ]:
        t = pq.ParquetFile(directory / f).read()
        if (
            not t.schema.equals(schema(columns), check_metadata=True)
            or t.to_pylist() != want
        ):
            raise ValueError("fixture mismatch: " + f)


def stage(directory, commit):
    examples, audits, receipts, tables = rows(commit)
    for f, columns, data in [
        ("examples.parquet", EXAMPLE, examples),
        ("audit.parquet", AUDIT, audits),
    ]:
        pq.write_table(
            pa.Table.from_pylist(data, schema=schema(columns)),
            directory / f,
            compression="zstd",
        )
    write_json(directory / "evidence.json", receipts)
    write_json(directory / "manifest.json", manifest(directory, commit))
    checksum = file_hash(directory / "manifest.json")
    validate(directory, commit, checksum)
    return checksum, tables


def build(root, commit, toolchain):
    costs = replay(toolchain)
    dest = root / BATCH
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        directory = Path(tmp)
        checksum, tables = stage(directory, commit)
        if dest.exists() or dest.is_symlink():
            validate(dest, commit, checksum)
        else:
            archive = root / (BATCH + "-parents-" + checksum)
            if not archive.exists():
                write_tables(archive, tables)
            directory.rename(dest)
    return dict(batch_id=BATCH, sha256=checksum, costs=costs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("commit")
    parser.add_argument("toolchain", type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    print(json.dumps(build(args.root, args.commit, args.toolchain)))
