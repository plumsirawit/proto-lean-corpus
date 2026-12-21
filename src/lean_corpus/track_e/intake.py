"""Private, unapproved proof-intake rehearsal. No admission or delivery path."""

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pyarrow as pa
import pyarrow.parquet as pq

from ..common import canonical, digest, file_hash, identity, write_json
from ..schema import write_tables, read_tables
from . import fixture, library, projection
from .logic import AXIOMS, require

RENDER = "original-declaration-byte-spans-v1"


def prepare(stage, crosswalk, sources, acquired):
    """Return draft tables and a complete join including non-proof dispositions."""
    require(
        not stage["uses"] and acquired.tzinfo == timezone.utc, "inactive draft required"
    )
    rows = {x["local_receipt"]["key"]: x for x in stage["rows"]}
    require(
        len(rows) == len(stage["rows"]) == len(crosswalk)
        and set(rows) == {x["key"] for x in crosswalk.values()},
        "incomplete scope",
    )
    staging = fixture.sha(canonical(stage) + "\n")
    reviewed = set()
    source_hashes = {p: digest(v) for p, v in stage["source_reviews"].items()}
    docs = {}
    envs = {}
    links = []
    examples = []
    audit = []
    receipts = []
    archive = dict(provenance=[], problems=[], proofs=[])
    for handle, item in sorted(crosswalk.items()):
        ev = item["evidence"]
        row = rows[item["key"]]
        x = row["local_receipt"]
        src = stage["source_reviews"][row["parent"]]
        role = {"strict": projection.STRICT, "context": projection.CONTEXT}[row["role"]]
        require(
            ev["staging"] == staging
            and ev["member"] == digest(row)
            and ev["handle"] == handle
            and ev["role"] == role
            and ev["source"] == source_hashes[row["parent"]]
            and not row["uses"]
            and not x["uses"],
            "wrong binding",
        )
        link = dict(
            handle=handle,
            binding=digest(ev),
            family=ev["family"],
            role=role,
            example_id=None,
            uses=[],
        )
        links.append(link)
        if role == projection.CONTEXT:
            require(row["compiled_keys"] is None, "context conflict")
            continue
        path = x["path"]
        raw = sources[path]
        file = src["files"][path]
        file_key = (row["parent"], path)
        if file_key not in reviewed:
            require(
                file["sha256"] == fixture.sha(raw.decode())
                and raw.startswith(file["notice"].encode())
                and library.screen(raw.decode()) == "permissive_candidate",
                "source drift",
            )
            reviewed.add(file_key)
        keys = row["compiled_keys"]
        require(
            keys
            and keys["key"] == x["key"]
            and keys["local"] == x["normalized"]
            and not keys["uses"]
            and not row["syntax"]["uses"]
            and x["stable"]
            and x["compiled"]
            and x["paired"]
            and set(x["axioms"]) <= set(AXIOMS)
            and not file["uses"]
            and file["license"] == "Apache-2.0"
            and x["revision"] == src["revision"]
            and x["environment"] == digest(src["environment"]),
            "source or replay mismatch",
        )
        pin = dict(
            origin=src["origin"],
            revision=src["revision"],
            module=path,
            grant=src["license"],
            review=file,
            modification=src["modification"],
            teacher=src["teacher"],
            permission=src["permission"],
        )
        sid = identity("source", pin)
        if sid not in docs:
            docs[sid] = pin
            archive["provenance"].append(
                dict(
                    id=sid,
                    dataset_name=src["origin"],
                    revision=src["revision"],
                    acquired_at=acquired,
                    manifest_hash=digest(pin),
                    license_refs=[src["license"], digest(file["notice"])],
                )
            )
        env = identity("environment", src["environment"])
        envs[env] = src["environment"]
        start, end = x["offsets"]
        s = row["syntax"]
        a, b = s["assignment"]
        require(
            s["key"] == x["key"]
            and s["statement"] == [start, a]
            and s["proof"] == [b, end]
            and 0 <= start < a < b < end <= len(raw)
            and raw[a:b] == b":="
            and fixture.sha(raw[:start].decode()) == x["prefix"]
            and fixture.sha(raw[start:end].decode()) == x["declaration"]
            and fixture.sha(raw[b:end].decode()) == x["body"],
            "syntax drift",
        )
        head = raw[start:b].decode()
        body = raw[b:end].decode()
        require(
            not library.UNSAFE.search(head + body)
            and body.strip()
            and library.START.match(head),
            "unsafe surface",
        )
        loc = f"{path}#{start}-{end}"
        refs = [dict(source_id=sid, upstream_id=x["name"], location=loc)]
        # The reconstruction prefix and placeholder remain in the offline archive only.
        task = raw[:start].decode() + head + " by sorry"
        pid = identity("problem", dict(source=task, target=x["name"], environment=env))
        qid = identity("proof", dict(problem=pid, term=body))
        archive["problems"].append(
            dict(
                id=pid,
                formal_statement=task,
                informal_statement=None,
                target_name=x["name"],
                environment_id=env,
                source_refs=refs,
            )
        )
        archive["proofs"].append(
            dict(
                id=qid,
                problem_id=pid,
                formal_proof=body,
                informal_proof=None,
                verification_status="valid",
                source_refs=refs,
            )
        )
        view = dict(
            kind="proof",
            family_id=ev["family"],
            environment_id=env,
            input_lean=head,
            target_lean=body,
            problem_id=pid,
            proof_id=qid,
        )
        eid = identity(
            "example", dict(**view, context_sha256=x["prefix"], render_policy_id=RENDER)
        )
        link["example_id"] = eid
        examples.append(dict(example_id=eid, **view))
        receipt = dict(
            example_id=eid,
            handle=handle,
            binding=link["binding"],
            row=digest(row),
            syntax=s,
            source=sid,
            role=role,
            checks=x["evidence"],
            compiled=row["compiled_keys"],
            dependencies=ev["dependencies"],
            uses=[],
        )
        receipts.append(receipt)
        audit.append(
            dict(
                example_id=eid,
                source_id=sid,
                source_revision=x["revision"],
                location=loc,
                rights="Apache-2.0 candidate",
                permitted_use="none",
                split="quarantine",
                exclusion="pending",
                teacher="none",
                semantic_review="formal_origin",
                original_sha256=x["declaration"],
                rendered_sha256=digest([head, body]),
                context_sha256=x["prefix"],
                checker_environment=env,
                result="valid",
                axioms=canonical(x["axioms"]),
                receipt_sha256=digest(receipt),
            )
        )
    require(
        len({v["example_id"] for v in examples}) == len(examples), "duplicate example"
    )
    private = dict(
        staging=staging,
        roles=dict(Counter(r["role"] for r in links)),
        crosswalk=links,
        receipts=receipts,
        sources=docs,
        environments=envs,
        uses=[],
    )
    return archive, examples, audit, private


