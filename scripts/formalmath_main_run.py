"""Euler main run. Consume checked private evidence and return aggregates only.

The controller authenticates inputs, pins the two executables and enforces
resource, isolation, STOP, screening and admission checks. No signing here.
"""
from math import isfinite
from re import fullmatch

from formalmath_pairaudit import assess
from formalmath_pairtrial import ORDER, require


def compare_main(arms, baseline, *, reference, indexed, expected_result):
    """Compare R, AB, AB, R in actual execution order against pinned evidence.

    Supply the usual pairaudit arms with measured full-path wall and CPU
    seconds (including shared work exactly once per arm). result commits
    to semantic outputs through clean reload, excluding timings and run IDs.
    """
    require(tuple(arms) == ORDER, "expected alternating rounds")
    require(reference != indexed and all(
        isinstance(p, str) and fullmatch("[0-9a-f]{64}", p)
        for p in (reference, indexed, expected_result)), "invalid pins")
    for name, arm in arms.items():
        require(arm["executable"] == (reference if name.startswith("R") else indexed)
                and arm["result"] == expected_result, "executable or result mismatch")
        require(arm["full_path_measured"] is True and arm["controls_passed"] is True,
                "missing measurements or failed controls")
        require(all(type(arm[k]) in (int, float) and isfinite(arm[k]) and arm[k] > 0
                    for k in ("cpu", "wall")), "invalid measurement")
    # Reuse all oracle, input, receipt and no-credit checks. The old local
    # 1.5x statistic is historical and does not decide the main-run choice.
    report = assess(arms, baseline, (0, 0))
    gains = [{k: row[k] for k in ("wall", "cpu")} for row in report["local"]]
    faster = all(arms["AB" + n]["wall"] < arms["R" + n]["wall"] for n in ("1", "2"))
    return dict(rounds=gains, selected=indexed if faster else reference,
                improved_both=faster)


def growth(start, stop, *, opening, live, history, staged, fresh_ready, first_admitted):
    """Measure [start, stop) from immutable identity sets and elapsed seconds.

    history contains every prior admission, including suspended identities.
    staged contains pre-existing pipeline inventory. fresh_ready and
    first_admitted are distinct transitions from new input during this
    interval only, derived from the ledger, never raw event counts.
    For an hourly bin, staged is still the run-start exclusion set. Include
    earlier bins in history. Compute cumulative growth from dispatch again.
    """
    require(type(start) is int and type(stop) is int and stop > start, "invalid interval")
    require(all(isinstance(s, (set, frozenset)) for s in
                (opening, live, history, staged, fresh_ready, first_admitted)),
            "expected identity sets")
    require(opening <= history and not (first_admitted & history),
            "incomplete history or repeated admission")
    excluded = history | staged
    ready = fresh_ready - excluded
    added = live - opening
    new_live = (first_admitted & added) - excluded
    require(added <= first_admitted | excluded, "unaccounted live addition")
    removed = opening - live
    net = len(new_live) - len(removed)
    elapsed = stop - start
    return dict(elapsed=elapsed, live=len(live), live_delta=len(live) - len(opening),
                fresh_admitted=len(new_live), other_additions=len(added - new_live),
                removed=len(removed), net=net, screening_ready=len(ready),
                net_per_hour=net * 3600 / elapsed, ready_per_hour=len(ready) * 3600 / elapsed,
                meets_rate=net * 3600 >= 10000 * elapsed,
                meets_ready_rate=len(ready) * 3600 >= 20000 * elapsed)
