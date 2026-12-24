"""Private admission from authenticated production receipts. No fitting or scoring.

The trusted caller supplies the current decision pin independently of candidate
bytes and runs under its STOP guards. Pins are commitments, not authentication.
Each decision covers one exact row and target in the pinned input, with a
separate evidence commitment per role. No protected examples enter this API.
"""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import re
from tempfile import NamedTemporaryFile

from .formalmath_chronology import family_disposition
from .formalmath_goal_projection import project
from .formalmath_reduction import literal_id, require

TARGET = dict(lean="leanprover/lean4:v4.37.0-rc2",
              mathlib="0c200c9b54fe785fbaeea52be8f47c60245788bc",
              lock="1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65")
POLICY = "formalmath/euler-production/1"
PENDING = "awaiting_evidence"
STATES = {"passed", "failed", PENDING, "awaiting_policy", "awaiting_computation", "unimplemented"}
ROLES = ("verification", "source", "dependencies", "trace", "withdrawal",
         "formal_surface", "family", "blind", "split")
CONTROLS = ["PAD", "SEP", "EOS", "UNK", "GSEP"]


def canon(value):
    return json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def digest(value):
    return sha256(canon(value)).hexdigest()


def pin(value):
    return isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{64}", value))


def provenance_key(revision, content, notice, license_hash, role, policy, dependencies):
    """Cache scoped evidence once. Withdrawals are checked again every run."""
    require(re.fullmatch("[0-9a-f]{40,64}", revision) and
            all(map(pin, (content, notice, license_hash, policy, dependencies))) and
            role in ("source", "dependencies", "trace"), "source scope")
    return digest([POLICY, revision, content, notice, license_hash, role, policy, dependencies])


def wire(row):
    gs, tac = row["goals"], row["tactic"]
    require(isinstance(gs, list) and isinstance(tac, str) and tac and
            tac == tac.strip() and "\0" not in tac, "surface")
    require(literal_id(gs, tac) == row["pair_id"], "identity")
    project(gs)
    tac.encode()
    w = dict(goals=gs, tactic=tac, pair_id=row["pair_id"], goal_count=len(gs),
             goal_utf8_bytes=[len(g.encode()) for g in gs])
    if len(gs) == 1:
        w["v1_id"] = literal_id(gs[0], tac)
    return w


def encoding(row, vocab):
    suffix = project(row["goals"]).suffix
    return ([4 if c is None else vocab.get(c, 3) for c in suffix] +
            [1] + [vocab.get(c, 3) for c in row["tactic"]] + [2])


def check_receipts(row, decision):
    require(decision["row"] == digest(row), "stale receipt")
    audit = decision["audit"]
    require(audit in ("pending", "passed", "discrepancy"), "audit state")
    if audit != "pending":
        require(pin(decision["audit_evidence"]), "audit evidence")
    states = {}
    require(set(decision["checks"]) == set(ROLES), "role inventory")
    for role in ROLES:
        check = decision["checks"][role]
        status = check["status"]
        require(status in STATES, "unknown decision")
        owner = "custodian" if role == "blind" else "Euler"
        require(check["owner"] == owner, "wrong issuer")
        if status in ("passed", "failed"):
            require(pin(check["evidence"]), "missing evidence")
        states[role] = status
    return states


def reconcile(rows, ledger, trusted, guard):
    guard()
    require(pin(trusted) and digest(ledger) == trusted and ledger["policy"] == POLICY
            and ledger["target"] == TARGET and pin(ledger["snapshot"])
            and ledger["inventory"] == digest(rows) and pin(ledger["recipe"]), "input pin")
    decisions = ledger["decisions"]
    require(rows and rows.keys() == decisions.keys(), "coverage")
    groups = defaultdict(list)
    owners = {}
    stages = {}
    for key, row in rows.items():
        require(key == wire(row)["pair_id"], "index drift")
        d = decisions[key]
        checks = check_receipts(row, d)
        checks["length"] = "passed" if len(row["tactic"]) <= 192 else "failed"
        text = [*row["goals"], row["tactic"]]
        if any(token in s for token in ("/-", "--", '"') for s in text):
            checks["formal_surface"] = "failed"
        fam = d["closed_family"]
        require(pin(fam), "family key")
        groups[fam].append(key)
        # Equal declarations, exact and visible goal groups cannot cross splits.
        for kind, value in (("declaration", row["declaration"]), ("family", row["family"]),
                            ("visible", row["visible_group"]),
                            ("context", digest(project(row["goals"]).suffix))):
            require(pin(value) and owners.setdefault((kind, value), fam) == fam, "split leak")
        stages[key] = checks
    guard()
    for family, keys in groups.items():
        origins = []
        disputed = False
        for k in keys:
            d = decisions[k]
            disputed |= d["audit"] == "discrepancy"
            origins.extend(d["chronology"])
            require(d["chronology"], "empty family coverage")
        disposition = family_disposition(origins)
        if disposition == "continue":
            closure = "passed"
        else:
            closure = PENDING if disposition == "pending" else "failed"
        for stage in ("family", "blind", "split"):
            statuses = {stages[k][stage] for k in keys}
            if "failed" in statuses:
                closure = "failed"
            elif closure == "passed" and statuses != {"passed"}:
                closure = PENDING
        for k in keys:
            if stages[k]["split"] == "passed":
                require(decisions[k]["split"] == "train", "wrong split")
            stages[k]["closure"] = "failed" if disputed else closure

    first = Counter()
    ready = []
    for k in sorted(rows):
        reason = next(((name, state) for name, state in stages[k].items()
                       if state != "passed"), None)
        if reason:
            first["/".join(reason)] += 1
        else:
            ready.append(k)
    guard()
    return stages, dict(first), ready


