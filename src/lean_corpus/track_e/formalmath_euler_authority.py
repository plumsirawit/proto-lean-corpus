"""Euler-only screening receipt verification. Never dispatch on the incoming signer.

This is a pre-adoption check. The operator keeps the frozen binding, policy,
trust pin and accepted receipt pin separately from untrusted responses.
Only a verified aggregate is returned. This module cannot assign a split,
activate custody, sign, or replace the historical Zahedi verifier.
"""
import base64
import hashlib
import hmac
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from .formalmath_admission import digest, pin, require
from .formalmath_custody import DISPOSITIONS, checksum, index_request, parse
from .formalmath_families import closure
from .formalmath_withdrawals import RANK, issue

AUTHORITY = "euler-formalmath"
NAMESPACE = "formalmath-euler-screen-v1"


def policy(base_policy, procedure, reference, audit):
    """Commit to a specific verified procedure, reference and audit revision."""
    pins = [base_policy, procedure, reference, audit]
    require(all(map(pin, pins)), "missing Euler policy input")
    return digest([NAMESPACE, AUTHORITY, *pins])


def _public(trust, expected):
    require(pin(expected) and digest(trust) == expected
            and trust["authority"] == AUTHORITY and trust["purpose"] == NAMESPACE
            and trust["confirmed"] == "independent" and trust["revoked"] is False,
            "Euler trust")
    key = trust["key"].encode("ascii")
    alg, encoded = key.split(b" ")
    raw = base64.b64decode(encoded, validate=True)
    require(alg == b"ssh-ed25519" and len(raw) == 51
            and raw[:19] == b"\x00\x00\x00\x0bssh-ed25519\x00\x00\x00\x20"
            and base64.b64encode(raw) == encoded, "Euler key format")
    fp = base64.b64encode(hashlib.sha256(raw).digest()).decode().rstrip("=")
    require(hmac.compare_digest("SHA256:" + fp, trust["fingerprint"]), "Euler fingerprint")
    return key


def freeze(coverage, ledger, review, status, trust_pin):
    """Persist the digest of this local binding before submitting the request."""
    require(pin(trust_pin) and review["coverage"] == digest(coverage)
            and review["ledger"] == digest(ledger) and pin(review["evidence"])
            and review["holds"] == [] and status["request"] == coverage["request"]
            and status["staging"] == coverage["staging"], "Euler request inputs")
    return digest([NAMESPACE, AUTHORITY, trust_pin, coverage, ledger, review, status])


def _verify(public, manifest, signature, work):
    require(0 < len(signature) <= 8192, "Euler signature length")
    with TemporaryDirectory(dir=work) as tmp:
        keys, sig = Path(tmp) / "allowed", Path(tmp) / "sig"
        keys.write_bytes(AUTHORITY.encode() + b" " + public + b"\n")
        sig.write_bytes(signature)
        result = subprocess.run(
            ["/usr/bin/ssh-keygen", "-Y", "verify", "-I", AUTHORITY, "-n", NAMESPACE,
             "-f", str(keys), "-s", str(sig)], input=manifest, capture_output=True,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, timeout=10)
        require(result.returncode == 0, "Euler signature")


def verify(coverage, ledger, review, *, binding, trust_pin, manifest_pin, audit_pin,
           policy_inputs, refresh, manifest, signature, data, work, guard):
    """Refresh returns the trusted key record, registry and current issue inputs.

    The caller supplies an independent completed audit commitment for this
    frozen request. Reuse requires the same receipt pin and fresh local state.
    """
    def current():
        guard()
        trust, registry, inputs = refresh()
        key = _public(trust, trust_pin)
        doc = issue(registry, coverage, ledger, **inputs)
        require(doc["policy"] == policy(*policy_inputs), "Euler policy")
        require(pin(binding) and freeze(coverage, ledger, review, doc, trust_pin) == binding,
                "Euler frozen request")
        return key, doc, inputs["now"]

    public, doc, now = current()
    require(0 < len(manifest) <= 8192 and checksum(manifest) == manifest_pin,
            "Euler manifest pin")
    _verify(public, manifest, signature, work)
    m = parse(manifest, "schema authority scope request staging binding policy generation "
              "issued expires epoch coverage audit audit_pin bytes sha256 subset")
    require(m["schema"] == NAMESPACE and m["authority"] == AUTHORITY
            and m["scope"] == "candidate-screening-only" and m["binding"] == binding
            and m["coverage"] == m["audit"] == "complete"
            and pin(audit_pin) and m["audit_pin"] == audit_pin
            and type(m["generation"]) is int and all(m[k] == doc[k] for k in
                ("request", "staging", "policy", "generation", "epoch")), "Euler scope")
    require(type(m["issued"]) is type(m["expires"]) is int
            and doc["issued"] <= m["issued"] <= now < m["expires"] <= doc["expires"],
            "Euler lifetime")
    units = index_request(coverage, ledger)
    require(type(m["bytes"]) is int and 0 < len(data) == m["bytes"] <= len(units)*1024
            and checksum(data) == m["sha256"], "Euler payload")
    components = closure(coverage, review["features"], review["provenance"], guard)
    seen, groups, owner, passing = set(), set(), {}, []
    for line in data.splitlines(keepends=True):
        row = parse(line, "family members disposition withdrawal")
        group, members = row["family"], row["members"]
        require(pin(group) and group not in groups and type(members) is list and members
                and row["disposition"] in DISPOSITIONS, "Euler family")
        groups.add(group)
        handles = []
        for item in members:
            h = item["handle"]
            require(pin(h) and h in units and h not in seen
                    and item == dict(handle=h, binding=units[h]["request"],
                                     family=units[h]["screen_family"]), "Euler member")
            seen.add(h)
            handles.append(h)
            require(owner.setdefault(components[h], group) == group, "Euler split family")
        level = max((doc["statuses"][h] for h in handles), key=RANK.get)
        require(level == row["withdrawal"], "Euler withdrawal mismatch")
        if level == "active" and row["disposition"] == "continue":
            passing.extend(handles)
    require(seen == units.keys() and digest(sorted(passing)) == m["subset"], "Euler subset")
    again, refreshed, end = current()
    require(again == public and refreshed == doc and now <= end < m["expires"],
            "Euler state changed")
    guard()
    return dict(families=len(groups), units=len(seen), passing=len(passing),
                manifest=manifest_pin, binding=binding, admitted=0)
