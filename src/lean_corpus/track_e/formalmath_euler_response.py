"""Construct exactly one Euler screening manifest from sealed audit evidence.

Only for the restricted signing worker. The caller independently authenticates
the request, current epoch, completed audit directory and trust pin. No key,
raw references, or arbitrary payload signing interface is needed here.
"""
from hashlib import sha256

from .formalmath_admission import digest, frame, pin, require
from .formalmath_audit_draw import _selection
from .formalmath_euler_authority import AUTHORITY, NAMESPACE, policy
from .formalmath_reference_audit import CHANNELS, GROUPS, TYPES
from .formalmath_withdrawals import RANK, epoch


def assemble(plan, frozen, seed, sample, checked, data, *, plan_pin, checked_pin, clock, guard):
    """Reconstruct the exact allowed response, including holds, before signing."""
    guard()
    require(pin(plan_pin) and digest(plan) == plan_pin and pin(checked_pin)
            and digest(checked) == checked_pin and type(data) is bytes, "response pins")
    require(set(plan) == {"authority", "namespace", "binding", "bindings", "status",
                          "policy_inputs", "roster", "trust", "expires"}
            and plan["authority"] == AUTHORITY and plan["namespace"] == NAMESPACE
            and all(pin(plan[k]) for k in ("binding", "roster", "trust")), "response authority")
    status = plan["status"]
    bindings = plan["bindings"]
    base, procedure, reference, comparator = plan["policy_inputs"]
    require(bindings and bindings.keys() == status["statuses"].keys()
            and all(pin(h) and type(pair) is list and len(pair) == 2 and all(map(pin, pair))
                    for h, pair in bindings.items())
            and all(pin(status[k]) for k in ("request", "staging", "registry"))
            and type(status["generation"]) is int and status["generation"] >= 2
            and status["epoch"] == epoch(status)
            and status["policy"] == policy(base, procedure, reference, comparator), "response epoch")
    now = clock()
    require(type(status["issued"]) is type(status["expires"]) is type(plan["expires"])
            is type(now) is int and 0 <= status["issued"] <= now < plan["expires"]
            <= status["expires"], "response lifetime")
    scope = dict(binding=plan["binding"], bindings=digest(bindings), roster=plan["roster"],
                 freeze=digest(frozen))
    require(checked["scope"] == scope and all(frozen["inputs"][k] == status[k]
            for k in ("request", "epoch", "policy"))
            and frozen["inputs"]["reference"] == reference
            and frozen["inputs"]["software"] == procedure
            and frozen["inputs"]["comparator"] == comparator, "response freeze")
    require(seed["freeze"] == scope["freeze"] and pin(seed["seed"])
            and frozen["uniform_limit"] == 300 and frozen["per_bucket"] == 1
            and sample == dict(_selection(frozen, seed["seed"]), seed_pin=digest(seed["seed"])),
            "response draw")
    families = frozen["families"]
    channels = checked["channels"]
    counts = dict(GROUPS, **TYPES, math_surface=94072, math_types=268881)
    require(channels.keys() == CHANNELS.keys() == counts.keys() and all(
        digest(channels[n]) == digest(dict(families=len(families), members=len(bindings),
                                            rows=r, comparisons=r * len(bindings)))
        for n, r in counts.items()), "response population")
    records, accepted, seen, owners = [], [], set(), {}
    held = set()
    for i, (family, item) in enumerate(sorted(families.items())):
        if i % 128 == 0:
            guard()
        handles = item["members"]
        require(handles and handles == sorted(set(handles)) and seen.isdisjoint(handles)
                and family == digest(handles) and set(handles) <= bindings.keys()
                and type(item["passing"]) is bool, "response partition")
        seen.update(handles)
        members = []
        for h in handles:
            value, group = bindings[h]
            require(owners.setdefault(group, family) == family, "split local family")
            members.append(dict(handle=h, binding=value, family=group))
        level = max((status["statuses"][h] for h in handles), key=RANK.__getitem__)
        if item["passing"]:
            require(level == "active", "response hold")
            accepted.extend(handles)
        else:
            held.add(family)
        records.append(frame(dict(family=family, members=members, withdrawal=level,
                                  disposition="continue" if item["passing"] else "pending")))
    proof = checked["containment"]
    require(seen == bindings.keys() and held == set(frozen["suspicious"]) | set(frozen["controls"])
            and held <= sample["members"].keys() and proof["held_families"] == len(held)
            and proof["held_members"] == len(seen) - len(accepted)
            and proof["families"] == len(families) and proof["members"] == len(seen),
            "response containment")
    require(b"".join(records) == data and digest(sorted(accepted)) == checked["subset"],
            "response disposition")
    audit = dict(binding=plan["binding"], decisions=sha256(data).hexdigest(),
                 comparison=digest([scope, channels]), sample=digest(sample),
                 containment=digest([scope, proof]))
    require(audit == checked["audit"], "response audit")
    guard()
    require(now <= clock() < plan["expires"] and digest(plan) == plan_pin
            and digest(checked) == checked_pin, "response drift")
    return frame(dict(schema=NAMESPACE, authority=AUTHORITY, scope="candidate-screening-only",
                      binding=plan["binding"], issued=now, expires=plan["expires"],
                      coverage="complete", audit="complete", audit_pin=digest(audit),
                      bytes=len(data), sha256=audit["decisions"], subset=checked["subset"],
                      **{k: status[k] for k in ("request", "staging", "policy", "generation", "epoch")}))
