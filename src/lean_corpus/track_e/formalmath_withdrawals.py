"""Producer-only evidence and authenticated family joins. No grant of use."""

import base64
import hashlib
import hmac
import json
from pathlib import Path

from . import rights
from .formalmath_admission import digest, frame, pin, require
from .formalmath_custody import index_request
from .formalmath_families import ingest_closed

FILES = ("EXCLUSIONS", "FORMALMATH_SCREEN_V2", "FORMALMATH_SCREEN_RETURN", "RIGHTS", "READMISSION")
RANK = {"active": 0, "pending": 1, "revoked": 2}
SCHEMA = "formalmath-withdrawals-v2"


def policy(docs):
    return digest(["formalmath-policy-v2", *[
        hashlib.sha256((Path(docs) / (f + ".md")).read_bytes()).hexdigest() for f in FILES]])


def trusted_key(trust, expected):
    """Load the owner-confirmed producer pin, never a key from a return."""
    require(pin(expected) and digest(trust) == expected and trust["version"] == 1
            and trust["confirmed"] == "owner-direct-session"
            and trust["purpose"] == "formalmath-screen-v1" and trust["authority"] == "zahedi",
            "untrusted authority")
    alg, data = trust["key"].split(" ")
    raw = base64.b64decode(data, validate=True)
    require(alg == "ssh-ed25519" and len(raw) == 51
            and raw[:19] == b"\0\0\0\x0bssh-ed25519\0\0\0\x20", "wrong signing key")
    fingerprint = base64.b64encode(hashlib.sha256(raw).digest()).decode().rstrip("=")
    require(hmac.compare_digest("SHA256:" + fingerprint, trust["fingerprint"]), "key mismatch")
    return trust["key"].encode("ascii")


def _states(registry, guard):
    """Review the complete pinned DAG once. An unknown ancestor never passes."""
    require(registry["schema"] == "euler-provenance-v2"
            and pin(registry["review"]) and pin(registry["previous"])
            and registry["scope"] == "private-formal-screening", "registry review")
    for field in ("objections", "withdrawn", "holds"):
        values = registry[field]
        require(type(values) is list and all(map(pin, values)) and values == sorted(set(values)),
                "invalid register")
    revoked = set(registry["withdrawn"]) | set(registry["objections"]) | rights.HISTORICAL_WITHDRAWALS
    held = set(registry["holds"]) | rights.ACTIVE_ORIGIN_HOLDS
    nodes = registry["nodes"]
    require(nodes and all(map(pin, nodes)), "empty or invalid ancestry")
    states, visiting = {}, set()
    for key in nodes:
        stack = [(key, False)]
        while stack:
            k, finish = stack.pop()
            if k in states:
                continue
            if len(states) % 512 == 0:
                guard()
            node = nodes.get(k)
            if node is None:
                states[k] = "revoked" if k in revoked else "pending"
                continue
            parents, identities = node["parents"], node["identities"]
            require(type(parents) is list and type(identities) is list and identities
                    and all(map(pin, parents + identities)) and node["state"] in RANK
                    and pin(node["evidence"]), "invalid provenance")
            if not finish:
                require(k not in visiting, "cyclic ancestry")
                visiting.add(k)
                stack.append((k, True))
                stack.extend((v, False) for v in parents)
                continue
            visiting.remove(k)
            scope = {k, *identities}
            state = max([node["state"], *(states[v] for v in parents)], key=RANK.get)
            if scope & revoked:
                state = "revoked"
            elif state == "active" and (scope & held or node.get("reviewed") is not True):
                state = "pending"
            states[k] = state
    return states


def epoch(doc):
    return digest(["producer-epoch-v2", doc["policy"], doc["request"], doc["staging"],
                   doc["generation"], doc["registry"], doc["issued"], doc["expires"],
                   digest(doc["statuses"])])


def issue(registry, coverage, ledger, *, registry_pin, current_policy, generation, now, guard):
    """Use current locally pinned inputs at issue, adoption and every reuse."""
    guard()
    require(pin(registry_pin) and digest(registry) == registry_pin
            and type(generation) is int and generation >= 2 and registry["generation"] == generation
            and pin(current_policy) and registry["policy"] == current_policy
            and registry["coverage"] == digest(coverage) and registry["ledger"] == digest(ledger),
            "stale registry or scope")
    issued, expires = registry["issued"], registry["expires"]
    require(type(now) is type(issued) is type(expires) is int and 0 <= issued <= now < expires,
            "stale review")
    units = index_request(coverage, ledger)
    require(set(ledger["decisions"]) == set(registry["actions"]), "incomplete producer coverage")
    states = _states(registry, guard)
    statuses = {}
    for h, unit in units.items():
        values = []
        for k in unit["ids"]:
            root = registry["actions"][k]
            require(pin(root) and root in registry["nodes"] and k in registry["nodes"][root]["identities"]
                    and registry["nodes"][root]["parents"], "unbound action")
            values.append(states[root])
        statuses[h] = max(values, key=RANK.get)
    result = dict(schema=SCHEMA, policy=current_policy, request=coverage["request"],
                  staging=coverage["staging"], generation=generation, registry=registry_pin,
                  issued=issued, expires=expires, statuses=statuses)
    result["epoch"] = epoch(result)
    guard()
    return result


def ingest_current(rows, ledger, coverage, *, refresh, delivered, manifest, **params):
    """refresh reopens the trusted local state, signer and clock under STOP guards."""
    def current():
        registry, inputs, key = refresh()
        doc = issue(registry, coverage, ledger, **inputs)
        require(frame(doc) == delivered, "stale status delivery")
        return doc, inputs["now"], key

    doc, now, key = current()
    out = ingest_closed(rows, ledger, coverage, manifest=manifest, authority_key=key,
                        current_epoch=doc["epoch"], policy=doc["policy"], now=now, **params)
    signed = json.loads(manifest)
    require(doc["issued"] <= signed["issued"] < signed["expires"] <= doc["expires"], "status lifetime")
    merged = {}
    for h, unit in coverage["units"].items():
        for k in unit["ids"]:
            d = out["decisions"][k]
            merged.setdefault(d["closed_family"], []).append(doc["statuses"][h])
    levels = {g: max(v, key=RANK.get) for g, v in merged.items()}
    for k, d in out["decisions"].items():
        level = levels[d["closed_family"]]
        require(d["checks"]["blind"]["withdrawal"] == level, "custodian withdrawal disagreement")
        state = {"revoked": "failed", "active": "passed", "pending": "awaiting_evidence"}[level]
        d["checks"]["withdrawal"] = dict(owner="Euler", status=state, epoch=doc["epoch"],
                                          evidence=digest([doc["epoch"], k, level, d["closed_family"]]))
    out["withdrawal_epoch"] = doc["epoch"]
    out["recipe"] = digest([out["recipe"], doc["registry"], doc["epoch"]])
    again, stop, signer = current()
    require(again == doc and signer == key and now <= stop < signed["expires"], "authority changed")
    return out
