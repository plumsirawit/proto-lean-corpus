"""Offline Programme A chronology controls. No corpus reader or admission grant."""

from .formalmath_reduction import require


def family_disposition(origins):
    """Review all origins of one closed family using blind categories only.

    A known benchmark match dominates a pending decision. The caller must
    establish complete family membership and independent exclusion coverage.
    'continue' means proceed to the other checks, never training approval.
    """
    require(type(origins) in (list, tuple) and origins, "missing origins")
    matches = set()
    pending = False
    for origin in origins:
        require(type(origin) is dict and
                set(origin) == {"source_date_status", "target_family_match"},
                "chronology fields")
        date = origin["source_date_status"]
        match = origin["target_family_match"]
        require(date in ("at-or-before-pin", "after-pin", "unresolved"), "source date")
        require(match in ("none", "dev", "chrono", "benchmark", "unresolved"), "family match")
        matches.add(match)
        pending |= date == "unresolved"
    if "benchmark" in matches:
        return "exclude"
    if pending or matches & {"chrono", "unresolved"} or len(matches) != 1:
        return "pending"
    return "label-dev" if "dev" in matches else "continue"