def sealed(directory, name, data):
    """Restartable write-once files. Only the final completion file commits a run."""
    dest = directory / name
    require(not dest.is_symlink(), "symlink")
    if dest.exists():
        require(dest.read_bytes() == data, "immutable output drift")
        return
    with NamedTemporaryFile(dir=directory, delete=False) as temp:
        temp.write(data)
        temp.flush()
        os.fsync(temp.fileno())
    try:
        os.link(temp.name, dest)
    finally:
        Path(temp.name).unlink()


def frame(value):
    return canon(value) + b"\n"


def run(rows, ledger, trusted, directory, guard, reader=None):
    """Join a pinned inventory, export passing rows and verify a clean reload.

    reader supplies Vibe's pinned strict pair/origin parser, family logic and
    common train/search encoder. Never invoke its synthetic batch reader.
    """
    stages, first, ready = reconcile(rows, ledger, trusted, guard)
    directory = Path(directory)
    require(not directory.is_symlink(), "unsafe run directory")
    directory.mkdir(mode=0o700, exist_ok=True)
    guard()
    sealed(directory, "inputs.json", frame(dict(ledger=trusted, snapshot=ledger["snapshot"])))
    sealed(directory, "stages.json", frame(stages))
    pairs, evidence = [], []
    decisions = ledger["decisions"]
    classes = dict.fromkeys("ABC", 0)
    occurrences = 0
    for k in ready:
        d = decisions[k]
        origins = d["origins"]
        require(d["class"] in classes and origins, "classification")
        require([{field: o[field] for field in ("target_family_match", "source_date_status")}
                 for o in origins] == d["chronology"], "origin coverage")
        require(any(o["declaration"] == rows[k]["declaration"] and
                    o["file"] == rows[k]["source"] for o in origins), "unbound origin")
        classes[d["class"]] += 1
        occurrences += len(origins)
        pairs.append(frame(wire(rows[k])))
        evidence.append(frame({"pair_id": k, "class": d["class"], "family": d["closed_family"],
                               "origins": origins}))
    guard()
    output = {"pairs.jsonl": b"".join(pairs), "evidence.jsonl": b"".join(evidence)}
    commitments = {n: sha256(data).hexdigest() for n, data in output.items()}
    manifest = dict(schema=POLICY, target=TARGET, snapshot=ledger["snapshot"], decisions=trusted,
                    split="train", recipe=ledger["recipe"], files=commitments, count=len(ready),
                    occurrences=occurrences, classes=classes, max_tactic_chars=192,
                    encoder=dict(controls=CONTROLS, goal_position_limit=1200),
                    production="Euler", training=False, release=False)
    if ready:
        require(reader is not None, "missing production parser")
        for name, data in output.items():
            sealed(directory, name, data)
        sealed(directory, "manifest.json", frame(manifest))
        reload_export(directory, manifest, rows, ready, reader, guard)
    passed = sum(decisions[k]["audit"] == "passed" for k in ready)
    report = dict(snapshot=ledger["snapshot"], inventory=len(rows), first=first,
                  admitted=len(ready), audited=passed, pending_audit=len(ready) - passed,
                  discrepancies=sum(d["audit"] == "discrepancy" for d in decisions.values()),
                  production=trusted, manifest=digest(manifest) if ready else None,
                  redistribution=0, training=False, release=False)
    guard()
    sealed(directory, "complete.json", frame(report))
    return report


def reload_export(directory, manifest, rows, ready, reader, guard):
    """Expected manifest is supplied from the trusted join, never from disk."""
    guard()
    require((directory / "manifest.json").read_bytes() == frame(manifest), "manifest mismatch")
    reader._check_target(manifest["target"])
    streams = {}
    for name in ("pairs.jsonl", "evidence.jsonl"):
        data = (directory / name).read_bytes()
        require(sha256(data).hexdigest() == manifest["files"][name], "export drift")
        streams[name] = reader.parse_stream(data, name)
    pairs = streams["pairs.jsonl"]
    require(ready and len(ready) == len(set(ready)) == manifest["count"], "identity count")
    counts = Counter(c for row in pairs for text in [*row["goals"], row["tactic"]] for c in text)
    vocab = {c: i for i, c in enumerate(sorted(c for c in counts if counts[c] >= 20), 5)}
    seen = set()
    classes = dict.fromkeys("ABC", 0)
    positions = 0
    for i, (key, row, ev) in enumerate(zip(ready, pairs, streams["evidence.jsonl"], strict=True)):
        if i % 1024 == 0:
            guard()
        goals, tac = reader._check_pair(row)
        require(row == wire(rows[key]) and set(ev) == reader.EVIDENCE_FIELDS
                and ev["pair_id"] == key and pin(ev["family"]), "reload join")
        origins = [reader._check_origin(o) for o in ev["origins"]]
        require(origins and reader.family_disposition(origins) == "continue", "blind hold")
        for o in origins:
            require(o["occurrence"] not in seen, "duplicate origin")
            seen.add(o["occurrence"])
        classes[ev["class"]] += 1
        encoded = reader.encode_model_input(goals, tac, vocab)
        require(encoded == encoding(row, vocab), "encoding mismatch")
        positions += len(encoded)
    require(classes == manifest["classes"] and len(seen) == manifest["occurrences"], "denominator")
    guard()
    sealed(directory, "reload.json", frame(dict(manifest=digest(manifest), ids=digest(ready),
                                                character_positions=positions, vocab=digest(vocab))))
