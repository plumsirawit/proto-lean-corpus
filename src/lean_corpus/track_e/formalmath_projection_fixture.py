"""Synthetic, offline v2 interoperability fixture. Cannot approve a training split."""

from collections import Counter
from hashlib import sha256
import json

from .formalmath_reduction import literal_id, require

SCHEMA = "programme-a/projection-v2"
LEAN = "leanprover/lean4:v4.37.0-rc2"
MATHLIB = "0c200c9b54fe785fbaeea52be8f47c60245788bc"
LOCK = "1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65"
PAIRS = "pairs.jsonl"
EVIDENCE = "evidence.jsonl"
MANIFEST = "manifest.json"


def _line(obj):
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("ascii")


def _digest(data):
    return sha256(data).hexdigest()


def _ref(label):
    return _digest(("fixture-only/" + label).encode("ascii"))


def _target():
    return dict(lean=LEAN, mathlib=MATHLIB, lock=LOCK)


def _origin(source, creator, declaration, step, migrated=False):
    """All provenance, family and review references are invented."""
    key = source + "/" + declaration
    occurrence = _ref(key + "/" + step)
    return dict(source=_ref(source), revision=_ref(source + "/revision"),
                environment=_ref(source + "/original"), creator=creator,
                chrono="after-pin" if migrated else "at-or-before-pin",
                file=_ref(source + "/file"), declaration=_ref(key),
                occurrence=occurrence, evidence=_ref(occurrence),
                compatibility="migrated" if migrated else "unchanged",
                patch=_ref(key + "/diff") if migrated else None)


def fixture():
    """Return three canonical byte strings in memory, without any file I/O."""
    rows = [
        ("⊢ True → True", "intro h", "C", "one",
         [_origin("left", "human", "identity", "1")]),
        ("h : True\n⊢ True", "exact h", "B", "one",
         [_origin("left", "human", "identity", "2"),
          _origin("right", "ai", "port", "2", True)]),
        ("h : True\n⊢ True", "trivial", "A", "one",
         [_origin("right", "mixed", "alternate", "1", True)]),
        ("⊢ 0 = (0 : Nat)", "rfl", "A", "two",
         [_origin("right", "other", "reflexivity", "1")]),
    ]
    pairs, ledger = [], []
    for goal, tactic, label, family, origins in rows:
        uid = literal_id(goal, tactic)
        pairs.append(_line(dict(id=uid, goal=goal, tactic=tactic)))
        ledger.append(_line({"id": uid, "class": label, "family": _ref(family),
                             "origins": sorted(origins, key=lambda o: o["occurrence"])}))
    files = {PAIRS: b"".join(pairs), EVIDENCE: b"".join(ledger)}
    manifest = dict(schema=SCHEMA, split="fixture", eligibility="synthetic-only",
                    target=_target(), goal_sep="\n", max_tactic_chars=192,
                    recipe=_ref("recipe"), count=4, occurrences=5,
                    classes=dict(A=2, B=1, C=1),
                    files={k: _digest(v) for k, v in files.items()})
    files[MANIFEST] = _line(manifest)
    return files


def _parse(raw):
    require(type(raw) is bytes and raw.endswith(b"\n"), "framing")
    for line in raw.splitlines(keepends=True):
        obj = json.loads(line.decode("ascii"))
        require(type(obj) is dict and _line(obj) == line, "noncanonical JSON")
        yield obj


def _hash(value):
    return type(value) is str and len(value) == 64 and all(
        c in "0123456789abcdef" for c in value)


def check_fixture(files, pin):
    """Test a peer's byte reconstruction. No data or evidence is returned."""
    require(set(files) == {MANIFEST, PAIRS, EVIDENCE}, "inventory")
    require(_digest(files[MANIFEST]) == pin, "manifest pin")
    manifest, = _parse(files[MANIFEST])
    expected = fixture()
    baseline, = _parse(expected[MANIFEST])
    require(set(manifest) == set(baseline), "manifest fields")
    for name in baseline.keys() - {"files"}:
        require(_line(manifest[name]) == _line(baseline[name]), name)
    require(manifest["files"] == {k: _digest(files[k]) for k in (PAIRS, EVIDENCE)},
            "payload pin")
    ids, occurrences, sources = set(), set(), set()
    families, classes = {}, Counter()
    for row, ev in zip(_parse(files[PAIRS]), _parse(files[EVIDENCE]), strict=True):
        require(set(row) == {"id", "goal", "tactic"} and
                set(ev) == {"id", "class", "family", "origins"}, "row fields")
        g, t = row["goal"], row["tactic"]
        require(type(g) is str and g.strip() and "\n\n" not in g and
                type(t) is str and 0 < len(t) <= 192 and t == t.strip(), "surface")
        uid = literal_id(g, t)
        require(uid == row["id"] == ev["id"] and uid not in ids, "pair join")
        ids.add(uid)
        family, label = ev["family"], ev["class"]
        require(_hash(family) and label in ("A", "B", "C"), "classification")
        classes[label] += 1
        origins = ev["origins"]
        require(type(origins) is list and origins, "missing provenance")
        previous = ""
        for origin in origins:
            refs = {"source", "revision", "environment", "file", "declaration",
                    "occurrence", "evidence"}
            require(type(origin) is dict and set(origin) == refs | {
                "creator", "chrono", "compatibility", "patch"
            } and all(_hash(origin[k]) for k in refs), "origin fields")
            require(origin["creator"] in ("human", "ai", "mixed", "other") and
                    origin["chrono"] in ("at-or-before-pin", "after-pin"), "provenance")
            mode, patch = origin["compatibility"], origin["patch"]
            require((mode == "unchanged" and patch is None) or
                    (mode == "migrated" and _hash(patch)), "migration")
            key = origin["occurrence"]
            require(key > previous and key not in occurrences, "occurrence order")
            previous = key
            occurrences.add(key)
            sources.add(origin["source"])
            for ref in (("goal", g), ("declaration", origin["declaration"])):
                require(families.setdefault(ref, family) == family, "family conflict")
    require(len(ids) == manifest["count"] and len(occurrences) == manifest["occurrences"]
            and dict(classes) == manifest["classes"], "counts")
    # Even internally consistent substitutions must fail with a caller-supplied new pin.
    require(files == expected, "fixture bytes")
    return dict(pairs=len(ids), origins=len(occurrences), sources=len(sources),
                families=len(set(families.values())), classes=dict(classes))
