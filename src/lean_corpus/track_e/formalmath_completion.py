"""Account for producer holds without inventing downstream proof receipts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Inventory:
    expected: frozenset
    held_families: frozenset
    held_actions: frozenset
    actions: frozenset

    def complete(self, observed, pending, released):
        """Caller authenticates the held records, worker manifests and queue."""
        if released & self.held_families:
            raise ValueError("held family released")
        if observed - self.expected:
            raise ValueError("unexpected proof")
        if pending < len(self.held_families):
            raise ValueError("lost hold")
        return observed == self.expected and pending == len(self.held_families)


def inventory(units, graph_holds):
    """Input maps proof keys to pairs of (closed family, action identifiers).

    A hold blocks the entire family. Other proofs in the family must still
    have receipts. Only an explicit producer graph hold skips a receipt.
    """
    if not units or not graph_holds <= units.keys():
        raise ValueError("invalid graph holds")
    families = frozenset(units[k][0] for k in graph_holds)
    actions, blocked = set(), set()
    for family, ids in units.values():
        if not family or not ids or len(set(ids)) != len(ids) or actions.intersection(ids):
            raise ValueError("missing family or inconsistent action coverage")
        actions.update(ids)
        if family in families:
            blocked.update(ids)
    return Inventory(frozenset(units.keys() - graph_holds), families,
                     frozenset(blocked), frozenset(actions))
