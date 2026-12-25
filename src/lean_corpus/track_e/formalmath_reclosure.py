"""Conservative reclosure on an expanded graph rebuilt from original evidence."""

from .formalmath_hold_origins import witnesses
from .formalmath_partitions import independent_members


def reclose(original, expanded, members, held, *, guard):
    """Return additional family holds and their ancestry for one signed cohort.

    Require stable existing family identities and a monotone graph extension.
    All external members remain unavailable. The caller authenticates inputs
    and verifies the resulting whole-family loss against the stop record.
    """
    guard()
    old, groups = original["groups"], expanded["groups"]
    links = expanded["links"]
    if not members or not members.items() <= old.items() or not old.items() <= groups.items():
        raise ValueError("inconsistent family identity")
    if not set(map(tuple, original["links"])) <= set(map(tuple, links)):
        raise ValueError("missing dependency")
    families = set(members.values())
    if not held <= families:
        raise ValueError("hold outside cohort")
    eligible = {h for h, family in members.items() if family not in held}
    blocked = {groups[h] for h in groups.keys() - eligible}
    paths = witnesses(set(groups.values()), links, blocked, guard=guard)
    survivors = independent_members(groups, links, {"only": eligible}, guard=guard)["only"]
    if survivors != {h for h, family in groups.items() if family not in paths}:
        raise ValueError("inconsistent closure")
    guard()
    return families.intersection(paths) - held, paths
