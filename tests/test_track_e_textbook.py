import pytest

from lean_corpus.track_e.textbook import extract, parse, shape, program, semantic


def test_pinned_fragment_and_positions():
    example = r"\begin{prob}Prove that if $C \subseteq D$, then $C \cap (C \cup D) = C$.\end{prob}"
    source = "α\n" + example
    ((row, text),) = extract(source)
    assert row["line"] == 2
    assert source.encode()[row["start"] : row["end"]] == example.encode()
    target = parse(row["kind"], text)
    header, proof, tests = program(target)
    assert "∀ x, C x → D x" in header
    assert "specialize h x" in proof
    assert tests.count("#eval decide") == 12
    assert shape(target) == "→CD=∧C∨CDC"
    # An equally true reflexive statement cannot silently replace the source.
    assert shape(target) != shape(("C", "D", True, "C", "C"))


@pytest.mark.parametrize(
    "expr",
    [
        r"C \cup E",
        r"C \cap C \cup D",
        r"\input{bad}",
        r"C \cap (D",
        r"C --",
        r"C \setminus D",
    ],
)
def test_unparsed_text_never_reaches_lean(expr):
    with pytest.raises(ValueError):
        parse("prob", r"Prove that if $C \subseteq D$, then $" + expr + r" = C$.")


def test_missing_condition_and_diagnostics():
    obs = "true\n" * 12
    assert not semantic(obs, ["1101", "1111", "1111"])
    with pytest.raises(ValueError):
        semantic(obs + "warning\n", ["1111"] * 3)
