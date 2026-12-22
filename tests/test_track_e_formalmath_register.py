from lean_corpus.common import digest
from lean_corpus.track_e.formalmath_register import source_evidence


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
