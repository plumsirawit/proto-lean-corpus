"""Original-prefix diagnostics on reviewed positives. No adapter or export.

Search is a fixed grammatical product of Lean tactics. Never interpolate
text from a solution into the replacement proof or render the private prefix.
"""

from itertools import product
import json
import re

from . import cold, library
from .library import require, sha

CHEAP = ("rfl", "simp", "grind", "aesop")
OPENERS = (
    "ext",
    "constructor",
    "intro",
    "funext",
    "ext <;> constructor",
    "constructor <;> intro",
)
FINISHERS = ("simp_all", "grind", "aesop")
SEARCH = tuple(f"{x} <;> {y}" for x, y in product(OPENERS, FINISHERS))
PROBE = """
run_cmd do
  let some (.thmInfo c) := (← Lean.getEnv).find? ``NAME | throwError "not theorem"
  let env ← Lean.getEnv
  let mut todo := c.value.getUsedConstants.toList
  let mut seen : Lean.NameSet := {}
  let mut refs : Array String := #[]
  for _ in [:4096] do
    let x :: xs := todo | break
    todo := xs
    if seen.contains x then continue
    seen := seen.insert x
    if x.toString.contains (c.name.toString ++ "._proof_") then
      let some (.thmInfo sub) := env.find? x | throwError "auxiliary"
      todo := sub.value.getUsedConstants.toList ++ todo
    else
      refs := refs.push x.toString
  unless todo.isEmpty do throwError "support cap"
  IO.println ("DIRECT " ++ (Lean.toJson refs).compress)
"""


def locate(row, raw):
    import hashlib

    require(
        hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == row["blob"],
        "wrong blob",
    )
    require(row["line"] >= 1 and row["length_utf8"] > 0, "invalid location")
    prefix = b"".join(raw.splitlines(True)[: row["line"] - 1])
    declaration = raw[len(prefix) : len(prefix) + row["length_utf8"]].decode()
    head, sep, body = declaration.partition(":=")
    require(
        sep
        and all(
            sha(value) == row[key + "_sha256"]
            for key, value in (
                ("declaration", declaration),
                ("header", head + sep),
                ("body", body),
            )
        ),
        "bad span",
    )
    name = re.match(
        r"^(?:theorem|lemma) ((?:[a-zA-Z_][\w'?!]*\.)*[a-zA-Z_][\w'?!]*)\s", head
    )
    require(name and not library.UNSAFE.search(declaration), "unsupported declaration")
    return prefix.decode(), head + sep, body, name[1], name.start(1)


def source(parts, method, fresh):
    prefix, head, body, original, pos = parts
    require(method in (None, *CHEAP, *SEARCH), "outside search grammar")
    name = original
    if fresh:
        name = original + "_teReplay"
        require(name not in prefix + head + body, "collision")
        head = head[:pos] + name + head[pos + len(original) :]
    if method is not None:
        body = " by " + method
    return prefix + head + body + "\n" + (library.PROBE + PROBE).replace(
        "NAME", name
    ), name


def inspect(stdout, name):
    main, sep, footer = stdout.rpartition("\nDIRECT ")
    if not sep or footer.count("\n") != 1 or not footer.endswith("\n"):
        return None
    evidence = library.report(main, name.split(".")[-1])
    if not evidence:
        return None
    refs = json.loads(footer)
    require(
        isinstance(refs, list)
        and all(isinstance(x, str) for x in refs)
        and evidence["qualified"] not in refs,
        "bad premises",
    )
    # A generated helper can conceal the real premises. Do not count it
    # as a new path. Treat such cases as unresolved.
    if any(evidence["qualified"] + "." in x or "._proof_" in x for x in refs):
        return None
    return dict(
        signature=evidence["type_sha256"],
        axioms=evidence["axioms"],
        refs=sorted(set(refs)),
        qualified=evidence["qualified"],
    )


def attempt(parts, tools, libs, method, fresh):
    task, name = source(parts, method, fresh)
    rec = dict(method=method, fresh=fresh, source=sha(task), uses=[])
    try:
        output, cost = cold.run(tools, task, libs, compact_stack=True)
    except cold.CheckFailure as err:
        if err.status != 1 or "error:" not in str(err):
            raise
        return dict(**rec, status="unresolved", cost=err.cost, diagnostic=sha(str(err)))
    evidence = inspect(output, name)
    return dict(
        **rec,
        status="checked" if evidence else "ambiguous",
        cost=cost,
        output=sha(output),
        evidence=evidence,
    )


def pair(one, two, original=None):
    require(
        one["method"] == two["method"]
        and one["fresh"] is False
        and two["fresh"] is True
        and one["source"] != two["source"],
        "role drift",
    )
    if one["status"] != "checked" or two["status"] != "checked":
        return False
    a, b = one["evidence"], two["evidence"]
    require(
        a["qualified"] + "_teReplay" == b["qualified"]
        and all(a[k] == b[k] for k in ("signature", "axioms", "refs")),
        "fresh drift",
    )
    if original is not None:
        require(
            original["signature"] == a["signature"]
            and a["qualified"] == original["qualified"],
            "target drift",
        )
    return True


def search(parts, run):
    """Complete all four controls before the predeclared sequence search."""

    def paired(method, orig=None):
        one = run(method, False)
        if one["status"] != "checked":
            return None
        two = run(method, True)
        return one["evidence"] if pair(one, two, orig) else None

    original = paired(None)
    if original is None:
        return dict(status="unresolved_original", uses=[])
    controls = []
    for method in CHEAP:
        if paired(method, original):
            controls.append(method)
    if controls:
        return dict(status="control_solved", controls=controls, uses=[])
    for method in SEARCH:
        evidence = paired(method, original)
        if evidence:
            left, right = set(original["refs"]), set(evidence["refs"])
            if left != right and parts[2].strip() != "by " + method:
                return dict(
                    status="changed_support",
                    method=method,
                    steps=method.count("<;>") + 1,
                    removed=sorted(left - right),
                    added=sorted(right - left),
                    uses=[],
                )
    return dict(status="no_increment", uses=[])
