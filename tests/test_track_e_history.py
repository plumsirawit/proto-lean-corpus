import pytest

from lean_corpus.track_e import history


def test_change_locations():
    s = b"theorem t : True := trivial"
    assert history.classify(b"", s, s) == "after_only"
    assert history.classify(s, s + b"2", s) == "before_only"
    assert history.classify(b"x " + s, s + b"\n" + s, s) == "absent_both"
    assert history.classify(s, b"namespace X\n" + s, s) == "prefix_changed"
    assert history.classify(s, s + b"\nend X", s) == "same_through_span"
    with pytest.raises(ValueError):
        history.changes(s, s, {"unbound": s})
    with pytest.raises(ValueError):
        history.validate_blob("0" * 40, b"x")


def test_commit_and_pr_are_independent():
    row = dict(body="change", author="Example", coauthors=[], pr=1, rev="a")
    pr = dict(
        number=1, merged=True, merge_commit_sha="b", title=None, body="LLM assistance"
    )
    assert history.credit(row, pr)["unbound"]
    pr["merge_commit_sha"] = "a"
    record = history.credit(row, pr)
    assert record["description"] and not record["message"] and not record["uses"]
    row["coauthors"] = ["Claude"]
    record = history.credit(row, None)
    assert record["coauthor"] and record["unbound"] and not record["description"]
