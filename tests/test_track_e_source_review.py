import pytest

from lean_corpus.track_e import library, source_review


def test_exact_external_mit_candidate_scope():
    raw = b"theorem fixture : True := by trivial"
    source = {
        "origin": source_review.JAMES_ORIGIN,
        "revision": source_review.JAMES_REVISION,
        "license": source_review.JAMES_GRANT,
    }
    file = {
        "sha256": library.sha(raw.decode()),
        "license": "MIT",
        "review": "candidate",
        "notice": "",
        "uses": [],
    }
    source_review.validate(source, file, raw, "Pivot/Fixture.lean")
    with pytest.raises(ValueError):
        source_review.validate(source, file, raw, "Unreviewed/Fixture.lean")
    with pytest.raises(ValueError):
        source_review.validate(dict(source, revision="wrong"), file, raw, "Pivot/Fixture.lean")
    restricted = b"/- Do not use for training. -/\n" + raw
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, sha256=library.sha(restricted.decode())),
                               restricted, "Pivot/Fixture.lean")
