"""Cross-check the alternating trial against a separately sealed production cohort.

Both comparisons are measurements only. No eligibility or deployment decision.
"""

from formalmath_pairtrial import ORDER, compare, require


def align(work, roster, production, digest):
    """roster maps (module, parent) to action IDs, production to outcome tuples."""
    expected, observed, outcomes = set(), set(), []
    for ids in roster.values():
        require(ids and not expected.intersection(ids) and len(ids) == len(set(ids)),
                "duplicate or empty roster row")
        expected.update(ids)
    accepted, counts = 0, {"input_hold": len(work["held"]), "match": 0, "metadata": 0}
    used = set()
    for i, j, binding, frame in work["units"]:
        key = (i, j)
        require(key in roster and key in production and key not in used, "case identity")
        used.add(key)
        ids, outcome = production[key]
        require(ids == roster[key] and outcome[:2] == (binding, frame), "case drift")
        status, strict = outcome[2:4]
        require((status == "match" and type(strict) is bool)
                or (status == "metadata" and strict is None), "unmatched decision")
        counts[status] += len(ids)
        accepted += int(status == "match")
        observed.update(ids)
        outcomes.append(outcome)
    require(used == production.keys() and sorted(expected - observed) == work["held"],
            "production or held coverage")
    return dict(oracle=digest([work, sorted(outcomes)]), plan=digest(work),
                counts=counts, verified=accepted)


def assess(arms, baseline, setup):
    """Compute the common cost beyond setup compatible with each 1.5x test.

    For reference R, indexed I and common C, (R+C)/(I+C) >= 1.5 iff
    C <= 2R - 3I. Negative margins mean even zero extra cost misses.
    """
    require(set(arms) == set(ORDER), "trial coverage")
    ordered = {k: arms[k] for k in ORDER}
    for report in ordered.values():
        require(all(report[k] == baseline[k] for k in ("oracle", "plan", "counts", "verified")),
                "production disagreement")
        require(report["eligible"] == 0 and report["uses"] == [], "unexpected credit")
    wall, cpu = setup
    local = compare(ordered, cpu, wall)
    limits = []
    for n in ("1", "2"):
        ref, alt = ordered["R" + n], ordered["AB" + n]
        limits.append({k: 2 * ref[k] - 3 * alt[k] - charge
                       for k, charge in (("cpu", cpu), ("wall", wall))})
    return dict(local=local, extra_seconds_at_1_5=limits, promote=False)
