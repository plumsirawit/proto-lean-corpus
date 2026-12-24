"""Final private v2 readback. Run only after authenticating the current ledger.

The caller independently verifies the custodian and withdrawal decisions,
passes the current revocation epoch and pins the reader installation. No
receipt or epoch is taken from an incoming candidate or from its manifest.
The intermediate local projection is never a production delivery.
"""
from hashlib import sha256
from pathlib import Path

from . import formalmath_admission as admission
from .formalmath_reduction import require


def checksum(data):
    return sha256(data).hexdigest()


def production(rows, ledger, pin, epoch, destination, peer, guard):
    """Single restartable entry point. An empty selection produces no receipt."""
    guard()
    require(admission.pin(pin) and admission.digest(ledger) == pin, "decision pin")
    require(type(ledger.get("material_findings")) is int and ledger["material_findings"] == 0,
            "unresolved material findings")
    root = Path(destination)
    require(not root.is_symlink(), "unsafe root")
    root.mkdir(mode=0o700, exist_ok=True)
    work = root / "projection"
    report = admission.run(rows, ledger, pin, work, guard, peer.R)
    if not report["admitted"]:
        return report
    _, _, order = admission.reconcile(rows, ledger, pin, guard)
    require(admission.pin(epoch) and ledger["withdrawal_epoch"] == epoch, "stale epoch")
    require(ledger["reader_contract"] == peer.CONTRACT_VERSION_V2 == "0.2-draft",
            "unknown reader contract")
    checks = [ledger["decisions"][k] for k in order]
    for d in checks:
        require(d["checks"]["withdrawal"]["epoch"] == epoch and
                d["checks"]["blind"]["family"] == d["closed_family"] and
                d["checks"]["blind"]["disposition"] == "continue", "screening coverage")
    guard()
    audit = [[k, d["audit_evidence"]] for k, d in zip(order, checks, strict=True)
             if d["audit"] == "passed"]
    require(len(audit) == report["audited"] <= len(order), "audit coverage")
    coverage = dict(coverage=len(audit), receipt=admission.digest(audit) if audit else None,
                    status="confirmed" if len(audit) == len(order) else
                    "in_progress" if audit else "pending")
    files = {n: (work / n).read_bytes() for n in ("pairs.jsonl", "evidence.jsonl")}
    classes = {label: sum(d["class"] == label for d in checks) for label in "ABC"}
    counts = dict(classes=classes, count=len(order),
                  occurrences=sum(len(d["origins"]) for d in checks))
    expected = {
        "pairs.jsonl": b"".join(admission.frame(admission.wire(rows[k])) for k in order),
        "evidence.jsonl": b"".join(admission.frame({
            "pair_id": k, "class": d["class"], "family": d["closed_family"], "origins": d["origins"]
        }) for k, d in zip(order, checks, strict=True)),
    }
    require(expected == files, "projection drift")
    manifest = dict(schema=peer.F.SCHEMA, split=peer.SPLIT, eligibility=peer.ELIGIBILITY_MARKER,
                    target=admission.TARGET, recipe=admission.digest([ledger["recipe"], pin, epoch]),
                    max_tactic_chars=192, files={k: checksum(v) for k, v in files.items()}, **counts)
    files["manifest.json"] = admission.frame(manifest)
    snapshot = checksum(files["manifest.json"])
    families = {d["closed_family"]: "continue" for d in checks}
    receipt = dict(
        schema=peer.SCHEMA_V2, contract_version=ledger["reader_contract"],
        split=peer.SPLIT, target=admission.TARGET, snapshot=snapshot,
        encoder=dict(controls=admission.CONTROLS, goal_position_limit=1200),
        rows=dict(pairs_digest=checksum(files["pairs.jsonl"]),
                  evidence_digest=checksum(files["evidence.jsonl"]), **counts),
        production_evidence=dict(status="verified", verifier="Euler", evidence_digest=pin,
                                 snapshot_bound=snapshot),
        decisions=dict(source_rights=dict(status="granted"),
                       family_screening=dict(status="confirmed",
                                             dispositions_digest=peer.dispositions_digest(families)),
                       benchmark_exclusion=dict(status="cleared"), withdrawal=dict(state="active"),
                       unresolved_findings=dict(material=ledger['material_findings'])),
        audit=coverage, eligibility=dict(marker=peer.ELIGIBILITY_MARKER, granted_by="Euler"))
    raw = admission.frame(receipt)
    receipt_pin = checksum(raw)
    guard()
    for name, data in files.items():
        admission.sealed(root, name, data)
    admission.sealed(root, "receipt.json", raw)
    guard()
    readback = {name: (root / name).read_bytes() for name in files}
    require(readback == files, "readback drift")
    result = peer.load_batch(readback, (root / "receipt.json").read_bytes(), receipt_pin)
    require(result.get("loaded") is True and result["contract"] == "v2"
            and result["rows"] == order and result["families"] == families
            and result["audit_coverage"] == coverage
            and all(result[k] == v for k, v in counts.items()), "consumer disagreement")
    guard()
    done = dict(report, exported_manifest=snapshot, receipt=receipt_pin, withdrawal_epoch=epoch)
    admission.sealed(root, "complete.json", admission.frame(done))
    return done
