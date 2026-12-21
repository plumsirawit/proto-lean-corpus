import time

import pytest

from lean_corpus.common import read_json, write_json
from lean_corpus.track_e import blocker, worklist


def test_independent_successor_and_restart(tmp_path):
    script = tmp_path / "probe.py"
    script.write_text(
        "import sys\nfrom pathlib import Path\nwith Path(sys.argv[1]).open('a') as f: f.write(sys.argv[2])\nsys.exit(int(sys.argv[2]))"
    )
    log = tmp_path / "log"
    jobs = [
        ("fail", script, [str(log), "1"], 10, []),
        ("child", script, [str(log), "2"], 10, ["fail"]),
        ("independent", script, [str(log), "0"], 10, []),
    ]
    deadline = time.time() + 60
    stop = tmp_path / "STOP"
    stop.touch()
    worklist.dispatch(tmp_path, jobs, deadline, [stop])
    assert not log.exists()
    for _ in range(2):
        worklist.dispatch(tmp_path, jobs, deadline, [])
    assert log.read_text() == "10"
    s = read_json(tmp_path / "state.json")["stages"]
    assert [s[j[0]]["status"] for j in jobs] == ["held", "skipped", "done"]
    script.write_text("raise AssertionError")
    with pytest.raises(ValueError, match="plan changed"):
        worklist.dispatch(tmp_path, jobs, deadline, [])


def test_cutoff_survives_restart(tmp_path):
    script = tmp_path / "probe.py"
    script.write_text("import time\ntime.sleep(8)")
    jobs = [("slow", script, [], 0.15, [])]
    end = time.time() + 60
    worklist.dispatch(tmp_path, jobs, end, [])
    path = tmp_path / "state.json"
    data = read_json(path)
    stage = data["stages"]["slow"]
    assert stage["reason"] == "timeout"
    stage["status"] = "interrupted"
    write_json(path, data)
    worklist.dispatch(tmp_path, jobs, end, [])
    after = read_json(path)["stages"]["slow"]
    assert after["status"] == "held" and after["attempts"] == 1
    assert after["cutoff"] == stage["cutoff"]


def test_blocker_truth_table_and_isomorphisms():
    graphs = list(blocker.families(6, 36, 21))
    assert len(graphs) == len(set(graphs)) == 36
    for edges in graphs:
        dual = blocker.blocker(edges)
        assert blocker.blocker(dual) == edges
        assert min(blocker.canonical(edges), blocker.canonical(dual)) == edges
        rotated = tuple(((x << 1) & 63) | (x >> 5) for x in edges)
        assert blocker.canonical(rotated) == blocker.canonical(edges)
        for mask in range(64):
            assert any(x & mask == x for x in edges) == all(x & mask for x in dual)
        header, proof = blocker.construct(edges, "sample")
        assert "↔" in header and "Or.elim" in proof and "And.intro" in proof
