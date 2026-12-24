"""Advance producer status on the same request, preserving withdrawal history."""

from .formalmath_admission import digest, pin, require
from .formalmath_withdrawals import issue


def renew(registry, coverage, ledger, previous, *, registry_pin, status_pin,
          current_policy, reviewed, evidence_pin, now, expires, guard):
    """Reconstruct the pinned predecessor and re-evaluate its complete ancestry.

    Both predecessor pins and current review evidence come from the producer,
    never the custodian. A renewal can add holds but cannot remove them.
    Changes to the population or release of a hold require a new review.
    """
    guard()
    require(pin(evidence_pin) and pin(status_pin) and digest(previous) == status_pin
            and pin(registry_pin) and digest(registry) == registry_pin
            and not registry.get("draft_only") and type(now) is int
            and type(expires) is int and registry["issued"] < now < expires,
            "renewal inputs")
    old = issue(registry, coverage, ledger, registry_pin=registry_pin,
                current_policy=registry["policy"], generation=registry["generation"],
                now=registry["issued"], guard=guard)
    require(old == previous, "predecessor mismatch")
    fields = ("holds", "withdrawn", "objections")
    require(set(reviewed) == set(fields) and all(
        type(reviewed[k]) is list and all(map(pin, reviewed[k]))
        and reviewed[k] == sorted(set(reviewed[k]))
        and set(registry[k]) <= set(reviewed[k]) for k in fields),
        "incomplete or regressing review")
    generation = registry["generation"] + 1
    review = digest(["producer-renewal-v1", evidence_pin, registry_pin, status_pin,
                     reviewed, current_policy, now, expires])
    successor = dict(registry, **reviewed, generation=generation, review=review,
                     previous=old["epoch"], issued=now, expires=expires, policy=current_policy)
    doc = issue(successor, coverage, ledger, registry_pin=digest(successor),
                current_policy=current_policy, generation=generation, now=now, guard=guard)
    require(doc["epoch"] != previous["epoch"] and doc["request"] == previous["request"]
            and doc["staging"] == previous["staging"], "renewal scope")
    guard()
    return successor, doc
