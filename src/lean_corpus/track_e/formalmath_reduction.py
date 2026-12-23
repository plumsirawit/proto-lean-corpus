"""Offline Programme A diagnostic checks. No Lean execution or role grants.

Reference: track_d2/programme_c at 29650272. Only pass records whose original
source, replay, and notice bindings have already been checked. A diagnostic
match is insufficient for contribution, admission or a split assignment.
"""

from dataclasses import dataclass
from hashlib import sha256
import json


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def literal_id(goal, tactic):
    """Match span_census.digest before any rendering or whitespace edits."""
    raw = json.dumps([goal, tactic], ensure_ascii=True, separators=(",", ":"))
    return sha256(raw.encode("ascii")).hexdigest()


@dataclass(frozen=True)
class Occurrence:
    declaration: str
    goal: str
    tactic: str
    uid: str
    decision: str


def diagnostic_counts(rows):
    """Mirror range_group's exact-goal closure on a complete matched inventory.

    Only counts are returned. A partial sample lacks neighbors and cannot
    establish the disposition in the production graph.
    """
    parents, first, decisions, pairs, rendered = {}, {}, {}, {}, {}
    colors = {"GREEN", "YELLOW", "RED"}
    direct_holds = set()
    n = 0

    def root(key):
        while key != parents[key]:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    for row in rows:
        n += 1
        decl, goal, tactic = row.declaration, row.goal, row.tactic
        require(all(isinstance(v, str) and v.strip() for v in (decl, goal, tactic)),
                "incomplete occurrence")
        require(row.uid == literal_id(goal, tactic), "literal identity drift")
        require(row.decision in colors and
                decisions.setdefault(decl, row.decision) == row.decision,
                "inconsistent source decision")
        parents.setdefault(decl, decl)
        parents[root(decl)] = root(first.setdefault(goal, decl))
        pair = (goal, tactic.strip())
        require(rendered.setdefault(pair, row.uid) == row.uid, "render collision")
        pairs.setdefault(row.uid, (pair, decl))
        if row.decision != "GREEN":
            direct_holds.add(row.uid)

    require(n > 0, "empty diagnostic input")
    blocked = {root(d) for d, color in decisions.items() if color != "GREEN"}
    kept = [pair for pair, d in pairs.values() if root(d) not in blocked]
    return dict(occurrences=n, literal=len(pairs), direct_holds=len(direct_holds),
                extra_hold=len(pairs) - len(direct_holds) - len(kept),
                distinct=len(kept), components=len({root(d) for d in parents} - blocked),
                declarations=sum(root(d) not in blocked for d in parents),
                goals=len({g for g, _ in kept}), tactics=len({t for _, t in kept}),
                labels=sum(len(t) + 1 for _, t in kept),
                chars=sum(len(g + t) for g, t in kept),
                utf8=sum(len((g + t).encode()) for g, t in kept),
                truncated=sum(len(g) > 1200 for g, _ in kept))


