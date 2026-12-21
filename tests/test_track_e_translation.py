import pytest
from lean_corpus.track_e.translation import extract, translate


def test_boolean_fragment():
    assert translate(r"(p \land \neg q) = p") == ("(p && (!q))", "p")
    assert extract(r"\begin{lemma}\label{absorb}$p = p$\end{lemma}") == (
        "absorb",
        "p = p",
    )
    with pytest.raises(ValueError):
        extract(r"\input{external}")


@pytest.mark.parametrize(
    "bad",
    [
        r"p = p #eval true",
        r"\includefile{x} = p",
        r"(p \to q) = q",
        r"p = (q",
        r"p = p -- x",
    ],
)
def test_foreign_syntax(bad):
    with pytest.raises(ValueError):
        translate(bad)
