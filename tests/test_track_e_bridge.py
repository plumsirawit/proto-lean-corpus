import json

import pytest

from lean_corpus.common import digest
from lean_corpus.track_e import bridge

MODULE = "Init.Data.Nat.Basic"
TRUE = [0, ["const", [None, "True"], []]]
OBSERVED = dict(
    owner=MODULE,
    name="sample",
    repr="synthetic",
    tagged=TRUE,
    axioms=[],
    type_constants=["True"],
    proof_constants=["True.intro"],
)
ROW = dict(
    name="sample",
    key="a",
    stable=True,
    compiled=True,
    uses=[],
    axioms=[],
    refs=["True"],
    proof=["True.intro"],
    normalized=digest([0, "synthetic"]),
)


def dual(**changes):
    text = "DUAL " + json.dumps(dict(OBSERVED, **changes)) + "\n"
    return bridge.join(MODULE, [ROW], text)[0]


def test_type_stamp():
    # Public synthetic control, independently emitted by Lean 4.37.0-rc2.
    assert (
        dual()["tagged"]
        == "3b715ac1f9c94757785a4a071a4e132f39020a804c09fe82d1e61651b0ee8bbb"
    )
    assert dual()["uses"] == []
    assert "import all Init.Data.Nat.Basic\n" in bridge.query(MODULE, ["sample"])
    assert bridge.pins()["tools"]["lean"] == "leanprover/lean4:v4.37.0-rc2"


def test_only_allowlisted_module_syntax():
    for module, names in [
        (MODULE + "\nopen Lean", ["t"]),
        ("Other", ["t"]),
        (MODULE, ["a", "a"]),
        (MODULE, ['x"']),
        (MODULE, ["x\n"]),
    ]:
        with pytest.raises(ValueError):
            bridge.query(module, names)


def test_compiler_drift():
    for changes in [
        dict(repr="x"),
        dict(tagged=[1, TRUE[1]]),
        dict(owner="Foreign"),
        dict(name="x"),
        dict(proof_constants=[]),
        dict(axioms=["sorryAx"]),
    ]:
        with pytest.raises(ValueError):
            dual(**changes)
    with pytest.raises(ValueError):
        bridge.join(MODULE, [ROW], "")


def test_equivalence_classes_must_match_in_both_directions():
    x = dual()
    y = dict(x, key="b")
    z = dict(x, key="c", local="other", tagged="different")
    summary = bridge.compare([x, y, z])
    assert summary == bridge.compare([z, y, x]) and summary["types"] == 2
    for changed in [dict(y, tagged="different"), dict(y, local="other"), x]:
        with pytest.raises(ValueError):
            bridge.compare([x, changed, z])
