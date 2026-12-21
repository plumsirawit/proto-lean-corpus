"""One reviewed, fixed positive family. No general Mathlib ingestion."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq

from ..common import canonical, digest, file_hash, identity, write_json
from ..schema import write_tables
from . import fixture as wire, rights
from .cold import run

BATCH = "e-logic-20261221-01"
REV = "0c200c9b54fe785fbaeea52be8f47c60245788bc"
LICENSE = "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"
LOCK = "1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65"
POLICY = "d2-positive-v1"
USE = "proof_supervision"
AXIOMS = ["propext", "Classical.choice", "Quot.sound"]
TERM = "by grind"


def require(test, reason):
    if not test:
        raise ValueError(reason)


def inputs(project, note, review, approved):
    require(file_hash(review) == approved, "review hash")
    decision = json.loads(review.read_bytes())
    require(
        decision["rights"] == "GREEN"
        and decision["scope"] == USE
        and decision["objections"] is False
        and decision["license"] == "Apache-2.0"
        and decision["author"]
        and decision["notice"]
        and decision["review"],
        "rights",
    )
    require(file_hash(note) == decision["membership"], "positive membership")
    data = json.loads(note.read_bytes())
    require(
        data["scope"] == "existing_d2_supervised_only"
        and data["schema"] == "d2-positive/1"
        and data["mathlib"] == REV
        and len(data["parents"]) == 3,
        "positive scope",
    )
    parents = data["parents"]
    file = parents[0]["path"]
    require(re.fullmatch(r"Mathlib/(?:\w+/)*\w+\.lean", file), "path")
    raw = (project / file).read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == decision["file"]
        and raw.startswith(decision["notice"].encode())
        and file_hash(project / "LICENSE") == LICENSE,
        "license or file",
    )
    blob = hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest()
    targets = []
    for row in parents:
        require(row["path"] == file and row["blob"] == blob and row["line"] > 0, "blob")
        prefix = b"".join(raw.splitlines(True)[: row["line"] - 1])
        dec = raw[len(prefix) : len(prefix) + row["length_utf8"]]
        header, sep, body = dec.partition(b":=")
        for content, key in [
            (dec, "declaration"),
            (header + sep, "header"),
            (body, "body"),
        ]:
            require(hashlib.sha256(content).hexdigest() == row[key + "_sha256"], "span")
        # Restrict visible syntax to this fixed propositional fragment. No
        # commands, comments, strings, quotations or arbitrary proof inputs.
        match = re.fullmatch(
            r"theorem ([a-z_]+) \{a b c : Prop\} : ([abc ()↔]+) ", header.decode()
        )
        require(match and sep and body == b" by tauto", "unsupported surface")
        targets.append((row, prefix.decode(), header.decode() + ":= ", match[1]))
    require(len({t[3] for t in targets}) == 3, "duplicate")
    return decision, targets


def environment(project, tools):
    def check(repo, rev):
        def git(*args):
            return (
                subprocess.check_output(["git", "-C", str(repo), *args])
                .decode()
                .strip()
            )

        require(
            git("rev-parse", "HEAD") == rev and not git("diff", "--name-only", "HEAD"),
            "compiler revision",
        )

    check(project, REV)
    require(
        file_hash(tools / "bin/lean") == wire.PINS["lean_sha256"]
        and file_hash(project / "lake-manifest.json") == LOCK
        and (project / "lean-toolchain").read_text().strip() == wire.PINS["lean"],
        "compiler lock",
    )
    packages = json.loads((project / "lake-manifest.json").read_bytes())["packages"]
    deps = {p["name"]: p["rev"] for p in packages}
    for name, rev in deps.items():
        check(project / ".lake/packages" / name, rev)
    libs = tuple(
        p / ".lake/build/lib/lean"
        for p in [project] + [project / ".lake/packages" / n for n in sorted(deps)]
        if (p / ".lake/build/lib/lean").is_dir()
    )
    hashes = {}
    for lib in libs:
        for p in lib.rglob("*"):
            require(not p.is_symlink(), "library symlink")
            if p.is_file():
                hashes[str(p.relative_to(project))] = file_hash(p)
    return dict(
        lean=wire.PINS["lean"],
        mathlib=REV,
        dependencies=deps,
        lock_sha256=LOCK,
        library_sha256=digest(hashes),
        file_count=len(hashes),
    ), libs


def check_target(tools, libs, prefix, header, name):
    checks = {}
    costs = []
    for mode, context, term in (
        ("original", prefix, "by tauto"),
        ("alternative", prefix, TERM),
        ("core", "", TERM),
    ):
        for fresh in (False, True):
            key = mode + ("_fresh" if fresh else "")
            target = name + ("_track_e_fresh" if fresh else "")
            h = header.replace("theorem " + name + " ", "theorem " + target + " ", 1)
            source = context + h + term + f"\n#print axioms {target}\n#check {target}\n"
            out, cost = run(tools, source, libs if context else ())
            costs.append(cost)
            expected = (
                f"'{target}' depends on axioms: [{', '.join(AXIOMS)}]\n"
                + h.removeprefix("theorem ").removesuffix(" := ")
                + "\n"
            )
            require(out == expected, "axioms, diagnostic or target changed")
            checks[key] = dict(
                name=target, source_sha256=wire.sha(source), output=out, axioms=AXIOMS
            )
    return checks, costs


def rights_record(checksum, review, license_text, source, receipts, commit):
    rights.require_active(BATCH)
    require(wire.sha(license_text) == LICENSE, "license text")
    nodes = {}

    def add(role, h, parents, evidence, **fields):
        node = dict(
            role=role,
            sha256=h,
            parents=parents,
            review="GREEN",
            license="Apache-2.0",
            objections=False,
            unauthorized=False,
            uses=[USE],
            evidence=evidence,
            **fields,
        )
        nodes[digest(node)] = node
        return digest(node)

    parent = add(
        "source",
        review["file"],
        [],
        dict(
            decision=review,
            license_text=license_text,
            license_sha256=LICENSE,
            source=source,
            original_url="https://github.com/leanprover-community/mathlib4",
            modification="Unmodified source spans. Headers preserved. Compiler prefixes omitted from student input.",
        ),
    )
    children = [
        add(
            "supervision",
            digest(r),
            [parent],
            dict(
                example_id=r["example_id"],
                original_proof_id=r["original_proof_id"],
                proof_id=r["proof_id"],
                origin=r["parent"],
                teacher=None,
                teacher_terms="No model. Deterministic Lean core tactic.",
                generation=dict(term=TERM, toolchain=wire.PINS, producer_commit=commit),
                modification="Replaced upstream body with a symbolic proof. Independently checked port to implicit Init.",
            ),
            method="symbolic",
        )
        for r in receipts
    ]
    root = add(
        "batch",
        checksum,
        children,
        dict(
            producer_commit=commit,
            batch_id=BATCH,
            publication=False,
            review_scope=USE,
            training_software=None,
            model_weights=None,
            processing_software="Apache-2.0 project code, separate from upstream data",
        ),
    )
    result = dict(
        schema=rights.POLICY, artifact_sha256=checksum, root=root, nodes=nodes
    )
    rights.verify(result, checksum, USE)
    return result


def build(root, commit, tools, project, note, review, approved):
    rights.require_active(BATCH)
    require(re.fullmatch("[a-f0-9]{40}", commit), "commit")
    decision, targets = inputs(project, note, review, approved)
    pins, libs = environment(project, tools)
    original_env = identity("environment", pins)
    source = dict(
        revision=REV,
        dataset_name="mathlib4",
        file=targets[0][0]["path"],
        sha256=decision["file"],
        license_sha256=LICENSE,
        selection=decision["membership"],
    )
    sid = identity("source", source)
    archive = dict(
        problems=[],
        proofs=[],
        provenance=[
            dict(
                id=sid,
                dataset_name="mathlib4",
                revision=REV,
                acquired_at=datetime.now(timezone.utc),
                manifest_hash=digest(source),
                license_refs=["LICENSE"],
            )
        ],
    )
    examples, audits, receipts, costs = [], [], [], []
    for parent, prefix, header, name in targets:
        checks, timing = check_target(tools, libs, prefix, header, name)
        costs.extend(timing)
        loc = source["file"] + "#" + str(parent["line"])
        refs = [dict(source_id=sid, upstream_id=name, location=loc)]

        def register(context, env, term):
            task = context + header + "by sorry"
            pid = identity("problem", dict(source=task, target=name, environment=env))
            proof = identity("proof", dict(problem=pid, term=term))
            archive["problems"].append(
                dict(
                    id=pid,
                    formal_statement=task,
                    target_name=name,
                    environment_id=env,
                    source_refs=refs,
                )
            )
            archive["proofs"].append(
                dict(
                    id=proof,
                    problem_id=pid,
                    formal_proof=term,
                    verification_status="valid",
                    source_refs=refs,
                )
            )
            return pid, proof

        op, oq = register(prefix, original_env, "by tauto")
        pid, proof = register("", wire.ENV, TERM)
        row = dict(
            kind="proof",
            family_id=identity("family", [POLICY, decision["membership"]]),
            environment_id=wire.ENV,
            input_lean=header,
            target_lean=TERM,
            problem_id=pid,
            proof_id=proof,
        )
        eid = identity(
            "example",
            dict(**row, context_sha256=wire.sha(""), render_policy_id=wire.RENDER),
        )
        examples.append(dict(example_id=eid, **row))
        receipt = dict(
            example_id=eid,
            parent=parent,
            problem_id=pid,
            proof_id=proof,
            checks=checks,
            original_problem_id=op,
            original_proof_id=oq,
            original_environment=pins,
            prefix_sha256=wire.sha(prefix),
            term=TERM,
        )
        receipts.append(receipt)
        audits.append(
            dict(
                example_id=eid,
                source_id=sid,
                source_revision=REV,
                location=loc,
                rights="Apache-2.0",
                permitted_use=USE,
                split="supervision",
                exclusion="d2_positive",
                teacher="lean_symbolic",
                semantic_review="formal_origin",
                original_sha256=parent["declaration_sha256"],
                rendered_sha256=digest([header, TERM]),
                context_sha256=wire.sha(""),
                checker_environment=wire.ENV,
                result="valid",
                axioms=canonical(AXIOMS),
                receipt_sha256=digest(receipt),
            )
        )
    require(
        environment(project, tools) == (pins, libs)
        and inputs(project, note, review, approved) == (decision, targets),
        "inputs changed",
    )
    for rows in (examples, audits, receipts):
        rows.sort(key=lambda r: r["example_id"])
    dest = root / BATCH
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        stage = Path(tmp)
        for f, rows, cols in [
            ("examples.parquet", examples, wire.EXAMPLE),
            ("audit.parquet", audits, wire.AUDIT),
        ]:
            table = pa.Table.from_pylist(rows, schema=wire.schema(cols))
            pq.write_table(table, stage / f, compression="zstd")
            require(
                pq.ParquetFile(stage / f).read().equals(table, check_metadata=True),
                "table mismatch",
            )
        write_json(stage / "evidence.json", receipts)
        manifest = dict(
            schema="track-e/v1",
            batch_id=BATCH,
            kind="pilot",
            producer_commit=commit,
            supersedes=None,
            source_revisions={sid: REV},
            environment_pins={wire.ENV: wire.PINS, original_env: pins},
            split_policy_id=POLICY,
            exclusion_digest=decision["membership"],
            render_policy_id=wire.RENDER,
            counts=dict(
                source=0, statement=0, proof=3, transition=0, segment=0, families=1
            ),
            files=[
                dict(
                    path=f,
                    sha256=file_hash(stage / f),
                    bytes=(stage / f).stat().st_size,
                    rows=3,
                )
                for f in wire.FILES
            ],
        )
        write_json(stage / "manifest.json", manifest)
        checksum = file_hash(stage / "manifest.json")
        record = rights_record(
            checksum,
            decision,
            (project / "LICENSE").read_text(),
            source,
            receipts,
            commit,
        )
        side = root / (BATCH + ".rights.json")
        if not side.exists():
            with side.open("x") as out:
                out.write(canonical(record) + "\n")
        require(
            not side.is_symlink()
            and side.read_bytes() == (canonical(record) + "\n").encode(),
            "rights drift",
        )
        if dest.exists():
            require(
                not dest.is_symlink()
                and sorted(p.name for p in dest.iterdir())
                == sorted(p.name for p in stage.iterdir())
                and all(
                    not (dest / p.name).is_symlink()
                    and file_hash(dest / p.name) == file_hash(p)
                    for p in stage.iterdir()
                ),
                "batch collision",
            )
        else:
            tables = root / (BATCH + "-parents-" + checksum)
            if not tables.exists():
                with tempfile.TemporaryDirectory(dir=root) as td:
                    write_tables(td, archive)
                    (Path(td) / "LICENSE").write_bytes(
                        (project / "LICENSE").read_bytes()
                    )
                    write_json(Path(td) / "source.json", source)
                    Path(td).rename(tables)
            stage.rename(dest)
    return dict(
        batch_id=BATCH, sha256=checksum, rights_sha256=file_hash(side), costs=costs
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "commit", "tools", "project", "note", "review", "approved"):
        parser.add_argument(name, type=str if name in ("commit", "approved") else Path)
    os.umask(0o077)
    print(json.dumps(build(**vars(parser.parse_args()))))
