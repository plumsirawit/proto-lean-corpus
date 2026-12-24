"""Producer-side loss measurements on validated ordered goals. No split or fit."""

from collections import defaultdict
from dataclasses import dataclass

from .formalmath_reduction import require


@dataclass(frozen=True)
class Projection:
    # None represents one reserved separator. Literal text cannot impersonate it.
    suffix: tuple[str | None, ...]
    removed: int
    lost_goals: int
    partial_goal: bool


def project(goals, limit=1200):
    """Count Unicode scalars and separators, preserving verbatim goal boundaries."""
    require(type(limit) is int and limit > 0, "invalid context limit")
    require(isinstance(goals, (list, tuple)) and goals, "ordered goals required")
    for goal in goals:
        require(isinstance(goal, str) and goal and "\0" not in goal, "invalid goal")
        goal.encode("utf-8")

    # Count forward, then materialize only the visible tail.
    removed = max(0, sum(map(len, goals)) + len(goals) - 1 - limit)
    visible = []
    lost = 0
    partial = False
    pos = 0
    for i, goal in enumerate(goals):
        if i:
            if pos >= removed:
                visible.append(None)
            pos += 1
        end = pos + len(goal)
        if end <= removed:
            lost += 1
        else:
            partial |= pos < removed
            visible.extend(goal[max(0, removed - pos):])
        pos = end
    return Projection(tuple(visible), removed, lost, partial)


def measure(records, limit=1200):
    """Report exact-pair counts separately from collisions between goal arrays.

    Input records are (ordered goals, literal tactic) observations, before any
    vocabulary mapping. Keep all original occurrences for downstream grouping.
    """
    pairs = set()
    arrays = defaultdict(set)
    projected_pairs = set()
    counts = dict(observations=0, truncated=0, main_partial=0, main_lost=0,
                  multi_main_partial=0, whole_goals_lost=0, later_partial=0,
                  separator_first=0)
    for goals, tactic in records:
        require(isinstance(tactic, str) and tactic and "\0" not in tactic, "invalid tactic")
        tactic.encode("utf-8")
        p = project(goals, limit)
        counts["observations"] += 1
        key = (tuple(goals), tactic)
        if key in pairs:
            continue
        pairs.add(key)
        arrays[p.suffix].add(key[0])
        projected_pairs.add((p.suffix, tactic))
        counts["truncated"] += p.removed > 0
        counts["main_partial"] += p.partial_goal and not p.lost_goals
        counts["multi_main_partial"] += len(goals) > 1 and p.partial_goal and not p.lost_goals
        counts["main_lost"] += p.lost_goals > 0
        counts["whole_goals_lost"] += p.lost_goals
        counts["later_partial"] += p.lost_goals > 0 and p.partial_goal
        counts["separator_first"] += p.suffix[0] is None
    counts.update(
        full_arrays=sum(map(len, arrays.values())),
        visible_arrays=len(arrays),
        collision_groups=sum(len(group) > 1 for group in arrays.values()),
        pairs=len(pairs),
        visible_pairs=len(projected_pairs),
    )
    return counts
