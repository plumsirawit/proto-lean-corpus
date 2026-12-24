"""Private train-only assignment after current, authenticated family screening.

The caller reopens the signed return against producer-side authority and the
current findings register on every attempt. No fallback to cached decisions.
Only the outer completion record after reauthentication counts as a delivery.
"""

from collections import defaultdict
from copy import deepcopy
from pathlib import Path
import time

from .formalmath_admission import digest, frame, pin, reconcile, require, sealed
from .formalmath_chronology import family_disposition
from .formalmath_v2_reload import production


def assign(rows, joined, review, review_pin, guard, *, now):
    """Bind train membership by family. Existing per-action restrictions survive."""
    guard()
    custody = joined["custody"]
    epoch = joined["withdrawal_epoch"]
    require(pin(epoch) and custody["epoch"] == epoch and pin(custody["manifest"])
            and type(now) is type(custody["expires"]) is int and 0 <= now < custody["expires"],
            "expired custody or stale epoch")
    require(pin(review_pin) and digest(review) == review_pin
            and review["scope"] == "private-train-only"
            and review["ledger"] == digest(joined) and review["epoch"] == epoch
            and pin(review["evidence"]) and type(review["material_findings"]) is int
            and review["material_findings"] == 0, "unresolved or stale findings review")
    stages, _, _ = reconcile(rows, joined, review["ledger"], guard)
    out = deepcopy(joined)
    families = defaultdict(list)
    for k, d in out["decisions"].items():
        checks = d["checks"]
        require("split" not in d and checks["split"]["status"] == "awaiting_computation",
                "existing split")
        require(checks["withdrawal"]["epoch"] == epoch and
                checks["blind"]["family"] == d["closed_family"], "family or epoch drift")
        require(d["origins"] and d["chronology"] == [
            {field: o[field] for field in ("source_date_status", "target_family_match")}
            for o in d["origins"]], "chronology drift")
        families[d["closed_family"]].append(k)
    require(type(review["held_families"]) is list and
            review["held_families"] == sorted(set(review["held_families"]))
            and set(review["held_families"]) <= families.keys(), "invalid findings scope")
    held = set(review["held_families"])
    for family, keys in families.items():
        members = [out["decisions"][k] for k in keys]
        origins = [v for d in members for v in d["chronology"]]
        if family in held or family_disposition(origins) != "continue":
            continue
        if any(d["audit"] == "discrepancy"
               or d["checks"]["blind"]["disposition"] != "continue"
               or d["checks"]["blind"]["withdrawal"] != "active" for d in members):
            continue
        if any(stages[k][role] != "passed" for k in keys
               for role in ("blind", "withdrawal", "family")):
            continue
        proof = digest(["private-train-v1", review_pin, family, sorted(keys)])
        for d in members:
            d["split"] = "train"
            d["checks"]["split"] = dict(owner="Euler", status="passed", evidence=proof)
    out["recipe"] = digest(["private-train-v1", joined["recipe"], review_pin])
    out["material_findings"] = review["material_findings"]
    reconcile(rows, out, digest(out), guard)
    return out


def export_current(open_current, destination, peer, guard, *, clock=time.time):
    """Reauthenticate before and after the pinned reader. Never issue training authority."""
    guard()
    rows, joined, review, review_pin = open_current()
    deadline = joined["custody"]["expires"]

    def check():
        guard()
        require(clock() < deadline, "expired during reload")

    ledger = assign(rows, joined, review, review_pin, check, now=int(clock()))
    root = Path(destination)
    require(not root.is_symlink(), "redirected destination")
    root.mkdir(mode=0o700, exist_ok=True)
    trusted = digest(ledger)
    report = production(rows, ledger, trusted, ledger["withdrawal_epoch"], root / "reader",
                        peer, check)
    fresh_rows, fresh, new_review, new_pin = open_current()
    again = assign(fresh_rows, fresh, new_review, new_pin, check, now=int(clock()))
    require(new_pin == review_pin and digest(again) == trusted, "review changed during reload")
    check()
    if report["admitted"]:
        sealed(root, "accepted.json", frame(dict(production=trusted, review=review_pin,
                                                 receipt=report["receipt"], report=digest(report),
                                                 training=False, release=False)))
    check()
    return report
