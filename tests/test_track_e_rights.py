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


def graph(label="MIT", init="random", method="symbolic", override=None, teacher=None):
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
            evidence=teacher if role == "teacher" else {"test": True},
            **extra,
        )
        nodes[digest(node)] = node
        return digest(node)

    src = add("source", [])
    teachers = [add("teacher", [])] if teacher else []
    proof = add("supervision", [src, *teachers], method=method)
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


def test_role_bound_restoration_and_new_vetoes():
    assert not rights.ACTIVE_ORIGIN_HOLDS
    assert len(rights.HISTORICAL_WITHDRAWALS) == 26
    assert len(rights.V3) == 9 and len(rights.PILOT) == 2
    for revoked in rights.HISTORICAL_WITHDRAWALS:
        for role in ("tokenizer", "fit_data", "source"):
            message = (
                "consumer lineage"
                if revoked in rights.CONSUMER_MANAGED
                else "withdrawn ancestry"
            )
            with pytest.raises(ValueError, match=message):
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

    with pytest.raises(ValueError, match="immutable batch identifier"):
        logic.build(*([None] * 7))
    with pytest.raises(ValueError, match="immutable batch identifier"):
        logic.rights_record(*([None] * 6))


def test_model_requires_actual_terms_review():
    evidence = dict(
        identity="fixture",
        revision="v1",
        terms_sha256=digest("terms"),
        output_review="fixture grant for training",
    )
    rights.verify(
        graph(method="model", teacher=evidence), digest("checkpoint"), "training"
    )
    del evidence["output_review"]
    with pytest.raises(ValueError, match="teacher evidence"):
        rights.verify(
            graph(method="model", teacher=evidence), digest("checkpoint"), "training"
        )


def test_restoration_is_exact_use_and_graph(monkeypatch):
    from hashlib import sha256
    from lean_corpus.common import canonical

    record = graph()
    artifact = digest("checkpoint")
    monkeypatch.setattr(rights, "PILOT_MANIFEST", artifact)
    monkeypatch.setattr(
        rights, "PILOT_SIDECAR", sha256((canonical(record) + "\n").encode()).hexdigest()
    )
    assert rights.restored(record, artifact, "proof_supervision")
    assert not rights.restored(record, artifact, "training")
    assert not rights.restored(record, digest("other"), "proof_supervision")
    record["extra"] = 1
    assert not rights.restored(record, artifact, "proof_supervision")
