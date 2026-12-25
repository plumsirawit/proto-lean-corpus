"""Synthetic, fail-closed tactic-contribution controls.

This is an interface prototype for the public E-Fast II fixtures, not a Lean
adapter and not an admission decision. Terms are JSON-compatible closed proof
terms in the small schema documented by ``_shape``. The caller must authenticate
real Lean terms, source bytes, kernel replay and all inherited holds.

``compare_closed`` always tries exact equality first. ``alpha_verified`` is
available only when the sole differences are binder-name fields of lambda,
forall and let nodes; bound indices, scope, annotations, domains, values,
constants, metadata, projections and every other field remain identical.

``marked_use`` models the corrected delayed-assignment reader. A synthetic
``mark`` wrapper tags an assignment copy. Removing every marker must recover the
original root exactly. Proof-role traversal follows a let value only when its
bound variable is consumed in the retained body, including nested binders and
shadowing; unused values and type-only positions do not establish proof use.
Type evidence is deliberately not inferred by this proof-only interface.

``assess_contribution`` binds positive use evidence and a no-op receipt to the
same source span, prefix, subset and ordered goals. A failed continuation alone
never earns credit. The only synthetic candidate returned here combines positive
assignment use with a failed no-op continuation and no holds; all other cases
remain held for independent validation. No result grants eligibility.
"""

from copy import deepcopy

from .formalmath_admission import canon, digest, pin, require

_BINDERS = frozenset({"lam", "forall", "let"})
_SUBSETS = frozenset({"exact", "alpha_verified"})
_CONTINUATIONS = frozenset({"complete", "failed", "incomplete"})
_RECEIPT_KEYS = frozenset({
    "source", "span", "tactic", "prefix", "goals", "term", "reference",
    "subset", "continuation", "holds",
})


def _text(value, reason, *, empty=False):
    require(isinstance(value, str) and (empty or bool(value)) and "\0" not in value,
            reason)
    return value


def _nat(value, reason):
    require(type(value) is int and value >= 0, reason)
    return value


def _level(value):
    if value == "zero":
        return
    require(type(value) is list and value, "universe level")
    tag = value[0]
    if tag == "p":
        require(len(value) == 2, "universe parameter")
        _nat(value[1], "universe parameter")
    elif tag == "succ":
        require(len(value) == 2, "universe successor")
        _level(value[1])
    elif tag in ("max", "imax"):
        require(len(value) == 3, "universe maximum")
        _level(value[1])
        _level(value[2])
    else:
        raise ValueError("unresolved universe level")


def _shape(node, depth, *, marked=False):
    """Validate one node and return its tag; children are checked recursively."""
    require(type(node) is list and node and isinstance(node[0], str), "expression")
    tag = node[0]
    if tag == "const":
        require(len(node) == 2, "constant shape")
        _text(node[1], "constant name")
    elif tag == "bvar":
        require(len(node) == 2, "bound variable shape")
        _nat(node[1], "bound variable index")
        require(node[1] < depth, "open bound variable")
    elif tag == "fvar":
        raise ValueError("open free variable")
    elif tag == "mvar":
        raise ValueError("unresolved metavariable")
    elif tag == "app":
        require(len(node) == 3, "application shape")
    elif tag in ("lam", "forall"):
        require(len(node) == 5, "binder shape")
        _text(node[1], "binder name", empty=True)
        _text(node[2], "binder annotation")
    elif tag == "let":
        require(len(node) == 6, "let shape")
        _text(node[1], "let binder name", empty=True)
        _text(node[2], "let binder annotation")
    elif tag == "proj":
        require(len(node) == 4, "projection shape")
        _text(node[1], "projection name")
        _nat(node[2], "projection index")
    elif tag == "mdata":
        require(len(node) == 3 and type(node[1]) is dict, "metadata shape")
        canon(node[1])
    elif tag == "sort":
        require(len(node) == 2, "sort shape")
        _level(node[1])
    elif tag == "nat":
        require(len(node) == 2, "natural literal shape")
        _nat(node[1], "natural literal")
    elif tag == "str":
        require(len(node) == 2, "string literal shape")
        _text(node[1], "string literal", empty=True)
    elif tag == "mark":
        require(marked and len(node) == 3, "marker shape")
        _text(node[1], "marker identity")
    else:
        raise ValueError("unsupported expression")
    return tag


