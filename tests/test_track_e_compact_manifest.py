import pytest

from lean_corpus.track_e import compact_manifest


@pytest.mark.parametrize("schema", ["zahedi-screen/2", "track-e/evidence-1"])
def test_compact_manifest_rejects_misspelled_authorization(schema):
    keys = (
        compact_manifest.SCREEN_KEYS
        if schema == "zahedi-screen/2"
        else compact_manifest.EVIDENCE_KEYS
    )
    manifest = dict.fromkeys(keys)
    file = dict(path="fixture.json.xz", bytes=1, uncompressed_bytes=1,
                sha256="a" * 64, uncompressed_sha256="b" * 64)
    manifest.update(schema=schema, training_authorization=False, uses=[], files=[file])
    if schema == "zahedi-screen/2":
        manifest.update(kind="digest_only", screening_only=True)
        file["rows"] = 1
    compact_manifest.validate(manifest)
    manifest["training_autparation"] = manifest.pop("training_authorization")
    with pytest.raises(ValueError):
        compact_manifest.validate(manifest)


def test_detached_source_manifest_binds_record_count_to_payload():
    import hashlib
    import json

    links = dict(batch_id="fixture", original_manifest="a" * 64,
                 supplement_manifest="b" * 64, positive_return="c" * 64, role="source_lm")
    authorization = dict(training_authorization=False, release=False, uses=[])
    records = [
        dict(id=str(i), role="source_lm", kind="source", problem_id=None, proof_id=None,
             consumer_admission_required=True, uses=[])
        for i in range(117)
    ]
    grant = dict(schema="track-e/source-definition-detached-grant-1", records=records,
                 consumer_admission_required=True, **links, **authorization)
    payload = json.dumps(grant).encode()
    manifest = dict(schema="track-e/source-definition-detached-manifest-1", **links, **authorization,
                    counts=dict(source=117, statement=0, proof=0, segment=0, transition=0),
                    file=dict(path="grant.json", bytes=len(payload),
                              sha256=hashlib.sha256(payload).hexdigest(), rows=117))
    compact_manifest.validate_detached_source(manifest, payload)
    manifest["counts"]["source"] = 48
    manifest["file"]["rows"] = 48
    with pytest.raises(ValueError):
        compact_manifest.validate_detached_source(manifest, payload)
    manifest["counts"]["source"] = 117
    with pytest.raises(ValueError):
        compact_manifest.validate_detached_source(manifest, payload)
