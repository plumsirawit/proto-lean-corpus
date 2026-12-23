"""Experimental E-Opt co-observation of original proof and statement syntax.

The trusted existing collectors are composed into one driver; each invocation
still runs in a fresh cold sandbox. Existing collector templates stay pinned.
"""

from pathlib import Path


def driver(*, include_boundaries=False):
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
    helpers = inspect_helpers + "\n" + candidate_helpers + "\n"
    if include_boundaries:
        boundary = (base / "Boundary.lean").read_text()
        boundary_header = "import Lean\n\nopen Lean Lean.Elab\n"
        pending_marker = "  let mut pending := targets\n"
        syntax_marker = '    let some stx := front.commands.back? | throw (IO.userError "missing syntax")\n'
        end_marker = '  unless pending.isEmpty do throw (IO.userError "missing target")\n'
        if (
            not boundary.startswith(boundary_header)
            or boundary.count(main_marker) != 1
            or any(batch.count(marker) != 1 for marker in (pending_marker, syntax_marker, end_marker))
        ):
            raise ValueError("full observer template drift")
        helpers += boundary.removeprefix(boundary_header).split(main_marker, 1)[0] + "\n"
        batch = batch.replace(pending_marker, pending_marker + "  let mut spans := #[]\n")
        batch = batch.replace(syntax_marker, syntax_marker + "    if let some span := boundary? stx then spans := spans.push span\n")
        batch = batch.replace(end_marker, end_marker + '  IO.println ("BOUNDARIES " ++ (Json.arr spans).compress)\n')
    return helpers + batch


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


def split_full_output(output, target_count):
    """Keep the complete forward outer-boundary stream distinct."""
    prefix, marker, payload = output.rpartition("BOUNDARIES ")
    if not marker or not payload.endswith("\n") or payload.count("\n") != 1:
        raise ValueError("missing combined boundary stream")
    proof, candidate = split_output(prefix, target_count)
    return proof, candidate, marker + payload
