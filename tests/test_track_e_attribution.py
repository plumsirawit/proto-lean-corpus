import pytest
from lean_corpus.track_e.attribution import assess


@pytest.mark.parametrize(
    "name",
    ["Claude", "OpenAI", "Codex", "GPT-5.2", "AI-assisted", "llm_generated", "chatGPT"],
)
def test_credit_only(name):
    report = assess("/-\nAuthors: Sample, " + name + "\n-/")
    assert report["disposition"] == "attribution_recorded"
    assert report["signals"][0]["line"] == 2
    assert not report["uses"]


def test_no_automatic_admission():
    assert assess("This is a sample.")["uses"] == []
    assert assess("harmonic function")["disposition"] == "attribution_recorded"
    assert assess("disharmonic")["disposition"] == "no_marker_found"
