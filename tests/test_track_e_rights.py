import pytest

from lean_corpus.common import digest
from lean_corpus.track_e import rights


@pytest.mark.parametrize(
    "label",
    ["GPL-3.0", "MPL-2.0", "LGPL-3.0", "AGPL-3.0", "CC-BY-SA-4.0", "arXiv", "custom"],
)
def test_yellow(label):
    assert rights.classify(label) == "YELLOW"


@pytest.mark.parametrize(
    "label", [None, "CC-BY-NC-4.0", "CC-BY-ND-4.0", "CC-BY-NC-SA-4.0", "NONE"]
)
def test_red(label):
    assert rights.classify(label) == "RED"
    assert rights.classify("MIT", objection=True) == "RED"
    assert rights.classify("MIT", unauthorized=True) == "RED"


def graph(label="MIT", init="random", method="symbolic"):
    nodes = {}

    def add(role, parents, **extra):
        node = dict(
            role=role,
            sha256=digest(role),
            parents=parents,
            review="GREEN",
            license=label if role == "source" else "Apache-2.0",
            objections=False,
            unauthorized=False,
            uses=["training"],
            evidence={"test": True},
            **extra,
        )
        nodes[digest(node)] = node
        return digest(node)

    src = add("source", [])
    proof = add("supervision", [src], method=method)
    batch = add("batch", [proof])
    fit = add("fit_data", [src])
    tokenizer = add("tokenizer", [fit])
    training = add("training_data", [batch])
    root = add("checkpoint", [training, tokenizer], initialization=init)
    return dict(
        schema=rights.POLICY,
        artifact_sha256=digest("checkpoint"),
        root=root,
        nodes=nodes,
    )


def test_checkpoint_closure():
    def check(record):
        rights.verify(record, digest("checkpoint"), "training")

    check(graph())
    for record in [
        graph("CC-BY-NC-4.0"),
        graph("GPL-3.0"),
        graph(init="resume"),
        graph(method="model"),
    ]:
        with pytest.raises(ValueError):
            check(record)
    r = graph()
    r["nodes"][r["root"]]["evidence"] = {}
    with pytest.raises(ValueError):
        check(r)
    r = graph()
    del r["nodes"][next(iter(r["nodes"]))]
    with pytest.raises(ValueError):
        check(r)
    with pytest.raises(ValueError):
        rights.verify(graph(), digest("checkpoint"), "retrieval")
    with pytest.raises(ValueError):
        rights.verify(graph(), digest("other"), "training")