def _children(node, depth):
    tag = node[0]
    if tag == "app":
        return ((1, depth, "function"), (2, depth, "argument"))
    if tag in ("lam", "forall"):
        return ((3, depth, "domain"), (4, depth + 1, "body"))
    if tag == "let":
        return ((3, depth, "domain"), (4, depth, "value"), (5, depth + 1, "body"))
    if tag == "proj":
        return ((3, depth, "structure"),)
    if tag in ("mdata", "mark"):
        return ((2, depth, "body"),)
    return ()


def _compare(left, right, depth, *, allow_renames, path, renames):
    ltag = _shape(left, depth)
    rtag = _shape(right, depth)
    if ltag != rtag:
        return False, path + "/tag"
    if ltag in _BINDERS:
        if left[1] != right[1]:
            if not allow_renames:
                return False, path + "/binder_name"
            renames.append(path + "/binder_name")
        if left[2] != right[2]:
            return False, path + "/annotation"
    elif ltag in ("const", "bvar", "nat", "str", "sort"):
        if canon(left[1:]) != canon(right[1:]):
            return False, path + "/value"
    elif ltag == "proj":
        if canon(left[1:3]) != canon(right[1:3]):
            return False, path + "/projection"
    elif ltag == "mdata":
        if canon(left[1]) != canon(right[1]):
            return False, path + "/metadata"
    lchildren = _children(left, depth)
    rchildren = _children(right, depth)
    require(len(lchildren) == len(rchildren), "child inventory")
    for (li, ld, label), (ri, rd, other) in zip(lchildren, rchildren):
        require(label == other and ld == rd, "child role")
        equal, reason = _compare(left[li], right[ri], ld,
                                 allow_renames=allow_renames,
                                 path=path + "/" + label, renames=renames)
        if not equal:
            return False, reason
    return True, None


def _comparison(left, right, classification, *, renames=(), reason=None, path=None):
    require(type(left) is list and type(right) is list, "comparison input")
    lhash, rhash = digest(left), digest(right)
    record = {"classification": classification, "left_sha256": lhash,
              "right_sha256": rhash, "renamings": list(renames)}
    if reason is not None:
        record["reason"] = reason
    if path is not None:
        record["path"] = path
    record["difference_sha256"] = digest([lhash, rhash, classification,
                                           list(renames), reason, path])
    return record


def compare_closed(left, right):
    """Return exact, alpha_verified or hold without rewriting either term."""
    require(type(left) is list and type(right) is list, "comparison input")
    try:
        exact, exact_path = _compare(left, right, 0, allow_renames=False,
                                     path="", renames=[])
    except (TypeError, ValueError) as error:
        return _comparison(left, right, "hold", reason=str(error))
    if exact:
        return _comparison(left, right, "exact")
    renames = []
    try:
        alpha, alpha_path = _compare(left, right, 0, allow_renames=True,
                                     path="", renames=renames)
    except (TypeError, ValueError) as error:
        return _comparison(left, right, "hold", reason=str(error))
    if alpha and renames:
        return _comparison(left, right, "alpha_verified", renames=renames)
    return _comparison(left, right, "hold", reason="non_binder_difference",
                       path=alpha_path or exact_path)


def _strip(node, depth, markers):
    tag = _shape(node, depth, marked=True)
    if tag == "mark":
        marker = node[1]
        require(marker not in markers, "repeated marker")
        markers.append(marker)
        return _strip(node[2], depth, markers)
    if tag == "app":
        return [tag, _strip(node[1], depth, markers), _strip(node[2], depth, markers)]
    if tag in ("lam", "forall"):
        return [tag, node[1], node[2], _strip(node[3], depth, markers),
                _strip(node[4], depth + 1, markers)]
    if tag == "let":
        return [tag, node[1], node[2], _strip(node[3], depth, markers),
                _strip(node[4], depth, markers), _strip(node[5], depth + 1, markers)]
    if tag == "proj":
        return [tag, node[1], node[2], _strip(node[3], depth, markers)]
    if tag == "mdata":
        return [tag, deepcopy(node[1]), _strip(node[2], depth, markers)]
    return deepcopy(node)


