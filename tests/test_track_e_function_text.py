import pytest

from lean_corpus.track_e.function_text import (
    check_query,
    models,
    oracle,
    parse,
    preimage_chain,
)

DEMO = (
    r"Show that if $r \colon D \to E$ and $s \colon E \to F$ are both "
    r"!!{injective}, then $\comp{r}{s}\colon D \to F$ is !!{injective}."
)


def test_direction_and_domain_binding():
    assert parse(DEMO) == ("composition", "injective")
    for before, after in [
        (r"\comp{r}{s}", r"\comp{s}{r}"),
        ("E \\to F", "D \\to F"),
        ("is !!{injective}", "is !!{surjective}"),
        ("D \\to F", "F \\to D"),
    ]:
        with pytest.raises(ValueError):
            parse(DEMO.replace(before, after))


def test_left_and_right_are_distinct():
    example = r"Show that if $u\colon D \to E$ has a left inverse~$k$, then $u$~is !!{injective}."
    assert parse(example) == ("left", "injective")
    with pytest.raises(ValueError):
        parse(example.replace("left", "right"))
    model = (1, 2, 1, (1,), (0, 0))
    assert oracle(("left", "injective"), model) == [True, True]
    assert oracle(("right", "surjective"), model) == [False, False]


def test_exhaustive_finite_oracle():
    for kind, prop, count in [
        ("composition", "injective", 47),
        ("composition", "surjective", 47),
        ("left", "injective", 22),
        ("right", "surjective", 22),
    ]:
        template = kind, prop
        cases = list(models(template))
        assert len(cases) == len(set(cases)) == count
        assert any(not m[0] for m in cases)
        for m in cases:
            *hyps, conclusion = oracle(template, m)
            assert not all(hyps) or conclusion
        assert len(check_query(template)[1].splitlines()) == count


def test_preimage_goes_backwards():
    text = preimage_chain(3)
    assert text.index("h2 w0") < text.index("h1 w1") < text.index("h0 w2")
    for n in [0, 9, True]:
        with pytest.raises(ValueError):
            preimage_chain(n)
