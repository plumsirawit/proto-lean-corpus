"""Instrument a reviewed NativeChain source without changing receipt JSON.

One monotonic clock per process. Durations include nested Lean work (for
example, metaprogram execution is included in replay). No per-goal content
or clocks are added to the receipt. This is an experimental driver only.
"""
import sys
from pathlib import Path


def replace_one(s, before, after):
    if s.count(before) != 1:
        raise ValueError("unsupported verifier shape")
    return s.replace(before, after)


def instrument(s):
    s = replace_one(s, "private def verify ", """
private def tick (times : IO.Ref (Array (String × Nat))) (phase : String) : IO Unit := do
  let now ← IO.monoNanosNow
  times.modify fun xs => xs.push (phase, now)

private def verify (times : IO.Ref (Array (String × Nat))) """)
    for line, phase, spaces in [
        ("initSearchPath (← findSysroot)", "entry", 2),
        ("let input ← IO.getStdin", "initialize", 2),
        ("let input := Parser.mkInputContext source file", "read", 2),
        ("let (env, diagnostics) ← processHeader", "header", 2),
        ("let frontend ← IO.processCommands", "imports", 2),
        ("let state := frontend.commandState", "prefix", 2),
        ("let mut initialHit", "parent", 2),
        ("let mut hits := #[]", "prepare", 4),
        ('if mode == "missing"', "lookup", 4),
        ("let literal :=", "views", 4),
        ("expected := expected.push", "parse", 4),
        ("initial.runMetaM {} do", "before_replay", 2),
        ("let replay ← instantiateMVars", "replay", 4),
        ("checkEncoding", "instantiate", 4),
        ("log.modify fun a => a.push (Json.arr", "graphs", 4),
    ]:
        key = "\n" + " " * spaces + line
        s = replace_one(s, key, "\n" + " " * spaces + f'tick times "{phase}"' + key)
    s = replace_one(s, '  tick times "entry"', '  let times ← IO.mkRef #[]\n  tick times "entry"')
    s = replace_one(s, "← verify source", "← verify times source")
    return replace_one(s, "  IO.println (toJson (result, ← receipt.get)).compress",
                       """  tick times "comparison"
  let output := (toJson (result, ← receipt.get)).compress
  tick times "serialize"
  IO.println output
  tick times "write"
  IO.eprintln (toJson (← times.get)).compress""")


def phases(events):
    if not events or events[0][0] != "entry" or events[-1][0] != "write":
        raise ValueError("incomplete timings")
    ns = {}
    for (_, lo), (label, hi) in zip(events, events[1:]):
        if type(lo) is not int or type(hi) is not int or hi < lo:
            raise ValueError("invalid monotonic timestamps")
        ns[label] = ns.get(label, 0) + hi - lo
    return ns


if __name__ == "__main__":
    with Path(sys.argv[2]).open("x") as output:
        output.write(instrument(Path(sys.argv[1]).read_text()))
