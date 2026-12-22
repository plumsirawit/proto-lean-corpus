import hashlib
import lzma

import pytest

from lean_corpus.common import canonical, digest, file_hash, write_json
from lean_corpus.track_e.formalmath_register import definition_offer_evidence, source_evidence


def test_register_preserves_commitments_without_file_or_notice_contents():
    review = {
        "origin": "example/formal",
        "revision": "a" * 40,
        "license": "b" * 64,
        "files": {
            "private-fixture-path": {
                "sha256": "c" * 64, "license": "MIT",
                "notice": "fixture-private-notice", "attribution": "fixture-author",
            },
        },
        "environment": [{"lean": "d" * 64}],
        "uses": [],
    }
    result = source_evidence(digest(review), review)
    assert result["source_review_sha256"] == digest(review)
    assert result["compiler_pins"] == {"lean": "d" * 64}
    assert result["observed_file_licenses"] == ["MIT"]
    assert result["reviewed_file_count"] == 1
    assert result["redistribution"] == "pending_affirmative_independent_review"
    for text in ("private-fixture-path", "fixture-private-notice", "fixture-author"):
        assert text not in str(result)


def test_definition_offer_requires_bound_source_and_grant(tmp_path):
    grant_text = "fixture-license"
    grant_hash = hashlib.sha256(grant_text.encode()).hexdigest()
    batch = dict(batch_id="e-screen-fixture-20261222-01", uses=[], training_authorization=False)
    source = dict(origin="example/formal", revision="a" * 40, license=grant_hash,
                  environment={}, teacher=None, uses=[])
    file = dict(license="MIT", upstream_path="fixture.lean", sha256="c" * 64,
                notice="fixture-notice", attribution="fixture-author", uses=[])
    row = dict(id="fixture", source_id="source", path="fixture.lean", uses=[],
               source_anchor=dict(path="fixture.lean", revision=source["revision"]),
               review=dict(source=source, file=file, license_text=grant_text, uses=[]))
    rights_row = dict(id="fixture", source_id="source", evidence=digest(row),
                      grant=grant_hash, license="MIT", permitted_use_after_screening="source_lm",
                      consumer_admission_required=True, uses=[])
    screening = dict(batch, schema="track-e/source-definition-screen-1", records=[])
    write_json(tmp_path / "screening.json", screening)
    rights = dict(batch, schema="track-e/source-definition-candidate-rights-1",
                  role="source_lm", publication=False, screening=digest(screening),
                  records=[rights_row])
    write_json(tmp_path / "rights.json", rights)
    evidence = dict(batch, schema="track-e/source-definition-evidence-1", records=[row])
    raw = (canonical(evidence) + "\n").encode()
    (tmp_path / "evidence.json.xz").write_bytes(lzma.compress(raw))

    def manifest():
        paths = ["screening.json", "rights.json", "evidence.json.xz"]
        files = [dict(path=p, bytes=(tmp_path / p).stat().st_size, sha256=file_hash(tmp_path / p)) for p in paths]
        write_json(tmp_path / "manifest.json", dict(
            batch, schema="track-e/source-definition-pilot-1", files=files,
            screening_candidates=1, evidence_uncompressed_sha256=hashlib.sha256(raw).hexdigest(),
        ))

    manifest()
    result = definition_offer_evidence(tmp_path)
    assert result["sources"][0]["root_grant_bytes_verified"]
    assert result["sources"][0]["candidate_count"] == 1
    assert "fixture-author" not in str(result)
    rights_row["grant"] = "b" * 64
    write_json(tmp_path / "rights.json", rights)
    manifest()
    with pytest.raises(ValueError, match="source or grant mismatch"):
        definition_offer_evidence(tmp_path)
