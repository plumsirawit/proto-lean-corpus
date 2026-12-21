"""Audit only paired names in their original compiled Batteries modules.

The overlap groups are a private review queue. No independence, mathematical
equivalence, rights or exclusion claims follow from the grouping.
"""

from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import time

from ..common import digest, file_hash, read_json, write_json
from . import cold, library
from .library import require, sha

PROBE = """module
import all Batteries.Data.MOD
meta import Lean
open Lean
meta partial def normalizeType : Expr → Expr
  | .lam _ t b bi => .lam .anonymous (normalizeType t) (normalizeType b) bi
  | .forallE _ t b bi => .forallE .anonymous (normalizeType t) (normalizeType b) bi
  | .letE _ t v b nd => .letE .anonymous (normalizeType t) (normalizeType v) (normalizeType b) nd
  | .app a b => .app (normalizeType a) (normalizeType b)
  | .proj n i a => .proj n i (normalizeType a)
  | .mdata _ a => normalizeType a
  | a => a

run_cmd do
  let env ← getEnv
  for n in (TARGETS : List String) do
    let name := n.toName
    let some (.thmInfo c) := env.find? name | throwError "not theorem"
    let some idx := env.getModuleIdxFor? name | throwError "missing module"
    let owner := env.header.moduleNames[idx.toNat]!
    let lvls := (List.range c.levelParams.length).map fun i => Level.param (.num .anonymous i)
    let ty := normalizeType (c.type.instantiateLevelParams c.levelParams lvls)
    let ax ← collectAxioms name
    let mut todo := c.value.getUsedConstants.toList
    let mut seen : NameSet := {}
    let mut refs : Array String := #[]
    let mut aux : Array String := #[]
    for _ in [:4096] do
      let x :: xs := todo | break
      todo := xs
      if seen.contains x then continue
      seen := seen.insert x
      if x.toString.contains (n ++ "._proof_") && env.getModuleIdxFor? x == some idx then
        let some (.thmInfo sub) := env.find? x | throwError "auxiliary"
        aux := aux.push x.toString
        todo := sub.value.getUsedConstants.toList ++ todo
      else
        refs := refs.push x.toString
    unless todo.isEmpty do throwError "support cap"
    let fields := [("owner", toJson owner.toString), ("name", toJson c.name.toString),
      ("type", toJson (reprStr ty)), ("proof", toJson refs), ("aux", toJson aux),
      ("refs", toJson (ty.getUsedConstants.map (·.toString))), ("axioms", toJson (ax.map (·.toString)))]
    IO.println ("AUDIT " ++ (Json.mkObj fields).compress)
"""


def query(module, names):
    require(
        module in library.MODULES and names and len(names) == len(set(names)), "scope"
    )
    require(
        all(re.fullmatch(r"[\w'?!]+(?:\.[\w'?!]+)*", n) for n in names), "unsafe name"
    )
    return PROBE.replace("MOD", module).replace(
        "TARGETS", json.dumps(names, ensure_ascii=False)
    )


def parse(output, module, expected):
    items = []
    for line in output.splitlines():
        require(line.startswith("AUDIT "), "unexpected message")
        item = json.loads(line[6:])
        name = item["name"]
        require(
            name in expected and item["owner"] == "Batteries.Data." + module,
            "module or identity",
        )
        require(sorted(item["axioms"]) == expected[name]["axioms"], "axiom mismatch")
        require(
            item["type"]
            and "…" not in item["type"]
            and name not in item["proof"] + item["refs"],
            "invalid dependency",
        )
        for key in ("proof", "refs", "aux"):
            item[key] = sorted(item[key])
        item["normalized"] = sha(item.pop("type"))
        items.append(item)
    require([x["name"] for x in items] == list(expected), "missing or duplicate target")
    return items


def groups(items):
    """Conservative connected components of type and reference-set matches."""
    parent = list(range(len(items)))

    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    signatures = [frozenset(item["refs"]) for item in items]
    counts = Counter(token for refs in signatures for token in refs)
    by_type = {}
    by_refs = {}
    postings = defaultdict(list)
    for i, refs in enumerate(signatures):
        previous = by_type.setdefault(items[i]["normalized"], i)
        parent[find(i)] = find(previous)
        same = by_refs.setdefault(refs, i)
        if same != i:
            # This also links empty sets as in the exhaustive rule.
            parent[find(i)] = find(same)
            continue
        # With Jaccard >= 4/5, each set can have at most floor(size/5)
        # unmatched tokens. In a shared total order the first common token
        # therefore appears in both prefixes. Rarest-first reduces postings.
        prefix = sorted(refs, key=lambda token: (counts[token], token))[
            : len(refs) // 5 + 1
        ]
        seen = set()
        for token in prefix:
            for j in postings[token]:
                if j in seen:
                    continue
                seen.add(j)
                other = signatures[j]
                a, b = len(refs), len(other)
                if 5 * min(a, b) < 4 * max(a, b):
                    continue
                if 9 * len(refs & other) >= 4 * (a + b):
                    parent[find(i)] = find(j)
            postings[token].append(i)
    bins = defaultdict(list)
    for i, x in enumerate(items):
        bins[find(i)].append(x["key"])
    return sorted(sorted(v) for v in bins.values())


