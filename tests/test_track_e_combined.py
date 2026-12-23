import pytest

from lean_corpus.track_e.combined import driver, split_full_output, split_output
from lean_corpus.track_e.combined_trial import compare_arms
from lean_corpus.track_e.e_opt import SEMANTIC_FIELDS


def test_combined_driver_keeps_both_collectors_and_single_frontend():
    text = driver()
    assert text.count("unsafe def main : IO Unit := do") == 1
    assert text.count("Frontend.processCommand.run") == 1
    assert text.count("(mainModule := `Task)") == 1
    assert "let obj ← collect prev front.commandState.env name stop" in text
    assert 'IO.println ("CANDIDATE " ++ obj.compress)' in text


def test_combined_output_demultiplexes_and_rejects_incomplete_output():
    assert split_output("TRACK_E {}\nCANDIDATE {}\n", 1) == (
        "TRACK_E {}\n", "CANDIDATE {}\n"
    )
    with pytest.raises(ValueError, match="unexpected combined"):
        split_output("TRACK_E {}\n", 1)
    with pytest.raises(ValueError, match="unexpected combined"):
        split_output("CANDIDATE {}\nTRACK_E {}\n", 1)


def test_full_driver_collects_original_boundaries_in_same_frontend():
    text = driver(include_boundaries=True)
    assert text.count("unsafe def main : IO Unit := do") == 1
    assert text.count("Frontend.processCommand.run") == 1
    assert "if let some span := boundary? stx" in text
    assert split_full_output("TRACK_E {}\nCANDIDATE {}\nBOUNDARIES []\n", 1) == (
        "TRACK_E {}\n", "CANDIDATE {}\n", "BOUNDARIES []\n"
    )
    with pytest.raises(ValueError, match="missing combined boundary"):
        split_full_output("TRACK_E {}\nCANDIDATE {}\n", 1)


def test_independent_observer_arms_compare_complete_evidence():
    proof = {key: key for key in SEMANTIC_FIELDS}
    original = dict(proof=[proof], candidate=[{"type": "fixture"}], boundaries={"output": "fixture"})
    same = dict(original, proof=[dict(proof, cost=4)])
    assert compare_arms(original, same, True) == dict(proof=["match"], candidate=["match"], boundaries="match")
    bad = dict(same, proof=[dict(proof, output="different")], boundaries=None)
    assert compare_arms(original, bad, True) == dict(proof=["disagree"], candidate=["match"], boundaries="unresolved")
