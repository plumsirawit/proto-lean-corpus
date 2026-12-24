"""Only invented cases. Run in the approved isolated, pinned Lean environment."""
import json
from pathlib import Path
import subprocess

checker = Path(__file__).with_name("NativeChain.lean")
closed = "import Lean\nexample (p : Prop) (h : p) : p := by\n  skip\n  exact h"
# A valid nested tactic has a closed parent. The open control instead uses
# an explicit placeholder tactic which closes the goal but leaves a sorry.
placeholder = "import Lean\nexample : True := by\n  sorry"
for mode, expected, source in [
    ("review", "compare_receipt", closed),
    ("missing", "missing", closed),
    ("ambiguous", "ambiguous", closed),
    ("broken", "continuation", closed),
    ("review", "incomplete", placeholder),
    ("open_control", "open", closed),
]:
    frame = [source, ["Synthetic.lean", [mode, [12, len(source.encode())]]]]
    run = subprocess.run(
        ["lean", "-j1", "-t0", "--run", str(checker)],
        input=json.dumps(frame) + "\n", text=True, capture_output=True, timeout=55,
    )
    if run.returncode:
        raise RuntimeError(run.stdout[:500] + run.stderr[:500])
    status, records = json.loads(run.stdout)
    if status != expected:
        raise ValueError((mode, expected, status))
    if status == "compare_receipt":
        assert records[-2][0] == "graphs" and records[-2][1] == records[-2][2]
        assert [x[0] for x in records].count("fresh") == 2
    print(mode, status, flush=True)
