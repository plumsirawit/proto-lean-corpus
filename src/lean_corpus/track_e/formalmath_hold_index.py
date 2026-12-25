"""Incremental diagnostic only, on a frozen family universe.

An insertion can only add holds. A retraction or a changed identity
requires a new snapshot and rebuild. No admission or split is issued.
"""
from collections import defaultdict
from hashlib import sha256
import json


class HoldIndex:
    def __init__(self, families):
        self.families = frozenset(families)
        if not self.families or not all(type(x) is str and x for x in self.families):
            raise ValueError("family universe")
        self.edges = defaultdict(set)
        self.held = set()
        self.events = set()

    def extend(self, events, *, guard):
        """Apply a complete shard, reporting the newly affected families."""
        guard()
        shard = list(events)
        for kind, left, right in shard:
            if left not in self.families or kind not in ("hold", "edge", "alias"):
                raise ValueError("unknown event")
            if kind == "hold":
                if right is not None:
                    raise ValueError("invalid hold")
            elif right not in self.families or left == right:
                raise ValueError("invalid endpoints")
        pending = []
        for kind, left, right in shard:
            self.events.add((kind, left, right))
            if kind == "hold":
                pending.append(left)
                continue
            self.edges[left].add(right)
            if left in self.held:
                pending.append(right)
            if kind == "alias":
                self.edges[right].add(left)
                if right in self.held:
                    pending.append(left)
        changed = set()
        while pending:
            key = pending.pop()
            if key not in self.held:
                self.held.add(key)
                changed.add(key)
                pending.extend(self.edges[key] - self.held)
        guard()
        return changed

    def commitment(self):
        body = [sorted(self.families), sorted(self.events), sorted(self.held)]
        return sha256(json.dumps(body, separators=(",", ":")).encode()).hexdigest()
