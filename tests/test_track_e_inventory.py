import pytest

from lean_corpus.track_e import inventory, library


def test_profile_evidence_is_separate():
    raw = b"theorem ex (p : Prop) (h : p) : p := h"
    (row,) = library.proposals(raw.decode(), "file")
    calls = []
    for fresh in (False, True):
        text, name = inventory.source(raw, row, fresh)
        calls.append(
            dict(
                qualified=name,
                source=library.sha(text),
                uses=[],
                axioms=[],
                type_sha256="signature",
                type_refs=["Prop"],
                proof_refs=[],
            )
        )

    def join(compiled=None):
        return inventory.observation(
            raw, row, calls, compiled, revision="rev", path="f", environment="env"
        )

    item = join()
    assert item["stable"] and not item["compiled"] and not item["uses"]
    assert inventory.summarize([item])["source_bytes"] == len(raw)
    with pytest.raises(ValueError, match="duplicate span"):
        inventory.summarize([item, item])
    compiled = dict(
        name="ex",
        body=row["body"],
        signature=True,
        support=True,
        refs=["Prop"],
        proof=[],
    )
    assert join(compiled)["compiled"]
    calls[1]["proof_refs"] = ["Classical.choice"]
    assert join()["paired"] and not join()["stable"]
    calls[1]["type_sha256"] = "other"
    assert not join()["paired"]
    compiled["name"] = "different"
    with pytest.raises(ValueError, match="compiled join"):
        join(compiled)
    calls[0]["source"] = "wrong"
    with pytest.raises(ValueError, match="check mismatch"):
        join()
