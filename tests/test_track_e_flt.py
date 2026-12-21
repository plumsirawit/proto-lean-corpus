import pytest
from lean_corpus.track_e import flt, library


def test_keywords_and_unchanged_utf8_offsets():
    text = "-- greek α\nlemma sample (p : Prop) (h : p) : p := h\n"
    assert not list(library.proposals(text, "test"))
    (row,) = library.proposals(text, "test", flt.START)
    assert text.encode()[row["start"] :].startswith(b"lemma sample")
    assert library.source_for(text.encode(), row, False)[0].startswith(text)


def test_quarantined_even_with_success():
    rec = dict(
        status="paired",
        checks=[
            dict(
                evidence={"type_sha256": "demo"}, cost={"cpu_s": 1, "peak_rss_kib": 100}
            )
        ]
        * 2,
    )
    metrics = flt.summary([rec, rec])
    assert (
        metrics["distinct_types"] == 1
        and metrics["checked"] == 2
        and metrics["uses"] == []
    )


def test_replay_blocks_axiom_drift(monkeypatch):
    text = "lemma sample : True := trivial\n"
    (row,) = library.proposals(text, "test", flt.START)

    def run(tools, program, libraries, **kwargs):
        name = program.split()[1]
        ax = "propext" if name == "sample" else "Quot.sound"
        return f"'{name}' depends on axioms: [{ax}]\n@{name} : True\n", {}

    monkeypatch.setattr(library.cold, "run", run)
    with pytest.raises(ValueError, match="drift"):
        library.check_source(row, text.encode(), None, ())