def _uses_bvar(node, depth, memo):
    """Whether the binder at relative ``depth`` occurs in a proof position."""
    key = id(node), depth
    if key in memo:
        return memo[key]
    # _strip has already validated the complete marked term. Here depth is a
    # relative binder index, not an absolute validation depth.
    tag = node[0]
    if tag == "bvar":
        result = node[1] == depth
    elif tag == "app":
        result = (_uses_bvar(node[1], depth, memo)
                  or _uses_bvar(node[2], depth, memo))
    elif tag in ("lam", "forall"):
        result = _uses_bvar(node[4], depth + 1, memo)
    elif tag == "let":
        body = node[5]
        body_use = _uses_bvar(body, depth + 1, memo)
        # An unused nested let value is not a consumed path to an outer binder.
        nested_use = _uses_bvar(body, 0, memo)
        value_use = nested_use and _uses_bvar(node[4], depth, memo)
        result = body_use or value_use
    elif tag in ("mdata", "mark"):
        result = _uses_bvar(node[2], depth, memo)
    elif tag == "proj":
        result = _uses_bvar(node[3], depth, memo)
    else:
        result = False
    memo[key] = result
    return result


def _visible_markers(node, depth, visible_memo, use_memo):
    key = id(node), depth
    if key in visible_memo:
        return visible_memo[key]
    tag = _shape(node, depth, marked=True)
    if tag == "mark":
        result = {node[1]} | _visible_markers(node[2], depth, visible_memo, use_memo)
    elif tag == "app":
        result = (_visible_markers(node[1], depth, visible_memo, use_memo)
                  | _visible_markers(node[2], depth, visible_memo, use_memo))
    elif tag in ("lam", "forall"):
        # Binder domains are type positions, not proof-use evidence here.
        result = _visible_markers(node[4], depth + 1, visible_memo, use_memo)
    elif tag == "let":
        body = node[5]
        result = _visible_markers(body, depth + 1, visible_memo, use_memo)
        if _uses_bvar(body, 0, use_memo):
            result |= _visible_markers(node[4], depth, visible_memo, use_memo)
    elif tag in ("mdata", "mark"):
        result = _visible_markers(node[2], depth, visible_memo, use_memo)
    elif tag == "proj":
        result = _visible_markers(node[3], depth, visible_memo, use_memo)
    else:
        result = set()
    visible_memo[key] = result
    return result


def marked_use(marked, original, marker, *, source, span):
    """Recover the root and report whether ``marker`` is proof-consumed."""
    _text(marker, "marker identity")
    _text(source, "source")
    require(type(span) is list and len(span) == 2
            and all(type(value) is int for value in span), "source span")
    lo, hi = span
    raw = source.encode("utf-8")
    require(0 <= lo < hi <= len(raw), "source span")
    raw[lo:hi].decode("utf-8")
    base = {"marker": marker, "source_sha256": digest(source), "span": list(span)}
    try:
        markers = []
        cleaned = _strip(marked, 0, markers)
        original_check = compare_closed(original, original)
        if original_check["classification"] != "exact":
            return dict(base, status="hold", reason="invalid_original_root",
                        visible_markers=[])
        if canon(cleaned) != canon(original):
            return dict(base, status="hold", reason="original_root_mismatch",
                        visible_markers=[])
        if markers.count(marker) != 1:
            return dict(base, status="hold", reason="marker_inventory",
                        visible_markers=[])
        visible = _visible_markers(marked, 0, {}, {})
    except (TypeError, ValueError) as error:
        return dict(base, status="hold", reason=str(error), visible_markers=[])
    return dict(base, status="consumed" if marker in visible else "unused",
                root_sha256=digest(cleaned), visible_markers=sorted(visible))


def _goal_frames(value):
    require(type(value) is list, "ordered goals")
    seen = set()
    for frame in value:
        require(type(frame) is list and len(frame) == 2, "goal frame")
        identity, display = frame
        _text(identity, "goal identity")
        _text(display, "goal display", empty=True)
        require(identity not in seen, "repeated goal identity")
        seen.add(identity)
    return value


