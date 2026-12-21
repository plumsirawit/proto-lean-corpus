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


def graph(label="MIT", init="random", method="symbolic", override=None):
    nodes = {}

    def add(role, parents, **extra):
        node = dict(
            role=role,
            sha256=(override or {}).get(role, digest(role)),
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


def test_consumer_withdrawal_transitive_and_nonoptional():
    assert len(rights.WITHDRAWN) == 26
    assert len(rights.V3) == 9 and len(rights.PILOT) == 2
    for revoked in rights.WITHDRAWN:
        for role in ("tokenizer", "fit_data", "source"):
            with pytest.raises(ValueError, match="withdrawn ancestry"):
                rights.verify(
                    graph(override={role: revoked}),
                    digest("checkpoint"),
                    "training",
                    additional_holds=[],
                )
    with pytest.raises(ValueError, match="withdrawn ancestry"):
        rights.verify(
            graph(),
            digest("checkpoint"),
            "training",
            additional_holds=[digest("source")],
        )
    with pytest.raises(ValueError, match="withdrawn artifact"):
        rights.verify(
            graph(),
            digest("checkpoint"),
            "training",
            additional_holds=[digest("checkpoint")],
        )


def test_historical_pilot_stops_before_source_or_rights_access():
    from lean_corpus.track_e import logic

    with pytest.raises(ValueError, match="withdrawn batch"):
        logic.build(*([None] * 7))
    with pytest.raises(ValueError, match="withdrawn batch"):
        logic.rights_record(*([None] * 6))
