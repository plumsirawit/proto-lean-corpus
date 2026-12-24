"""Independent normalization for the isolated, answer-free reference worker.

Only for benchmark token lists and expanded TypesBench trees. The primary
normalizer and the separately authenticated inventory are supplied by the
custodian. Neither normalized material nor intermediate hashes may leave it.
"""
from hashlib import blake2b, sha256
import json
import os
from pathlib import Path
import stat
from unicodedata import normalize

from .formalmath_admission import pin, require
from .formalmath_reference_ingress import GROUPS, NAMES, TYPES, intake, _line


def _encode(value):
    return json.dumps(value, allow_nan=False, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":")).encode("utf-8")


def _digest(value):
    return sha256(_encode(value)).hexdigest()


def _nat(n):
    return type(n) is int and n >= 0


def _name(value):
    while value is not None:
        require(type(value) is list and len(value) == 2, "name")
        value, suffix = value
        require(type(suffix) is str or _nat(suffix), "name component")


def _level(level, arity):
    pending = [level]
    while pending:
        x = pending.pop()
        if x == "zero":
            continue
        require(type(x) is list and x, "level")
        if x[0] == "p":
            require(len(x) == 2 and type(x[1]) is list and len(x[1]) == 2
                    and x[1][0] is None and _nat(x[1][1]) and x[1][1] < arity, "parameter")
        else:
            require((x[0] == "s" and len(x) == 2) or
                    (x[0] in ("max", "imax") and len(x) == 3), "level form")
            pending.extend(x[1:])


def _children(node, depth, arity):
    require(type(node) is list and node and type(node[0]) is str, "expression")
    tag, *fields = node
    if tag in ("lam", "forall"):
        require(len(fields) == 3 and type(fields[0]) is str and fields[0], "binder")
        return [(fields[1], depth), (fields[2], depth + 1)]
    if tag == "let":
        require(len(fields) == 4 and type(fields[3]) is bool, "let")
        return [(fields[0], depth), (fields[1], depth), (fields[2], depth + 1)]
    if tag == "app":
        require(len(fields) == 2, "application")
        return [(fields[0], depth), (fields[1], depth)]
    if tag == "proj":
        require(len(fields) == 3 and _nat(fields[1]), "projection")
        _name(fields[0])
        return [(fields[2], depth)]
    if tag == "const":
        require(len(fields) == 2 and type(fields[1]) is list, "constant")
        _name(fields[0])
        for level in fields[1]:
            _level(level, arity)
    elif tag == "sort":
        require(len(fields) == 1, "sort")
        _level(fields[0], arity)
    else:
        require(len(fields) == 1 and (
            (tag == "b" and _nat(fields[0]) and fields[0] < depth)
            or (tag == "n" and _nat(fields[0]))
            or (tag == "str" and type(fields[0]) is str)), "literal or closed variable")
    return []


def structural(ty):
    """Postorder evaluation, counting repeated subexpressions by occurrence."""
    require(type(ty) is list and len(ty) == 2 and _nat(ty[0]), "expanded type")
    pending = [(ty[1], 0, None)]
    sizes, selected = [], set()
    while pending:
        node, depth, count = pending.pop()
        if count is None:
            children = _children(node, depth, ty[0])
            pending.append((node, depth, len(children)))
            pending.extend((child, level, None) for child, level in children)
        else:
            size = 1 + sum(sizes.pop() for _ in range(count))
            sizes.append(size)
            if 3 <= size <= 32:
                selected.add(_digest(node))
    require(len(sizes) == 1, "tree coverage")
    return [_digest(ty), sorted(selected)]


def surface(tokens):
    require(type(tokens) is list and tokens and all(
        type(t) is str and t and t != "by" and "\0" not in t for t in tokens), "tokens")
    values = [normalize("NFC", t) for t in tokens]
    windows = {_digest(values[end - 5:end]) for end in range(5, len(values) + 1)}
    exact = _digest(values)
    return [exact, sorted(windows or {exact})]


def _sealed(key, raw):
    require(pin(raw), "feature")
    return blake2b(bytes.fromhex(raw), key=key, digest_size=24).hexdigest()


def _pair(key, features):
    exact, pieces = features
    return [_sealed(key, exact), sorted(_sealed(key, x) for x in pieces)]


def _records(path, meta, guard):
    """Reopen the read-only mount with a fresh streaming byte commitment."""
    h = sha256()
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        info = os.fstat(f.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                and info.st_size == meta["bytes"], "stream changed")
        position = 0
        while True:
            raw = f.readline(8 * 2**20 + 1)
            if not raw:
                break
            if position % 32 == 0:
                guard()
            require(len(raw) <= 8 * 2**20, "record bound")
            h.update(raw)
            yield _line(raw)
            position += 1
    require(h.hexdigest() == meta["sha256"], "transport drift")


def compare(directory, plan, *, plan_pin, inventory, inventory_pin, primary, key, guard):
    """Verify every channel and return only private normalized stream pins.

    The caller supplies the frozen plan, the expected independent inventory
    and a pinned primary implementation. No caller-visible partial results.
    The benchmark name convention preserves UTF-8 bytes, whereas parser
    tokens use NFC. Mathlib DAGs have a different driver and identity rule.
    """
    guard()
    require(type(key) is bytes and len(key) == 32, "sealing key")
    require(set(inventory) == set(NAMES) and _digest(inventory) == inventory_pin,
            "inventory binding")
    intake(directory, plan, expected=plan_pin, guard=guard)
    streams = _line(plan)["streams"]
    result = {}
    for name in NAMES:
        guard()
        meta = streams[name]
        stream = sha256()
        groups, names, rows = [], [], []
        diagnostic = unresolved = emitted = 0
        for i, row in enumerate(_records(Path(directory) / (name + ".jsonl"), meta, guard)):
            if name in TYPES:
                if i == TYPES[name]:
                    require(row == [i, meta["modules"], meta["modules"]], "trailer")
                    continue
                identity, ty = row
                names.append(identity)
                rows.append(_digest(row))
                # Use the original spelling for TypesBench.
                records = [[_sealed(key, _digest(identity)), _pair(key, structural(ty))]]
            else:
                group, errors, signatures = row
                groups.append(group)
                diagnostic += int(errors != 0)
                unresolved += int(not signatures)
                records = [[_sealed(key, group), j, _pair(key, surface(tokens))]
                           for j, tokens in enumerate(signatures)]
            expected = primary(name, row, key)
            require(_encode(records) == _encode(expected), "normalization disagreement")
            for record in records:
                stream.update(_encode(record) + b"\n")
                emitted += 1
        if name in TYPES:
            summary = dict(type_records=len(names), distinct_names=len(set(names)),
                           sorted_names_sha256=_digest(sorted(names)),
                           sorted_row_digests_sha256=_digest(sorted(rows)))
            require(emitted == TYPES[name], "structural coverage")
        else:
            summary = dict(groups=len(groups), ordered_groups_sha256=_digest(groups),
                           diagnostic_files=diagnostic, unresolved_files=unresolved,
                           signatures=emitted)
            require(len(groups) == GROUPS[name], "surface coverage")
        require(_encode(summary) == _encode(inventory[name]), "inventory discrepancy")
        result[name] = dict(rows=emitted, sha256=stream.hexdigest())
    guard()
    return result
