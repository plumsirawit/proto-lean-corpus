"""Fail-closed local dependencies from explicit kernel acceptance receipts.

This is an offline, synthetic-fixture adapter. It does not call Lean, infer
acceptance order from a final environment, or grant any admission. The driver
must authenticate every receipt and bind it to the exact source, toolchain,
pre-command environment, declaration identity, and role evidence.

A receipt has ``name``, ``command``, ``unit``, ``order``, ``before``,
``identity``, ``evidence``, ``kernel_checked`` and ``roles`` fields. ``order``
is the ordinal of the kernel-checked ``unit``, not source position. ``roles``
maps each reference role to its own ``identity`` and ``evidence`` pins.
Optional ``module``, ``kind``, ``block`` and ``projection`` fields describe
imported ownership, declaration kind, a mutual/inductive kernel block, and
projection structure respectively. See ``environment`` and the synthetic
 tests for the JSON-compatible representation.
"""

from .formalmath_admission import digest, pin
from .formalmath_premise_audit import _name, direct_support
from .formalmath_reduction import require

_REQUIRED = frozenset({
    "name", "command", "unit", "order", "before", "identity", "evidence",
    "kernel_checked", "roles",
})
_OPTIONAL = frozenset({"module", "kind", "block", "projection"})
_BLOCK_KINDS = frozenset({"inductive", "mutual"})
_EXPECTATION_KEYS = frozenset({
    "identity", "evidence", "declaration", "declaration_evidence",
})


def environment(rows):
    """Commit to the complete ordered receipts in a pre-command environment."""
    require(type(rows) is list, "environment rows")
    return {"digest": digest(rows), "declarations": rows}


def _text(value, reason):
    require(isinstance(value, str) and value and "\0" not in value, reason)
    return value


def _role_evidence(value, reason="role evidence"):
    require(type(value) is dict and set(value) == {"identity", "evidence"}
            and pin(value["identity"]) and pin(value["evidence"]), reason)
    return value["identity"], value["evidence"]


def _receipt(row):
    require(type(row) is dict and _REQUIRED <= set(row) <= _REQUIRED | _OPTIONAL,
            "declaration receipt schema")
    name = _name(row["name"])
    command = _text(row["command"], "receipt command")
    unit = _text(row["unit"], "receipt unit")
    require(type(row["order"]) is int and row["order"] >= 0, "acceptance order")
    require(all(pin(row[key]) for key in ("before", "identity", "evidence"))
            and row["kernel_checked"] is True, "kernel acceptance evidence")
    require(type(row["roles"]) is dict and row["roles"], "role inventory")
    roles = {}
    for role, evidence in row["roles"].items():
        _text(role, "role name")
        require(role not in roles, "repeated role")
        roles[role] = _role_evidence(evidence)
    module = row.get("module")
    require(module is None or isinstance(module, str), "receipt module")
    if module is not None:
        _text(module, "receipt module")
    kind = row.get("kind")
    if kind is not None:
        _text(kind, "receipt kind")

    block = row.get("block")
    if block is not None:
        require(type(block) is dict
                and set(block) == {"kind", "identity", "evidence", "members"}
                and block["kind"] in _BLOCK_KINDS
                and pin(block["identity"]) and pin(block["evidence"])
                and type(block["members"]) is list and block["members"],
                "kernel block evidence")
        members = tuple(_name(member) for member in block["members"])
        require(len(set(members)) == len(members) and name in members,
                "kernel block membership")
        block = {"kind": block["kind"], "identity": block["identity"],
                 "evidence": block["evidence"], "members": members}

    projection = row.get("projection")
    if projection is not None:
        require(type(projection) is dict
                and {"structure", "fields"} <= set(projection)
                <= {"structure", "fields", "index"}, "projection receipt")
        structure = _name(projection["structure"])
        require(type(projection["fields"]) is int and projection["fields"] > 0,
                "projection field count")
        if "index" in projection:
            require(type(projection["index"]) is int
                    and 0 <= projection["index"] < projection["fields"],
                    "projection receipt index")
        projection = {"structure": structure, "fields": projection["fields"]}
        if "index" in row["projection"]:
            projection["index"] = row["projection"]["index"]

    return {"name": name, "command": command, "unit": unit,
            "order": row["order"], "before": row["before"],
            "identity": row["identity"], "evidence": row["evidence"],
            "kernel_checked": True, "roles": roles, "module": module,
            "kind": kind, "block": block, "projection": projection}


