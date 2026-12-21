import pytest

from lean_corpus.track_e.screening import Fixture, rehearse, sample


def test_distinct_channels_and_local_holds():
    text = "A @0 + B @0 = C @0 + 1"
    expr = ("forall", "A", ("app", "B", "@0"))
    base = Fixture(text, expr, "base", "f")
    cases = [
        Fixture("   " + text, ("app", "B", "C"), "other", "copy"),
        Fixture("D @0", expr, "else", "structural"),
        Fixture("E @0", ("app", "A", "B"), "base", "derived"),
        Fixture(text[:-1] + "2", ("implicit", "A", "2"), "fresh", "near"),
        Fixture("D @0", ("implicit", "A", "@0"), "different", "f"),
        Fixture("A @0 < 0", ("app", "<", "0"), "book", "other"),
        Fixture("Z", ("app", "Z", "1"), "unseen", "copy"),
    ]
    result = rehearse([base], cases)
    assert result == rehearse([base], list(reversed(cases)))
    assert result == dict(
        families=dict(
            copy="exclude",
            structural="exclude",
            derived="exclude",
            near="review",
            f="review",
            other="no_signal",
        ),
        uses=[],
    )
    with pytest.raises(ValueError):
        Fixture("theorem real", expr, "source", "group").keys()
    with pytest.raises(ValueError):
        rehearse([], cases)


def test_audit_strata():
    groups = {"a": ["x", "y", "z"], "b": ["r"]}
    chosen = sample(groups, "public-seed-after-freeze", 2)
    assert len(chosen["a"]) == 2 and chosen["b"] == ["r"]
    groups["a"].reverse()
    assert sample(groups, "public-seed-after-freeze", 2) == chosen
    groups["b"].append("x")
    with pytest.raises(ValueError):
        sample(groups, "seed", 2)
