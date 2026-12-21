import json
import pytest

from lean_corpus.track_e import relations as r


def test_diagonal_and_connected_distinct():
    # Empty on two points is strict, but disconnected even after adding identity.
    assert r.oracle("add", 2, 0) == [True, True, True, False] * 2
    # A two-point linear order remains connected when made strict.
    assert r.oracle("remove", 2, 0b1011) == [True] * 8
    assert r.oracle("classes", 2, 0b1001) == [True] * 4
    assert not r.oracle("ext", 2, 0)[-1]
    assert r.oracle("ext", 2, 0b0010)[-1]
    for kind in r.ANNOTATIONS.values():
        assert all(r.oracle(kind, 0, 0))
        assert "Type u" in r.header(kind)


def test_relation_alias_and_direction_changes_rejected():
    for text in (r"\olref{order}", "If < is a partial order then", r"\input{orders}"):
        with pytest.raises(ValueError):
            r.parse(text)


@pytest.mark.parametrize("kind", list(r.ANNOTATIONS.values()))
def test_every_intermediate_predicate_checked(kind):
    _, expected = r.query(kind)
    assert len(expected) == 531
    chunks = [expected[:1], expected[1:3], expected[3:19], expected[19:]]

    def render():
        return "\n".join(map(json.dumps, chunks))

    r.validate_finite(render(), expected)
    with pytest.raises(ValueError):
        r.validate_finite(render() + "[]", expected)
    frozen = json.loads(json.dumps(expected))
    chunks[2][0][0] = not chunks[2][0][0]
    with pytest.raises(ValueError):
        r.validate_finite(render(), frozen)
