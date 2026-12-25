"""Read-only audit of an unchanged-scope renewal. No authority is extended.

The caller authenticates the exact screening manifest and independently
pins the predecessor registry, current review, policy and time limits.
"""

from .formalmath_admission import digest, pin, require
from .formalmath_audit_lineage import ancestry
from .formalmath_withdrawals import RANK, epoch, issue


def check_source(registry, coverage, ledger, status, signed, *, registry_pin,
                 authority, policy, review, now, guard):
    """Reproduce the live source and compare two independent ancestry walks."""
    guard()
    require(not registry.get("draft_only") and authority in {"zahedi", "euler-formalmath"}
            and signed["authority"] == authority and signed["scope"] == "candidate-screening-only"
            and signed["audit"] == signed["coverage"] == "complete", "screening scope")
    require(set(review) == {"withdrawn", "objections", "holds"}
            and all(registry[k] == values for k, values in review.items()), "changed review")
    generation = registry["generation"]
    old = issue(registry, coverage, ledger, registry_pin=registry_pin, current_policy=policy,
                generation=generation, now=now, guard=guard)
    require(digest(old) == digest(status) and old["epoch"] == epoch(status)
            and all(signed[k] == old[k] for k in ("policy", "epoch", "request", "staging")),
            "predecessor binding")
    if authority == "euler-formalmath":
        require(type(signed["generation"]) is int and signed["generation"] == generation,
                "signed generation")
    require(type(signed["issued"]) is type(signed["expires"]) is int
            and old["issued"] <= signed["issued"] <= now < signed["expires"] <= old["expires"],
            "screening expiry")
    states = ancestry(registry, withdrawn=review["withdrawn"], held=review["holds"], guard=guard)
    require(states.keys() == ledger["decisions"].keys(), "ancestry coverage")
    levels = {h: max((states[k] for k in unit["ids"]), key=RANK.get)
              for h, unit in coverage["units"].items()}
    require(levels == old["statuses"], "ancestry mismatch")
    guard()
    return states


def check_draft(registry, status, candidate, proposal, *, review_pin, deadline, now, guard):
    """Recompute the exact expected successor from a checked source and review."""
    guard()
    require(pin(review_pin) and digest(registry) == status["registry"]
            and epoch(status) == status["epoch"] and not registry.get("draft_only"),
            "unchecked predecessor")
    issued = candidate["issued"]
    require(type(issued) is type(now) is type(deadline) is int
            and registry["issued"] < issued <= now < status["expires"] < deadline,
            "renewal window")
    reviewed = {k: registry[k] for k in ("withdrawn", "objections", "holds")}
    decision = digest(["producer-renewal-v1", review_pin, digest(registry), digest(status),
                       reviewed, status["policy"], issued, deadline])
    generation = status["generation"] + 1
    expected = dict(registry, issued=issued, expires=deadline, generation=generation,
                    previous=status["epoch"], review=decision)
    require(digest(candidate) == digest(expected), "draft registry drift")
    doc = dict(status, registry=digest(expected), issued=issued, expires=deadline,
               generation=generation)
    doc["epoch"] = epoch(doc)
    require(doc["epoch"] != status["epoch"] and digest(doc) == digest(proposal),
            "draft status drift")
    guard()
    return dict(previous=status["epoch"], draft=doc["epoch"], generation=generation,
                requires_current_screening=True, activated=False, uses=[])