def audit_reports(reports, implementations):
    """Verify the recorded diagnostic chain against a trusted pinned checkout.

    Supply original bytes keyed by stage (union, surface, parents, source,
    rights, group). Verifies report and code links, not private trace contents.
    """
    stages = {"union", "surface", "parents", "source", "rights", "group"}
    require(reports.keys() == implementations.keys() == stages, "stage inventory")
    data = {k: json.loads(v) for k, v in reports.items()}
    for stage, record in data.items():
        require(record["implementation"] == sha256(implementations[stage]).hexdigest(),
                "implementation drift")
        require(record["uses"] == [] and record["training"] is False
                and record["release"] is False and type(record["grants"]) is int
                and record["grants"] == 0, "unexpected authority")
    for child, parent in (("surface", "union"), ("parents", "union"),
                          ("source", "parents"), ("rights", "source"), ("group", "rights")):
        require(data[child]["parent"] == sha256(reports[parent]).hexdigest(),
                "broken receipt link")
    union, surface, parent = (data[k]["counts"] for k in ("union", "surface", "parents"))
    rights, group = data["rights"], data["group"]
    require(parent == data["source"]["counts"], "parent/source disagreement")
    require(set(data["union"]["excluded_ranges"]) == {"114"}
            and data["union"]["excluded_ranges"]["114"]["scheduled"] == 50
            and union["modules"] == 8693, "coverage changed")
    require(union["matched_steps"] == parent["steps"] == sum(rights["occurrences"].values())
            == sum(parent[k] for k in ("single", "nonfinal", "closing"))
            and union["matched_blocks"] == parent["declarations"]
            == sum(rights["declarations"].values())
            and parent["modules_with_matches"] == sum(rights["files"].values()),
            "source coverage mismatch")
    repeats = union["within_group_repeats"] + union["cross_group_repeats"]
    require(parent["pairs"] == data["union"]["distinct_literal_pairs"]
            == union["matched_steps"] - repeats == surface["literal"]
            == surface["distinct"] == sum(rights["distinct_pairs"].values())
            and surface["strip_repeats"] == 0 and surface["goals"] == parent["goals"],
            "pair accounting mismatch")
    green = rights["distinct_pairs"]["GREEN"]
    require(0 <= group["distinct"] <= green <= parent["pairs"]
            and group["distinct"] + group["extra_hold"] == green
            and 0 <= group["truncated"] <= group["distinct"], "hold accounting mismatch")
    return dict(occurrences=parent["steps"], repeats=repeats,
                direct_holds=parent["pairs"] - green, extra_hold=group["extra_hold"],
                provisional=group["distinct"], over_length=group["truncated"])


@dataclass(frozen=True)
class Step:
    """Observation at one original span, with ordered goal IDs and rendered states."""

    before: tuple
    after: tuple
    pre: str
    post: str


def check_chain(source, queries, observations):
    """Check the recorded-state portion of ChainReplay, before Lean replay.

    Keys are UTF-8 byte intervals. The caller supplies the observations for a
    single source. A successful check explicitly leaves Lean replay pending.
    """
    raw = source.encode("utf-8")
    prior = None
    for expected, span in queries:
        start, stop = span
        require(0 <= start < stop <= len(raw), "invalid byte span")
        raw[start:stop].decode("utf-8")
        hits = observations.get((start, stop), ())
        if len(hits) != 1:
            return "node"
        step = hits[0]
        if not step.before or step.pre != expected:
            return "trace"
        if prior is not None and prior != (step.before, step.pre):
            return "continuation"
        prior = (step.after, step.post)
    if prior is None:
        return "node"
    if prior[0]:
        return "recorded_open"
    return "replay_pending"


def compare_occurrences(reference, migrated):
    """Report aggregate differences for already authenticated sample records.

    The occurrence key is stable across engines. Receipt file hashes may differ,
    so evidence here means the normalized underlying bindings. Preserve both
    originals privately. None for a split means explicitly unassigned.
    """
    fields = {"goal", "tactic", "uid", "declaration", "source", "family",
              "evidence", "outcome", "reasons", "split"}

    def index(rows):
        result = {}
        for row in rows:
            require(row.keys() == fields | {"occurrence"}, "comparison schema")
            key = row["occurrence"]
            require(isinstance(key, str) and key and key not in result, "occurrence key")
            require(all(isinstance(row[k], str) and row[k].strip()
                        for k in ("goal", "tactic", "declaration", "source", "outcome")),
                    "incomplete binding")
            require(row["uid"] == literal_id(row["goal"], row["tactic"]), "pair binding")
            require(isinstance(row["reasons"], list)
                    and all(isinstance(r, str) and r for r in row["reasons"]),
                    "invalid reason list")
            require(isinstance(row["evidence"], dict) and row["evidence"], "missing evidence")
            result[key] = row
        require(result, "empty comparison")
        return result

    left, right = index(reference), index(migrated)
    common = left.keys() & right.keys()
    return dict(missing=len(left.keys() - right.keys()), extra=len(right.keys() - left.keys()),
                changed=sum(left[k] != right[k] for k in common),
                fields={f: sum(left[k][f] != right[k][f] for k in common)
                        for f in sorted(fields)})
