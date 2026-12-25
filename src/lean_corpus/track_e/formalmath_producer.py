"""Create a pending request inside the restricted producer, before comparison.

The caller reopens the authenticated producer preflight, STOP guards, current
objections, global graph and public-only trust pin. No admission or release.
"""
from . import formalmath_euler_authority as authority
from .formalmath_admission import digest, reconcile, require
from .formalmath_candidate_intake import projection
from .formalmath_families import closure
from .formalmath_screen_request import bind_local
from .formalmath_withdrawals import issue


def bind(payload, stream, trust, *, local_pin, inputs_pin, policy_inputs, trust_pin,
         generation, issued, expires, registry_scope, guard, clock):
    """Turn checked producer evidence into a private ledger and opaque audit input."""
    guard()
    authority._public(trust, trust_pin)
    metadata, graph = payload["inputs"], payload["roster"]
    require(digest(metadata) == inputs_pin and digest(payload) == local_pin
            and metadata["trust"] == trust_pin and type(generation) is int and generation >= 2
            and type(issued) is type(expires) is int and issued <= clock() < expires,
            "producer scope")
    registry, rows = payload["registry"], payload["rows"]
    ledger, units = payload["ledger"], payload["units"]
    require(set(registry_scope) == {"holds", "objections", "withdrawn", "previous", "scope"}
            and all(registry[k] == v for k, v in registry_scope.items())
            and set(registry) == set(registry_scope) | {"actions", "nodes", "schema", "review"}
            and ledger["snapshot"] == metadata["selection"], "producer registry")
    require(not reconcile(rows, ledger, digest(ledger), guard)[2], "already eligible")
    bindings = {h: [u["request"], u["screen_family"]] for h, u in units.items()}
    features = payload["source_features"]
    projected = projection(stream, bindings, raw_pin=metadata["raw"],
                           bindings_pin=metadata["bindings"], environment=metadata["environment"],
                           guard=guard)
    require(features.keys() == projected.keys() and all(
        x["name_hash"] == features[h]["qualified"] and x["structural"] == features[h]["structural"]
        for h, x in projected.items()), "feature binding")
    current = authority.policy(*policy_inputs)
    request = digest([authority.NAMESPACE, local_pin, inputs_pin, digest(graph), trust_pin,
                      current, generation, issued, expires])
    coverage = bind_local(units, metadata["stage"], ledger, manifest_pin=request)
    groups = closure(coverage, features, [], guard)
    members, held = graph["members"], set(graph["held"])
    require(members.keys() == groups.keys() and all(
        member["family"] == groups[h] and member["ready"] is (groups[h] not in held)
        for h, member in members.items()), "producer closure")
    reg = dict(registry, generation=generation, policy=current, issued=issued, expires=expires,
               coverage=digest(coverage), ledger=digest(ledger))
    status = issue(reg, coverage, ledger, registry_pin=digest(reg), current_policy=current,
                   generation=generation, now=clock(), guard=guard)
    require(all(m["status"] == status["statuses"][h] for h, m in members.items()),
            "changed withdrawal state")
    roster = dict(request=request, policy=current, epoch=status["epoch"], members=members)
    # Review defects stop the request. Per-family restrictions stay mandatory
    # in the graph, signed audit and independent split findings.
    review = dict(features=features, coverage=digest(coverage), ledger=digest(ledger),
                  evidence=digest([local_pin, inputs_pin, digest(graph)]), provenance=[],
                  holds=[], restricted=graph["held"])
    binding = authority.freeze(coverage, ledger, review, status, trust_pin)
    plan = dict(authority=authority.AUTHORITY, namespace=authority.NAMESPACE, binding=binding,
                bindings=bindings, status=status, policy_inputs=policy_inputs, roster=digest(roster),
                trust=trust_pin, expires=expires)
    envelope = dict(request=request, policy=current, epoch=status["epoch"], generation=generation,
                    staging=metadata["stage"], **{k: metadata[k] for k in
                                                 ("selection", "environment", "raw", "bindings")})
    guard()
    require(issued <= clock() < expires and digest(payload) == local_pin, "producer drift")
    return (dict(plan=plan, plan_pin=digest(plan), envelope=envelope, roster=roster,
                 graph=graph, graph_pin=digest(graph)),
            dict(rows=rows, ledger=ledger, coverage=coverage, registry=reg, review=review))
