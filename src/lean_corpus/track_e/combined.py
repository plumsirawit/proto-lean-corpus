"""Experimental E-Opt co-observation of original proof and statement syntax.

The trusted existing collectors are composed into one driver; each invocation
still runs in a fresh cold sandbox. Existing collector templates stay pinned.
"""

from pathlib import Path


def driver():
    base = Path(__file__).resolve().parent
    inspect = (base / "Inspect.lean").read_text()
    candidate = (base / "Candidate.lean").read_text()
    batch = (base / "BatchInspectMain.lean.inc").read_text()
    encoder = (base / "Tagged.lean.inc").read_text().replace("private meta ", "private ")
    main_marker = "\nunsafe def main : IO Unit := do\n"
    header = "import Lean\nopen Lean Lean.Elab\n"
    observation_marker = "    let thm ← declaration cmd\n"
    environment_marker = "let env := state.commandState.env"
    print_marker = '        IO.println ("TRACK_E " ++ obj.compress)\n'
    if (
        inspect.count(main_marker) != 1
        or not candidate.startswith(header)
        or candidate.count(main_marker) != 1
        or candidate.count(observation_marker) != 1
        or candidate.count(environment_marker) != 1
        or candidate.count("-- INSERT TAGGED ENCODER") != 1
        or batch.count(print_marker) != 1
    ):
        raise ValueError("combined observer template drift")
    inspect_helpers = inspect.split(main_marker, 1)[0]
    candidate_helpers = candidate.removeprefix(header).split(main_marker, 1)[0]
    candidate_helpers = candidate_helpers.replace("-- INSERT TAGGED ENCODER", encoder)
    observer = observation_marker + candidate.split(observation_marker, 1)[1]
    observer = observer.replace(environment_marker, "let env := front.commandState.env")
    if not observer.rstrip().endswith('IO.println ("CANDIDATE " ++ obj.compress)'):
        raise ValueError("unexpected candidate observer end")
    observer = "\n".join("    " + line if line else line for line in observer.splitlines()) + "\n"
    batch = batch.replace(print_marker, print_marker + "        let cmd := stx\n" + observer)
    return inspect_helpers + "\n" + candidate_helpers + "\n" + batch


def split_output(output, target_count):
    """Require one original proof and one candidate line per requested target."""
    lines = output.splitlines(keepends=True)
    if (
        len(lines) != target_count * 2
        or any(not line.startswith("TRACK_E ") or not line.endswith("\n") for line in lines[::2])
        or any(not line.startswith("CANDIDATE ") or not line.endswith("\n") for line in lines[1::2])
    ):
        raise ValueError("unexpected combined observer output")
    return "".join(lines[::2]), "".join(lines[1::2])