def rehearse(folder: Path, stage, crosswalk, sources, acquired: datetime, commit: str):
    archive, examples, audit, private = prepare(stage, crosswalk, sources, acquired)
    folder.mkdir(mode=0o700, exist_ok=False)
    write_tables(folder / "archive", archive)
    require(read_tables(folder / "archive") == archive, "archive round trip")
    for name, rows, cols in [
        ("examples", examples, fixture.EXAMPLE),
        ("audit", audit, fixture.AUDIT),
    ]:
        t = pa.Table.from_pylist(rows, schema=fixture.schema(cols))
        f = folder / (name + ".parquet")
        pq.write_table(t, f, compression="zstd")
        require(pq.read_table(f).equals(t, check_metadata=True), "wire round trip")
    write_json(folder / "evidence.json", private)
    record = dict(
        schema="track-e/private-preflight-1",
        producer_commit=commit,
        implementation=file_hash(Path(__file__)),
        stage=private["staging"],
        roles=private["roles"],
        renderer=RENDER,
        screening="pending",
        files={
            str(p.relative_to(folder)): file_hash(p)
            for p in sorted(folder.rglob("*"))
            if p.is_file()
        },
        rights="candidate only",
        training_authorization=False,
        uses=[],
    )
    write_json(folder / "draft.json", record)
    return record
