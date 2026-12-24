"""Candidate-side intake for a signed, blind screening return.

The caller supplies the independently authenticated authority key, manifest
pin, active epoch, clock, policy version and frozen local inputs. Verify them
again on reuse. No protected data, split assignment or training authority.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from .formalmath_admission import digest, frame, pin, reconcile, require

SCHEMA = "formalmath-screen-v1"
DISPOSITIONS = {"continue", "label-dev", "pending", "exclude"}
WITHDRAWALS = {"active", "pending", "revoked"}


def checksum(raw):
    return sha256(raw).hexdigest()


def parse(raw, fields):
    row = json.loads(raw.decode("ascii"))
    require(type(row) is dict and set(row) == set(fields.split()) and frame(row) == raw,
            "noncanonical return or unexpected fields")
    return row


def authenticate(manifest, signature, *, authority_key, manifest_pin, work):
    """Only a caller-pinned SSH signing key. Do not import keys from the return."""
    require(len(manifest) <= 8192 and checksum(manifest) == manifest_pin, "manifest pin")
    require(re.fullmatch(rb"ssh-ed25519 [A-Za-z0-9+/]{68}", authority_key)
            and 0 < len(signature) <= 8192, "custody credentials")
    with TemporaryDirectory(dir=work) as tmp:
        key, sig = Path(tmp)/"allowed", Path(tmp)/"signature"
        key.write_bytes(b"zahedi " + authority_key + b"\n")
        sig.write_bytes(signature)
        result = subprocess.run(
            ["/usr/bin/ssh-keygen", "-Y", "verify", "-f", str(key), "-I", "zahedi",
             "-n", SCHEMA, "-s", str(sig)], input=manifest, capture_output=True,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, timeout=10)
        require(result.returncode == 0, "custodian signature")


def index_request(coverage, ledger):
    """Check the producer-only crosswalk against all frozen local actions."""
    require(coverage["selection"] == ledger["snapshot"] and not coverage["uses"]
            and all(pin(coverage[k]) for k in ("request", "selection", "staging")),
            "wrong request")
    actions = set()
    units = coverage["units"]
    require(units, "empty request")
    for handle, unit in units.items():
        require(pin(handle) and all(pin(unit[k]) for k in ("request", "screen_family", "local_family"))
                and type(unit["ids"]) is list and unit["ids"], "invalid candidate binding")
        for k in unit["ids"]:
            require(pin(k) and k not in actions and k in ledger["decisions"]
                    and ledger["decisions"][k]["closed_family"] == unit["local_family"],
                    "action or family mismatch")
            actions.add(k)
    require(actions == ledger["decisions"].keys(), "incomplete action coverage")
    return units


def ingest(rows, ledger, coverage, manifest, signature, data, *, ledger_pin,
           coverage_pin, manifest_pin, authority_key, current_epoch, policy, now, work, guard):
    """Return a successor with only the blind stage resolved. Never issue a grant."""
    guard()
    require(digest(ledger) == ledger_pin and digest(coverage) == coverage_pin, "local pins")
    units = index_request(coverage, ledger)
    authenticate(manifest, signature, authority_key=authority_key,
                 manifest_pin=manifest_pin, work=work)
    m = parse(manifest, "schema authority scope request staging policy issued expires epoch "
              "coverage audit bytes sha256 subset")
    require(m["schema"] == SCHEMA and m["authority"] == "zahedi"
            and m["scope"] == "candidate-screening-only"
            and m["request"] == coverage["request"] and m["staging"] == coverage["staging"]
            and m["coverage"] == m["audit"] == "complete", "scope or coverage")
    require(pin(policy) and policy == m["policy"] and pin(current_epoch)
            and m["epoch"] == current_epoch and type(now) is int
            and type(m["issued"]) is type(m["expires"]) is int
            and 0 <= m["issued"] <= now < m["expires"], "policy, epoch or validity")
    require(type(m["bytes"]) is int and 0 < len(data) == m["bytes"] <= 1024*len(units)
            and checksum(data) == m["sha256"], "decision bytes")
    families, seen, links, subset = {}, set(), {}, []
    for line in data.splitlines(keepends=True):
        item = parse(line, "family members disposition withdrawal")
        group, members = item["family"], item["members"]
        require(pin(group) and group not in families and type(members) is list and members
                and item["disposition"] in DISPOSITIONS and item["withdrawal"] in WITHDRAWALS,
                "invalid family")
        families[group] = item
        for member in members:
            require(type(member) is dict and set(member) == {"handle", "binding", "family"},
                    "member fields")
            h = member["handle"]
            require(pin(h) and h not in seen and h in units, "duplicate or foreign handle")
            unit = units[h]
            require(unit["request"] == member["binding"]
                    and unit["screen_family"] == member["family"], "stale binding")
            for field in ("local_family", "screen_family"):
                require(links.setdefault((field, unit[field]), group) == group, "split family")
            seen.add(h)
            if item["disposition"] == "continue" and item["withdrawal"] == "active":
                subset.append(h)
    require(seen == units.keys() and digest(sorted(subset)) == m["subset"], "missing coverage")
    guard()
    out = deepcopy(ledger)
    for group, item in families.items():
        disposition, withdrawal = item["disposition"], item["withdrawal"]
        failed = disposition == "exclude" or withdrawal == "revoked"
        passed = disposition == "continue" and withdrawal == "active"
        status = "failed" if failed else "passed" if passed else "awaiting_evidence"
        for member in item["members"]:
            for k in units[member["handle"]]["ids"]:
                d = out["decisions"][k]
                checks = d["checks"]
                require(checks["blind"]["status"] == checks["withdrawal"]["status"] ==
                        "awaiting_evidence" and checks["split"]["status"] == "awaiting_computation"
                        and "split" not in d, "not a pending ledger")
                require(d["origins"] and d["chronology"] == [
                    {f: o[f] for f in ("target_family_match", "source_date_status")}
                    for o in d["origins"]], "original chronology")
                for origin, chrono in zip(d["origins"], d["chronology"], strict=True):
                    require(chrono["target_family_match"] == "unresolved", "prior disposition")
                    if disposition in ("continue", "label-dev"):
                        match = "none" if disposition == "continue" else "dev"
                        origin["target_family_match"] = chrono["target_family_match"] = match
                d["closed_family"] = group
                checks["blind"] = dict(owner="custodian", status=status, family=group,
                                       disposition=disposition, withdrawal=withdrawal,
                                       evidence=digest([manifest_pin, item, k]))
    out["recipe"] = digest([ledger_pin, coverage_pin, manifest_pin, checksum(signature)])
    out["custody"] = dict(manifest=manifest_pin, epoch=current_epoch, expires=m["expires"])
    _, _, ready = reconcile(rows, out, digest(out), guard)
    require(not ready, "unexpected admission")
    return out