def _prepare(current, declarations, before, guard):
    require(type(declarations) is list and declarations, "declaration coverage")
    current = _receipt(current)
    rows = []
    for row in declarations:
        guard()
        rows.append(_receipt(row))
    require(rows.count(current) == 1, "current acceptance evidence")
    require(all(row["command"] == current["command"]
                and row["before"] == current["before"] and row["module"] is None
                for row in rows), "command pre-command environment")

    require(type(before) is dict and set(before) == {"digest", "declarations"}
            and type(before["declarations"]) is list
            and pin(before["digest"]), "pre-command environment")
    raw_before = before["declarations"]
    require(digest(raw_before) == before["digest"] == current["before"],
            "pre-command digest")
    prior = []
    for row in raw_before:
        guard()
        prior.append(_receipt(row))
    require(all(row["command"] != current["command"] for row in prior),
            "pre-command command boundary")
    require(len({row["name"] for row in prior}) == len(prior),
            "ambiguous pre-command environment")

    units, orders = {}, {}
    for row in rows:
        unit_key = row["command"], row["unit"]
        order_key = row["command"], row["order"]
        if unit_key in units:
            require(units[unit_key]["order"] == row["order"]
                    and units[unit_key]["block"] == row["block"],
                    "kernel unit receipt drift")
        else:
            units[unit_key] = row
        if order_key in orders:
            require(orders[order_key] == row["unit"], "acceptance order collision")
        else:
            orders[order_key] = row["unit"]

    blocks = {}
    for row in rows:
        if row["block"] is not None:
            key = row["unit"], row["block"]["identity"], row["block"]["evidence"]
            blocks.setdefault(key, []).append(row)
    for group in blocks.values():
        first = group[0]
        require(all(row["block"] == first["block"]
                    and row["order"] == first["order"]
                    and row["command"] == first["command"]
                    and row["before"] == first["before"] for row in group),
                "kernel block receipt drift")
        require({row["name"] for row in group} == set(first["block"]["members"]),
                "incomplete kernel block")
    return current, rows, prior


def _expectation(value, *, local):
    if value is None:
        return None
    require(type(value) is dict and {"identity", "evidence"} <= set(value)
            <= _EXPECTATION_KEYS, "reference evidence")
    identity, evidence = _role_evidence(
        {"identity": value["identity"], "evidence": value["evidence"]},
        "reference evidence")
    declaration = value.get("declaration")
    declaration_evidence = value.get("declaration_evidence")
    require((declaration is None) == (declaration_evidence is None)
            and (declaration is None or (pin(declaration) and pin(declaration_evidence))),
            "declaration evidence pair")
    require(local or declaration is None, "imported declaration evidence")
    return {"identity": identity, "evidence": evidence,
            "declaration": declaration, "declaration_evidence": declaration_evidence}


def _match(row, role, expectation):
    if role not in row["roles"]:
        return "missing_role_evidence"
    if row["roles"][role] != (expectation["identity"], expectation["evidence"]):
        return "identity_or_evidence_mismatch"
    if (expectation["declaration"] is not None
            and (row["identity"] != expectation["declaration"]
                 or row["evidence"] != expectation["declaration_evidence"])):
        return "declaration_identity_mismatch"
    return None


def _same_block(left, right):
    return (left["block"] is not None and left["block"] == right["block"]
            and left["block"]["kind"] in _BLOCK_KINDS
            and left["unit"] == right["unit"])


def _resolve_local(key, expectation, role, current, rows, prior, guard):
    if expectation is None:
        return None, "missing_evidence"
    guard()
    earlier = [row for row in prior if row["name"] == key and row["module"] is None]
    generated = [row for row in rows if row["name"] == key]
    blocked = None
    for row in generated:
        if row["unit"] == current["unit"]:
            if _same_block(row, current):
                earlier.append(row)
            else:
                blocked = ("self_reference" if row["name"] == current["name"]
                           else "same_unit_reference")
        elif row["order"] < current["order"]:
            earlier.append(row)
        elif row["order"] == current["order"]:
            blocked = "ambiguous_acceptance_order"
        else:
            blocked = "forward_reference"
    # A later or same-name generated receipt must not be hidden by an older
    # binding or by inspecting only the final environment.
    if blocked is not None:
        return None, blocked
    candidates = earlier
    if not candidates:
        return None, "unknown_local"
    if len(candidates) != 1:
        return None, "ambiguous_local_name"
    row = candidates[0]
    reason = _match(row, role, expectation)
    return (None, reason) if reason else (row, None)


