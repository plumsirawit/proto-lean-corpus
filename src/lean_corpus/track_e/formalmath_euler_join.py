"""Euler-only signed screening join, before independent split and reload.

The caller reopens the frozen local binding, current trust and withdrawal
registry, independently completed audit and authenticated response on each use.
Historical packets stay on their original verifier. No admission or grant here.
"""
from copy import deepcopy
import json

from . import formalmath_euler_authority as authority
from .formalmath_admission import digest, frame, pin, reconcile, require
from .formalmath_custody import checksum, parse
from .formalmath_families import closure, verify_closed
from .formalmath_withdrawals import issue


def ingest(rows, ledger, coverage, review, *, delivered, audit, audit_pin, binding,
           trust_pin, policy_inputs, refresh, manifest, manifest_pin, signature, data,
           work, guard):
    """Resolve only screening and withdrawal on a fresh copy of a pending ledger."""
    guard()
    require(all(type(x) is bytes for x in (delivered, manifest, signature, data)),
            "immutable delivery")
    require(set(audit) == {"binding", "decisions", "comparison", "sample", "containment"}
            and all(map(pin, audit.values())) and digest(audit) == audit_pin
            and audit["binding"] == binding and audit["decisions"] == checksum(data),
            "independent audit binding")
    initial = digest([ledger, coverage, review, audit])

    def reopen():
        guard()
        trust, registry, args = refresh()
        doc = issue(registry, coverage, ledger, **args)
        require(frame(doc) == delivered, "status delivery")
        return trust, registry, args

    verified = authority.verify(
        coverage, ledger, review, binding=binding, trust_pin=trust_pin, manifest_pin=manifest_pin,
        audit_pin=audit_pin, policy_inputs=policy_inputs, refresh=reopen, manifest=manifest,
        signature=signature, data=data, work=work, guard=guard)
    signed = json.loads(manifest)
    epoch = signed["epoch"]
    out = deepcopy(ledger)
    total = 0
    for i, line in enumerate(data.splitlines(keepends=True)):
        if i % 128 == 0:
            guard()
        item = parse(line, "family members disposition withdrawal")
        group, level, disposition = (item[k] for k in ("family", "withdrawal", "disposition"))
        failed = level == "revoked" or disposition == "exclude"
        passed = level == "active" and disposition == "continue"
        status = "failed" if failed else "passed" if passed else "awaiting_evidence"
        withdrawal = {"active": "passed", "pending": "awaiting_evidence", "revoked": "failed"}[level]
        for member in item["members"]:
            total += int(passed)
            for k in coverage["units"][member["handle"]]["ids"]:
                d = out["decisions"][k]
                checks = d["checks"]
                require("split" not in d and checks["split"]["status"] == "awaiting_computation"
                        and checks["blind"]["status"] == checks["withdrawal"]["status"]
                        == "awaiting_evidence", "not a pending ledger")
                require(d["origins"] and d["chronology"] == [
                    dict(source_date_status=o["source_date_status"], target_family_match="unresolved")
                    for o in d["origins"]], "chronology drift")
                for origin, chrono in zip(d["origins"], d["chronology"], strict=True):
                    require(origin["target_family_match"] == "unresolved", "prior disposition")
                    if disposition in ("continue", "label-dev"):
                        match = "none" if disposition == "continue" else "dev"
                        origin["target_family_match"] = chrono["target_family_match"] = match
                d["closed_family"] = group
                checks["blind"] = dict(owner="custodian", status=status, family=group,
                                       disposition=disposition, withdrawal=level,
                                       evidence=digest([binding, audit_pin, manifest_pin, item, k]))
                checks["withdrawal"] = dict(owner="Euler", status=withdrawal, epoch=epoch,
                                            evidence=digest([epoch, k, level, group]))
    components = closure(coverage, review["features"], review["provenance"], guard)
    require(total == verified["passing"] and
            verify_closed(coverage, components, out, guard) == verified["families"], "join drift")
    out["recipe"] = digest([authority.NAMESPACE, initial, binding, trust_pin, manifest_pin,
                            checksum(signature), audit_pin, epoch])
    out["withdrawal_epoch"] = epoch
    out["custody"] = dict(manifest=manifest_pin, epoch=epoch, expires=signed["expires"])
    _, _, ready = reconcile(rows, out, digest(out), guard)
    trust, _, args = reopen()
    require(not ready and signed["issued"] <= args["now"] < signed["expires"]
            and digest(trust) == trust_pin and digest([ledger, coverage, review, audit]) == initial,
            "changed join authority")
    guard()
    return out
