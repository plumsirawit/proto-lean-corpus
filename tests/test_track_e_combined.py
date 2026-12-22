import pytest

from lean_corpus.track_e.combined import driver, split_output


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
