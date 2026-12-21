import pytest

from lean_corpus.common import canonical, digest
from lean_corpus.track_e import projection as p, cold
from lean_corpus.track_e.fixture import sha


def example():
    name = "testOnly"
    head = f"theorem {name} : True "
    text = head + ":= True.intro"
    start = len(head)
    t = [0, ["const", [None, "True"], []]]
    feature = dict(
        name=name,
        nameEnd=16,
        assignment=start,
        stop=len(text),
        ranges=[[17, 18], [19, 23]],
        type=t,
    )
    local = dict(
        key="id",
        path="example",
        offsets=[0, len(text)],
        name=name,
        prefix=sha(""),
        body=sha(" True.intro"),
        declaration=sha(text),
        compiled=True,
        stable=True,
        paired=True,
        uses=[],
        normalized=digest("norm"),
        revision="rev",
        environment=digest({}),
        proof=[],
        refs=[],
        axioms=[],
    )
    row = dict(
        parent="p",
        role="strict",
        uses=[],
        local_receipt=local,
        syntax=dict(
            key="id",
            assignment=[start, start + 2],
            statement=[0, start],
            proof=[start + 2, len(text)],
            uses=[],
        ),
        compiled_keys=dict(key="id", local=digest("norm"), tagged=digest(t), uses=[]),
    )
    source = dict(
        revision="rev",
        environment={},
        license="MIT",
        permission=None,
        teacher=None,
        files={"example": dict(sha256=sha(text), uses=[])},
    )
    stage = dict(rows=[row], uses=[], source_reviews={"p": source})
    return (
        stage,
        sha(canonical(stage) + "\n"),
        {"id": digest(0)},
        {"id": feature},
        {"example": text.encode()},
    )


def test_screening_only():
    params = example()
    c, m, v, lookup = p.assemble(*params)
    assert c["uses"] == [] and len(m) == len(v) == len(lookup) == 1
    assert set(m[0]) == {"handle", "binding", "role", "family", "type_key"}
    assert set(v[0]) == {"handle", "statement", "structural", "windows", "subtrees"}
    assert v[0]["statement"] == digest([":", "True"])
    assert v[0]["windows"] == [digest([":", "True"])]
    assert "True" not in canonical([c, m, v]) and "testOnly" not in canonical([c, m, v])
    assert p.assemble(*params) == (c, m, v, lookup)


def test_scope_and_syntax_fail_closed():
    s, h, k, obs, files = example()
    s["rows"][0]["role"] = "context"
    with pytest.raises(ValueError, match="inventory"):
        p.assemble(s, h, k, obs, files)
    with pytest.raises(ValueError, match="invalid context"):
        p.assemble(s, sha(canonical(s) + "\n"), k, obs, files)
    s, h, k, obs, files = example()
    obs["id"]["ranges"][1][1] += 4
    with pytest.raises(ValueError, match="syntax"):
        p.assemble(s, h, k, obs, files)
    with pytest.raises(ValueError, match="inventory"):
        p.assemble(s, h, {}, obs, files)


def test_preserve_nested_assignment_and_unicode():
    src = "x := α :=".encode()
    assert p.tokens(src, 0, 8, [[0, 1], [0, 1], [2, 4], [5, 7]]) == ["x", ":=", "α"]
    with pytest.raises(ValueError):
        p.tokens(src, 0, 8, [[0, 1], [5, 7]])
    term = ["app", ["b", 0], ["b", 1]]
    assert p.trees([0, term]) == [digest(term)]


@pytest.mark.parametrize(
    "args",
    [
        dict(observation="other"),
        dict(observation="prefix", boundaries=True),
        dict(observation="candidate", structural=True),
        dict(observation="prefix", project_module="Foo"),
    ],
)
def test_observer_isolation(args):
    with pytest.raises(ValueError):
        cold.run(None, "", **args)
