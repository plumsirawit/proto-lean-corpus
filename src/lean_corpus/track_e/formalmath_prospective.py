"""Prospective Euler audit inside custody, with no access to signing material.

The caller authenticates the frozen scope, trusted roster, current epoch,
binding, reference and guard before opening this one private draw directory.
Nothing in this module signs or grants access. Retain all files in custody.
"""
from hashlib import sha256
from pathlib import Path

from .formalmath_admission import frame, pin, require
from .formalmath_audit_bits import check_channel
from .formalmath_audit_draw import draw
from .formalmath_audit_holds import verify
from .formalmath_hold_proposal import prepare
from .formalmath_queue import digest, seal
from .formalmath_reference_audit import CHANNELS, GROUPS, TYPES
from .formalmath_withdrawals import RANK


def review(directory, inputs, graph, roster, bindings, candidates, outcomes, reference,
           *, binding, roster_pin, bindings_pin, freeze_pin, key, open_stream, guard):
    """Verify containment before drawing, then check every member including controls."""
    root = Path(directory)
    counts = dict(GROUPS, **TYPES, math_surface=94072, math_types=268881)

    def current():
        guard()
        require(pin(binding) and bindings.keys() == candidates.keys()
                and digest(bindings) == bindings_pin and all(
                    type(pair) is list and len(pair) == 2 and all(map(pin, pair))
                    for pair in bindings.values()), "audit crosswalk")
        require(reference.keys() == counts.keys() and all(
            reference[n]["rows"] == count for n, count in counts.items()), "reference population")
        frozen = prepare(inputs, graph, candidates, outcomes, reference, guard=guard)
        proof = verify(frozen, graph, roster, candidates, outcomes, reference,
                       roster_pin=roster_pin, freeze_pin=freeze_pin, guard=guard)
        return frozen, proof

    frozen, containment = current()
    scope = dict(binding=binding, roster=roster_pin, bindings=bindings_pin, freeze=freeze_pin)
    require(root.is_dir() and not root.is_symlink() and root.stat().st_mode & 0o077 == 0,
            "private audit root")
    seal(root / "scope.json", scope)
    selection = draw(root, frozen, expected=freeze_pin, guard=guard)
    families = frozen["families"]
    members = {k: v["members"] for k, v in families.items()}
    passing = {k for k, v in families.items() if v["passing"]}
    uniform = set(selection["uniform"])
    require(uniform <= passing and len(uniform) == len(selection["uniform"])
            == min(len(passing), 300) and families.keys() - passing <= selection["members"].keys()
            and all(members[k] == v for k, v in selection["members"].items()), "audit selection")
    results = {}
    for name, kind in CHANNELS.items():
        guard()
        with open_stream(name) as stream:
            results[name] = check_channel(dict(members=members), candidates, outcomes[name],
                                          stream, key=key, channel=kind, count=counts[name],
                                          file_pin=reference[name]["sha256"], guard=guard)
    require(current() == (frozen, containment), "audit inputs changed")
    records, accepted = [], []
    for i, (family, handles) in enumerate(sorted(members.items())):
        if i % 128 == 0:
            guard()
        level = max((graph["statuses"][h] for h in handles), key=RANK.get)
        if family in passing:
            require(level == "active", "nonactive proposal")
            accepted.extend(handles)
        records.append(frame(dict(
            family=family, withdrawal=level, disposition="continue" if family in passing else "pending",
            members=[dict(handle=h, binding=bindings[h][0], family=bindings[h][1]) for h in handles])))
    data = b"".join(records)
    audit = dict(binding=binding, decisions=sha256(data).hexdigest(),
                 comparison=digest([scope, results]), sample=digest(selection),
                 containment=digest([scope, containment]))
    guard()
    seal(root / "checked.json", dict(scope=scope, audit=audit, channels=results,
                                    containment=containment, subset=digest(sorted(accepted))))
    guard()
    return data, audit, digest(sorted(accepted))
