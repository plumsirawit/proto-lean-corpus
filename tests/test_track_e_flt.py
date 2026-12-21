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


def test_replay_resume_checks_pilot_before_expansion(monkeypatch, tmp_path):
    from lean_corpus.common import read_json, write_json

    source = tmp_path / "src/flt"
    source.mkdir(parents=True)
    (source / "demo").write_text("fixture")
    rows = [dict(module="demo", i=i) for i in range(47)]
    monkeypatch.setattr(flt, "selection", lambda project: ({}, rows))
    monkeypatch.setattr(
        flt, "environment", lambda *args: ({"dependencies": {"p": ["url", "rev"]}}, ())
    )
    called = []

    def fake(row, *args, **kwargs):
        called.append(row["i"])
        return dict(
            status="paired",
            checks=[
                dict(
                    evidence={"type_sha256": str(row["i"])},
                    cost={"cpu_s": 1, "peak_rss_kib": 100},
                )
            ]
            * 2,
        )

    monkeypatch.setattr(library, "check_source", fake)
    pilot = flt.process(tmp_path, 32, float("inf"))
    receipt = next(tmp_path.glob("fltchecks/*/summary-32.json"))
    assert read_json(receipt) == pilot
    write_json(receipt, {**pilot, "distinct_types": 31})
    with pytest.raises(ValueError, match="inconsistent"):
        flt.process(tmp_path, 47, float("inf"))
    assert sorted(called) == list(range(32))
    write_json(receipt, pilot)
    assert flt.process(tmp_path, 47, float("inf"))["checked"] == 47
    assert sorted(called) == list(range(47))