def _receipt(value, *, original):
    require(type(value) is dict and set(value) == _RECEIPT_KEYS, "receipt schema")
    source = _text(value["source"], "receipt source")
    raw = source.encode("utf-8")
    span = value["span"]
    require(type(span) is list and len(span) == 2
            and all(type(x) is int for x in span), "receipt span")
    lo, hi = span
    require(0 <= lo < hi <= len(raw), "receipt span")
    prefix = _text(value["prefix"], "receipt prefix", empty=True)
    require(raw[:lo].decode("utf-8") == prefix, "prefix continuity")
    tactic = _text(value["tactic"], "receipt tactic")
    if original:
        require(raw[lo:hi].decode("utf-8") == tactic, "tactic source continuity")
    else:
        require(tactic == "skip", "synthetic no-op tactic")
    _goal_frames(value["goals"])
    require(value["subset"] in _SUBSETS, "receipt subset")
    require(value["continuation"] in _CONTINUATIONS, "receipt continuation")
    require(type(value["holds"]) is list
            and all(isinstance(hold, str) and hold for hold in value["holds"]),
            "receipt holds")
    require(type(value["reference"]) is list, "reference term")
    if value["continuation"] == "complete":
        require(type(value["term"]) is list, "complete proof term")
        classification = compare_closed(value["term"], value["reference"])
        require(classification["classification"] == value["subset"],
                "subset classification")
    else:
        require(value["term"] is None, "incomplete proof term")
    return value


def _trace_binding(value):
    require(type(value) is dict and {
        "marker", "source_sha256", "span", "status", "visible_markers",
    } <= set(value), "trace receipt")
    require(value["status"] in ("consumed", "unused", "hold"), "trace status")
    require(pin(value["source_sha256"]), "trace source pin")
    _text(value["marker"], "trace marker")
    require(type(value["span"]) is list and len(value["span"]) == 2,
            "trace span")
    require(type(value["visible_markers"]) is list
            and all(isinstance(marker, str) and marker
                    for marker in value["visible_markers"]), "visible markers")
    return value


def assess_contribution(original, noop, traced):
    """Assess one synthetic action without granting admission or eligibility."""
    original = _receipt(original, original=True)
    noop = _receipt(noop, original=False)
    traced = _trace_binding(traced)
    base = {"subset": original["subset"], "admission": "not_granted",
            "holds": list(original["holds"]) + list(noop["holds"])}
    if (original["source"] != noop["source"] or original["span"] != noop["span"]
            or original["prefix"] != noop["prefix"]):
        return dict(base, status="hold", reason="receipt_binding")
    if original["subset"] != noop["subset"]:
        return dict(base, status="hold", reason="subset_drift")
    if canon(original["reference"]) != canon(noop["reference"]):
        return dict(base, status="hold", reason="reference_drift")
    if (traced["source_sha256"] != digest(original["source"])
            or traced["span"] != original["span"]):
        return dict(base, status="hold", reason="trace_binding")
    if (traced["status"] == "consumed"
            and (not pin(traced.get("root_sha256"))
                 or traced["root_sha256"] != digest(original["term"]))):
        return dict(base, status="hold", reason="trace_root_binding")
    if original["continuation"] != "complete":
        return dict(base, status="hold", reason="original_incomplete")
    original_class = compare_closed(original["term"], original["reference"])
    if original_class["classification"] != original["subset"]:
        return dict(base, status="hold", reason="original_subset_mismatch")
    noop_class = None
    if noop["continuation"] == "complete":
        noop_class = compare_closed(noop["term"], noop["reference"])
        if noop_class["classification"] != noop["subset"]:
            return dict(base, status="hold", reason="noop_subset_mismatch")
    if base["holds"]:
        return dict(base, status="hold", reason="inherited_hold")
    if traced["status"] != "consumed":
        return dict(base, status="hold", reason="no_positive_assignment_use")
    if noop["continuation"] == "incomplete":
        return dict(base, status="hold", reason="incomplete_continuation")
    if noop["continuation"] == "failed":
        return dict(base, status="candidate",
                    reason="positive_use_with_failed_continuation",
                    original_classification=original_class["classification"],
                    noop_classification=None, relation=None)
    relation = compare_closed(original["term"], noop["term"])
    same_state = original["goals"] == noop["goals"]
    # Exact equality is also equality up to zero renamings in the alpha
    # subset. Keep the subset label and the relation as separate fields.
    permitted = (("exact", "alpha_verified")
                 if original["subset"] == "alpha_verified" else ("exact",))
    result = dict(base, original_classification=original_class["classification"],
                  noop_classification=noop_class["classification"],
                  relation=relation["classification"], same_ordered_state=same_state)
    if relation["classification"] in permitted and same_state:
        return dict(result, status="hold", reason="redundant_noop")
    if relation["classification"] in permitted:
        return dict(result, status="hold", reason="state_only_change")
    return dict(result, status="hold", reason="proof_or_subset_mismatch")
