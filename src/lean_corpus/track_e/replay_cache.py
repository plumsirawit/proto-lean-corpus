"""Conservative source-local replay identity for an E-Opt retrospective census."""

from ..common import digest
from .e_opt import same_replay


def replay_key(plan, project, row):
    """Bind exact checker, environment and source prefix; selection is incidental."""
    scope_fields = ("batch_frontend", "boundary", "bridge", "driver", "environment", "internal")
    if plan["uses"] != [] or any(field not in plan for field in scope_fields):
        raise ValueError("incomplete replay plan")
    scope = {field: plan[field] for field in scope_fields}
    return digest([scope, project, row])


def stable_pair(record):
    item = record.get("item")
    calls = record.get("calls")
    return bool(
        item and item.get("stable") and item.get("paired") and record.get("uses") == []
        and item.get("uses") == [] and isinstance(calls, list) and len(calls) == 2
        and all(same_replay(call, call) == "match" for call in calls)
    )


def same_stable_pair(a, b):
    """Local evidence only. Reuse still requires an independent owner/type check."""
    return (
        stable_pair(a) and stable_pair(b)
        and a["item"]["normalized"] == b["item"]["normalized"]
        and all(same_replay(x, y) == "match" for x, y in zip(a["calls"], b["calls"], strict=True))
    )
