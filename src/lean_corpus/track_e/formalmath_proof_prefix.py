"""Attribute the first persistent appearance of a reference in a proof prefix."""


def first_visible(original, replay, *, steps, final_match):
    """Require identical presence at each boundary in both proof constructions.

    A position indicates the first *observed* occurrence. It cannot establish
    that the tactic explicitly invoked a lemma or that a contribution was
    necessary. Incomplete and nonmonotone traces stay unresolved.
    """
    if type(steps) is not int or steps <= 0 or type(final_match) is not bool:
        raise ValueError("invalid evidence")
    for trace in (original, replay):
        if len(trace) != steps + 1 or any(type(v) is not bool for v in trace):
            raise ValueError("incomplete or invalid proof trace")
    if not final_match or list(original) != list(replay) or original[0] or not original[-1]:
        return None
    first = original.index(True)
    if not all(original[first:]):
        return None
    return first
