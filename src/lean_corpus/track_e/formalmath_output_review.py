"""Reconcile private output lineage across readers without changing rights.

Callers authenticate the source rows, original ledgers, global family mapping,
export members and current withdrawal status before invoking this check.
"""
from collections import Counter

from .formalmath_admission import check_receipts, digest, pin, require, wire
from .formalmath_goal_projection import project


def output_record(row, decision, pair, evidence, disposition, *, family, epoch):
    """Bind one exported row to its original evidence and held disposition."""
    k = row["pair_id"]
    require(pin(family) and pin(epoch) and epoch == disposition["epoch"], "scope")
    require(digest(wire(row)) == digest(pair) and evidence["pair_id"] == k,
            "export disagreement")
    require(disposition["disposition"] == "held"
            and {"rendered_goal_rights", "dependency_output_scope"} <= set(disposition["reasons"]),
            "missing rights hold")
    require(disposition["goal"] == digest(row["goals"])
            and disposition["source"] == row["source"] and disposition["span"] == row["span"]
            and disposition["family"] == evidence["family"], "disposition drift")
    states = check_receipts(row, decision)
    roles = ("source", "dependencies", "trace", "verification", "formal_surface", "family")
    require(all(states[k] == "passed" for k in roles) and decision["audit"] != "discrepancy",
            "missing local evidence")
    require(len(decision["origins"]) == 1, "origin count")
    original = decision["origins"][0]
    require(original["declaration"] == row["declaration"] and original["file"] == row["source"]
            and original["compatibility"] == "unchanged" and original["patch"] is None
            and original["target_family_match"] == "unresolved"
            and evidence["origins"] == [dict(original, target_family_match="none")]
            and evidence["class"] == decision["class"], "origin drift")
    checks = {name: decision["checks"][name]["evidence"] for name in roles}
    require(("decision" in disposition and "private_dependency" in disposition)
            or "origin" in disposition, "missing prior binding")
    if "origin" in disposition:
        require(disposition["origin"] == digest(evidence["origins"][0]), "origin receipt")
    if "decision" in disposition:
        require(disposition["decision"] == digest(decision), "decision receipt")
    if "private_dependency" in disposition:
        require(disposition["private_dependency"] == checks["dependencies"], "dependency receipt")
    projection = project(row["goals"])
    return dict(source=row["source"], span=row["span"], declaration=row["declaration"],
                family=family, occurrence=original["occurrence"], decision=digest(decision),
                checks=checks, epoch=epoch, disposition=digest(disposition), goal=disposition["goal"],
                context=digest(projection.suffix), tactic=digest(row["tactic"]),
                visible=row["visible_group"], truncated=bool(projection.removed),
                main_lost=bool(projection.lost_goals), release=False)


def review_counts(records, expected, *, guard):
    """Recheck family containment and count review units, with no release credit."""
    guard()
    require(records and records.keys() == expected, "incomplete review")
    owners, occurrences, spans, scopes = {}, set(), set(), set()
    totals = Counter()
    for i, item in enumerate(records.values()):
        if i % 256 == 0:
            guard()
        require(item["release"] is False and pin(item["family"]), "unexpected clearance")
        for name in ("declaration", "goal", "visible", "context"):
            key = (name, item[name])
            require(pin(item[name]) and owners.setdefault(key, item["family"]) == item["family"],
                    "family disagreement")
        span = (item["source"], *item["span"])
        require(pin(item["occurrence"]) and item["occurrence"] not in occurrences
                and span not in spans, "duplicate origin")
        occurrences.add(item["occurrence"])
        spans.add(span)
        scopes.add((item["source"], item["checks"]["dependencies"]))
        totals["truncated"] += item["truncated"]
        totals["main_lost"] += item["main_lost"]
    guard()
    counts = Counter(name for name, _ in owners)
    return dict(held=len(records), cleared=0, source_dependency_groups=len(scopes),
                **counts, **totals)