def paired(folder, tools, root):
    meta = read_json(folder / "inputs.json")
    project = root / "src/batteries"
    lib = project / ".lake/build/lib/lean"
    pins = library.pin(project, tools, lib)
    selection = library.inventory(project)
    require(
        meta == dict(pins=pins, selection=selection)
        and folder.name == digest(dict(pins=pins, selection=digest(selection))),
        "source or environment drift",
    )
    jobs = defaultdict(dict)
    for row in selection["rows"]:
        key = digest([folder.name, row])
        record = read_json(folder / (key + ".json"))
        result = record["result"]
        require(
            record["key"] == key and record["checksum"] == digest([key, result]),
            "corrupt record",
        )
        if result["status"] != "paired":
            continue
        a, b = result["checks"]
        raw = library.paths(project)[row["module"]].read_bytes()
        for fresh, check in enumerate((a, b)):
            program, name = library.source_for(raw, row, fresh)
            evidence = check["evidence"]
            require(
                check["source"] == sha(program)
                and evidence["qualified"].split(".")[-1] == name
                and evidence["type_sha256"] == sha(evidence["type_repr"]),
                "unbound record",
            )
        require(
            all(
                a["evidence"][k] == b["evidence"][k] for k in ("type_sha256", "axioms")
            ),
            "mismatch",
        )
        name = a["evidence"]["qualified"]
        job = jobs[row["module"]]
        require(name not in job, "duplicate")
        job[name] = dict(
            key=key,
            axioms=a["evidence"]["axioms"],
            receipt=record["checksum"],
            body=row["body"],
        )
    return jobs, lib


def inspect(folder: Path, root: Path, tools: Path, deadline: int):
    jobs, lib = paired(folder, tools, root)
    pins = dict(
        parent=folder.name,
        records=digest(jobs),
        implementation=file_hash(Path(__file__)),
    )
    dest = root / "structural" / digest(pins)
    dest.mkdir(parents=True, exist_ok=True)
    items = []
    costs = []
    for module, expected in jobs.items():
        for i in range(0, len(expected), 32):
            require(
                time.time() < deadline - 65
                and not (root / "STOP").exists()
                and len(costs) < 40,
                "bounded run ended",
            )
            chunk = dict(list(expected.items())[i : i + 32])
            source = query(module, list(chunk))
            path = dest / (sha(source) + ".json")
            if path.exists():
                record = read_json(path)
                require(
                    record["key"]
                    == digest([pins, source, record["output"], record["cost"]]),
                    "probe drift",
                )
                output, cost = record["output"], record["cost"]
            else:
                output, cost = cold.run(tools, source, (lib,))
                write_json(
                    path,
                    dict(
                        key=digest([pins, source, output, cost]),
                        cost=cost,
                        output=output,
                    ),
                )
            costs.append(cost)
            for x in parse(output, module, chunk):
                items.append({**x, **expected[x["name"]]})
    require(paired(folder, tools, root)[0] == jobs, "changed receipts")
    clusters = groups(items)
    summary = dict(
        paired=len(items),
        normalized_types=len({x["normalized"] for x in items}),
        reference_sets=len({tuple(x["refs"]) for x in items}),
        components=len(clusters),
        largest=max(map(len, clusters), default=0),
        component_sizes=dict(Counter(map(len, clusters))),
        distinct_bodies=len({x["body"] for x in items}),
        with_auxiliary=sum(bool(x["aux"]) for x in items),
        internal_links=sum(
            len(set(x["proof"]) & {y["name"] for y in items}) for x in items
        ),
        calls=len(costs),
        cpu_s=round(sum(c["cpu_s"] for c in costs), 2),
        uses=[],
        clearance="unresolved",
    )
    write_json(
        dest / "audit.json",
        dict(pins=pins, summary=summary, items=items, components=clusters, uses=[]),
    )
    return summary