def _resolve_imported_projection(key, module, expectation, role, prior, guard):
    if expectation is None:
        return None, "missing_evidence"
    guard()
    candidates = [row for row in prior if row["name"] == key and row["module"] == module]
    if not candidates:
        return None, "missing_projection_evidence"
    if len(candidates) != 1:
        return None, "ambiguous_projection"
    row = candidates[0]
    reason = _match(row, role, expectation)
    return (None, reason) if reason else (row, None)


def _projection_reason(row, key, index):
    projection = row["projection"]
    if projection is None or projection["structure"] != key:
        return "invalid_projection_structure"
    if (not 0 <= index < projection["fields"]
            or ("index" in projection and projection["index"] != index)):
        return "invalid_projection_index"
    return None


def _empty_result(roles):
    return {"imported": {role: {} for role in roles},
            "local": {role: {} for role in roles},
            "projections": {role: set() for role in roles},
            "holds": {role: {} for role in roles},
            "projection_holds": {role: {} for role in roles}}


def resolve_support(parts, current, declarations, before, *,
                    expected_roles=("type", "proof"), guard=lambda: None):
    """Resolve each role independently and return all unresolved holds.

    ``parts`` contains ``{role, graph, bindings}`` records. Bindings retain
    the existing ``[name, module, known]`` shape; a local (``module is None``)
    binding needs a fourth ``{identity, evidence}`` expectation, optionally
    with ``declaration`` and ``declaration_evidence`` pins. Imported bindings
    keep their authenticated module string. Every hold blocks credit for the
    affected role; no result is merged across roles to clear another hold.
    """
    guard()
    require(type(parts) is list and type(expected_roles) is tuple
            and all(isinstance(role, str) and role for role in expected_roles)
            and len(set(expected_roles)) == len(expected_roles), "expected roles")
    parsed, roles = [], []
    for part in parts:
        guard()
        require(type(part) is dict and set(part) == {"role", "graph", "bindings"}
                and type(part["bindings"]) is list, "support part")
        role = _text(part["role"], "support role")
        roles.append(role)
        plain, by_name = [], {}
        for entry in part["bindings"]:
            require(type(entry) in (list, tuple) and len(entry) in (3, 4), "binding")
            key = _name(entry[0])
            require(key not in by_name, "ambiguous or unknown constant")
            expectation = _expectation(entry[3], local=entry[1] is None) if len(entry) == 4 else None
            by_name[key] = entry, expectation
            plain.append(list(entry[:3]))
        parsed.append((role, part["graph"], plain, by_name))
    require(len(roles) == len(set(roles)), "repeated role")
    require(len(roles) == len(expected_roles) and set(roles) == set(expected_roles),
            "role coverage")
    if not roles:
        return _empty_result(())
    current, rows, prior = _prepare(current, declarations, before, guard)
    result = _empty_result(expected_roles)

    for role, graph, plain, by_name in parsed:
        guard()
        refs, _ = direct_support(graph, plain)
        for key, module in refs.items():
            entry, expectation = by_name[key]
            if module is not None:
                result["imported"][role][key] = module
                continue
            row, reason = _resolve_local(key, expectation, role, current, rows, prior, guard)
            if reason:
                result["holds"][role][key] = reason
            else:
                result["local"][role][key] = row["unit"]

        # Validate projections in this role even when another role has a
        # constant with the same name. direct_support has already checked the
        # graph and the projection row shape.
        for node in graph[1]:
            if node[0] != "proj":
                continue
            key, index = _name(node[1]), node[2]
            if key not in by_name:
                result["projection_holds"][role][key, index] = "missing_projection_evidence"
                continue
            entry, expectation = by_name[key]
            if entry[1] is None:
                row, reason = _resolve_local(key, expectation, role, current, rows, prior, guard)
            else:
                row, reason = _resolve_imported_projection(
                    key, entry[1], expectation, role, prior, guard)
            if reason is None:
                reason = _projection_reason(row, key, index)
            if reason:
                result["projection_holds"][role][key, index] = reason
            else:
                result["projections"][role].add((key, index))
    guard()
    return result
