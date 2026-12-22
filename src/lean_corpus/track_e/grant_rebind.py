"""Reissue a full-cohort conditional grant for an authenticated new subset.

The old payload, original proof and parser evidence, source graph and historical
grant remain immutable. Only the new manifest, batch root and parser binding
change. The independent consumer must apply its own selection.
"""

from copy import deepcopy
import hashlib
from pathlib import Path
import re

import pyarrow.parquet as pq

from ..common import canonical, digest, file_hash, read_json
from . import dense, intake, original, rights
from .logic import require


def encoded(obj):
    return (canonical(obj) + "\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rebind(archive, detached, old_screen, request, new_batch, commit, use):
    """Return verified compact grant bytes; never read selected handles."""
    archive, detached = Path(archive), Path(detached)
    old_manifest_path, = archive.glob("*/manifest.json")
    manifest = read_json(old_manifest_path)
    old_batch = manifest["batch_id"]
    require(old_manifest_path.parent.name == old_batch, "old batch identity")
    rights.require_new_id(new_batch)
    require(
        new_batch != old_batch
        and re.fullmatch(r"[a-z0-9-]+", new_batch)
        and re.fullmatch(r"[0-9a-f]{40}", commit)
        and request["uses"] == []
        and request["manifest"] == old_screen["manifest"]
        and all(re.fullmatch(r"[0-9a-f]{64}", request[k]) for k in ("manifest", "parent", "subset"))
        and request["subset"] != old_screen["subset"],
        "unbound additional consumer request",
    )
    root_path = archive / (old_batch + ".rights.json")
    parser_path = archive / (old_batch + ".parser.json")
    old_hash = file_hash(old_manifest_path)
    graph = read_json(root_path)
    parser = read_json(parser_path)
    rights.verify(graph, old_hash, use)
    old_root = graph["nodes"][graph["root"]]
    root_evidence = old_root["evidence"]
    supervision, = old_root["parents"]
    supervision_evidence = graph["nodes"][supervision]["evidence"]
    offer = old_screen["offer"]
    expected = original.scope(old_screen, supervision_evidence["crosswalk_sha256"])
    renderer = dense.RENDER if use == "source_lm" else intake.RENDER
    payload = {entry["path"]: entry for entry in manifest["files"]}
    require(
        use in ("source_lm", original.USE)
        and manifest["render_policy_id"] == renderer
        and manifest["schema"] == "track-e/v1"
        and manifest["split_policy_id"] == original.SPLIT
        and manifest["exclusion_digest"] == old_screen["subset"]
        and root_evidence["required_consumer_subset"] == old_screen["subset"]
        and root_evidence["consumer_acceptance_required"] is True
        and root_evidence["training_authorization"] is False
        and root_evidence["publication"] is False
        and root_evidence["batch_id"] == old_batch
        and root_evidence["producer_commit"] == manifest["producer_commit"]
        and root_evidence["review_scope"] == use
        and set(payload) == {"examples.parquet", "audit.parquet", "evidence.json"}
        and len(payload) == len(manifest["files"])
        and graph["nodes"][supervision]["sha256"] == payload["examples.parquet"]["sha256"]
        and supervision_evidence["screening_batch"] == offer["batch_id"]
        and supervision_evidence["projection"] == offer["projection_sha256"]
        and supervision_evidence["staging"] == offer["staging_sha256"]
        and parser["manifest"] == old_hash
        and parser["screening"] == offer["batch_id"]
        and parser["uses"] == []
        and sum(m["count"] for m in parser["modules"].values()) == expected["strict"]
        and manifest["counts"]["source" if use == "source_lm" else "proof"] == expected["strict"],
        "historical role scope drift",
    )
    for entry in manifest["files"]:
        path = old_manifest_path.parent / entry["path"]
        require(
            path.parent == old_manifest_path.parent
            and path.stat().st_size == entry["bytes"]
            and file_hash(path) == entry["sha256"]
            and entry["rows"] == expected["strict"],
            "old archive payload drift",
        )
    for path, logical in (
        (old_manifest_path, old_batch + "/manifest.json"),
        (root_path, old_batch + ".rights.json"),
        (parser_path, old_batch + ".parser.json"),
    ):
        require(path.read_bytes() == (detached / logical).read_bytes(), "old detached metadata drift")
    examples = pq.read_table(old_manifest_path.parent / "examples.parquet").to_pylist()
    audits = pq.read_table(old_manifest_path.parent / "audit.parquet").to_pylist()
    evidence = read_json(old_manifest_path.parent / "evidence.json")
    triples = []
    for a, b, c in zip(examples, audits, evidence, strict=True):
        require(
            a["example_id"] == b["example_id"] == c["example_id"]
            and digest(c) == b["receipt_sha256"]
            and b["permitted_use"] == use
            and b["split"] == "quarantine"
            and b["exclusion"] == "consumer_subset_required",
            "old record binding drift",
        )
        triples.append([a["example_id"], digest(a), digest(b), digest(c)])
    row_bytes = canonical(triples).encode()
    require(
        len(triples) == expected["strict"]
        and triples == sorted(triples)
        and len({row[0] for row in triples}) == len(triples)
        and row_bytes == (detached / (old_batch + ".rows.json")).read_bytes(),
        "old detached rows drift",
    )

    fresh_manifest = dict(manifest, batch_id=new_batch, producer_commit=commit,
                          supersedes=None, exclusion_digest=request["subset"])
    manifest_bytes = encoded(fresh_manifest)
    manifest_hash = sha(manifest_bytes)
    fresh_graph = deepcopy(graph)
    node = fresh_graph["nodes"].pop(fresh_graph["root"])
    node["sha256"] = manifest_hash
    node["evidence"].update(batch_id=new_batch, producer_commit=commit,
                            required_consumer_subset=request["subset"])
    root_key = digest(node)
    fresh_graph["nodes"][root_key] = node
    fresh_graph.update(artifact_sha256=manifest_hash, root=root_key)
    rights.verify(fresh_graph, manifest_hash, use)
    fresh_parser = dict(parser, manifest=manifest_hash)
    return {
        new_batch + "/manifest.json": manifest_bytes,
        new_batch + ".rights.json": encoded(fresh_graph),
        new_batch + ".parser.json": encoded(fresh_parser),
        new_batch + ".rows.json": row_bytes,
    }
