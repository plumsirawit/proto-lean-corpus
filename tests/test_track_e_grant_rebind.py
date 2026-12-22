import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from lean_corpus.common import canonical, digest, file_hash, write_json
from lean_corpus.track_e import dense, grant_rebind, intake, original, rights


@pytest.mark.parametrize("use", ["proof_supervision", "source_lm"])
def test_rebind_changes_only_conditional_metadata(tmp_path, monkeypatch, use):
    archive = tmp_path / "archive"
    detached = tmp_path / "detached"
    old_batch, new_batch = "e-fixture-01", "e-fixture-02"
    root = archive / old_batch
    root.mkdir(parents=True)
    (detached / old_batch).mkdir(parents=True)
    example = dict(example_id="fixture")
    evidence = dict(example_id="fixture", uses=[])
    audit = dict(example_id="fixture", receipt_sha256=digest(evidence), permitted_use=use,
                 split="quarantine", exclusion="consumer_subset_required")
    pq.write_table(pa.Table.from_pylist([example]), root / "examples.parquet")
    pq.write_table(pa.Table.from_pylist([audit]), root / "audit.parquet")
    write_json(root / "evidence.json", [evidence])
    files = [
        dict(path=name, sha256=file_hash(root / name), bytes=(root / name).stat().st_size, rows=1)
        for name in ("examples.parquet", "audit.parquet", "evidence.json")
    ]
    old_subset, new_subset = "a" * 64, "b" * 64
    manifest = dict(
        schema="track-e/v1", batch_id=old_batch, producer_commit="c" * 40, supersedes=None,
        split_policy_id=original.SPLIT, exclusion_digest=old_subset, files=files,
        render_policy_id=dense.RENDER if use == "source_lm" else intake.RENDER,
        counts=dict(source=int(use == "source_lm"), proof=int(use == "proof_supervision")),
    )
    write_json(root / "manifest.json", manifest)
    old_hash = file_hash(root / "manifest.json")
    base = dict(review="GREEN", license="MIT", objections=False, unauthorized=False, uses=[use])
    source = dict(base, role="source", sha256="d" * 64, parents=[], evidence={"fixture": True})
    source_key = digest(source)
    supervision = dict(
        base, role="supervision", method="original", sha256=files[0]["sha256"], parents=[source_key],
        evidence=dict(crosswalk_sha256="e" * 64, screening_batch="e-screen-fixture",
                      projection="1" * 64, staging="2" * 64),
    )
    supervision_key = digest(supervision)
    batch_node = dict(
        base, role="batch", sha256=old_hash, parents=[supervision_key],
        evidence=dict(required_consumer_subset=old_subset, consumer_acceptance_required=True,
                      training_authorization=False, publication=False, batch_id=old_batch,
                      producer_commit=manifest["producer_commit"], review_scope=use),
    )
    batch_key = digest(batch_node)
    write_json(archive / (old_batch + ".rights.json"), dict(
        schema=rights.POLICY, artifact_sha256=old_hash, root=batch_key,
        nodes={source_key: source, supervision_key: supervision, batch_key: batch_node},
    ))
    write_json(archive / (old_batch + ".parser.json"), dict(
        manifest=old_hash, screening="e-screen-fixture", modules={"Fixture": {"count": 1}}, uses=[],
    ))
    for logical in (old_batch + "/manifest.json", old_batch + ".rights.json", old_batch + ".parser.json"):
        (detached / logical).write_bytes((archive / logical).read_bytes())
    rows = canonical([[example["example_id"], digest(example), digest(audit), digest(evidence)]]).encode()
    (detached / (old_batch + ".rows.json")).write_bytes(rows)
    old_screen = dict(manifest="3" * 64, subset=old_subset, offer=dict(
        batch_id="e-screen-fixture", projection_sha256="1" * 64, staging_sha256="2" * 64,
    ))
    monkeypatch.setattr(original, "scope", lambda screen, crosswalk: {"strict": 1})
    request = dict(manifest="3" * 64, parent="4" * 64, subset=new_subset, uses=[])
    output = grant_rebind.rebind(archive, detached, old_screen, request, new_batch, "5" * 40, use)
    new_manifest = json.loads(output[new_batch + "/manifest.json"])
    new_graph = json.loads(output[new_batch + ".rights.json"])
    assert new_manifest["files"] == manifest["files"]
    assert new_manifest["exclusion_digest"] == new_subset
    node = new_graph["nodes"][new_graph["root"]]
    assert node["evidence"]["required_consumer_subset"] == new_subset
    assert new_graph["nodes"][source_key] == source
    assert new_graph["nodes"][supervision_key] == supervision
    assert output[new_batch + ".rows.json"] == rows
    assert file_hash(root / "manifest.json") == old_hash
    with pytest.raises(ValueError, match="unbound additional consumer request"):
        grant_rebind.rebind(archive, detached, old_screen, dict(request, manifest="6" * 64), new_batch, "5" * 40, use)
