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
