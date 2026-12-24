"""Turn a verified local projection into a pending, reader-bound screening request.

The caller pins the local inputs independently, rechecks their ancestry and
supplies a newly sealed delivery manifest. No withdrawal status is issued.
"""

from .formalmath_admission import PENDING, digest, pin, reconcile, require
from .formalmath_custody import index_request
from .formalmath_screen_request import bind_local


def prepare(rows, ledger, draft, coverage, *, ledger_pin, reader, reader_pin,
            manifest_pin, guard):
    guard()
    require(pin(ledger_pin) and digest(ledger) == ledger_pin and pin(reader_pin)
            and reader.CONTRACT_VERSION_V2 == "0.2-draft", "reader or ledger")
    require(set(ledger) == {"policy", "target", "inventory", "snapshot", "recipe", "decisions"}
            and draft["snapshot"] == coverage["selection"] == ledger["snapshot"]
            and draft["stage"] == coverage["staging"] and not draft["uses"]
            and draft["profile"] == "zahedi-screen/2", "not a pending draft")
    require(coverage["request"] == digest(["draft only", draft])
            and pin(manifest_pin) and manifest_pin != coverage["request"], "delivery manifest")
    units = index_request(coverage, ledger)
    require(draft["members"] == len(units) and draft["pairs"] == len(rows)
            and draft["families"] == len({u["local_family"] for u in units.values()}),
            "wrong draft denominator")
    stages, _, ready = reconcile(rows, ledger, ledger_pin, guard)
    require(not ready, "prior admission")
    for key, d in ledger["decisions"].items():
        require("split" not in d and d["audit"] == "pending"
                and stages[key]["blind"] == stages[key]["withdrawal"] == PENDING
                and stages[key]["split"] == "awaiting_computation"
                and all(stages[key][role] == "passed" for role in
                        ("verification", "trace", "source", "dependencies", "family",
                         "formal_surface", "length")), "unexpected upstream decision")
        require(d["origins"] and d["chronology"] == [
            {"target_family_match": "unresolved", "source_date_status": o["source_date_status"]}
            for o in d["origins"]]
            and all(o["target_family_match"] == "unresolved" for o in d["origins"]),
            "prior disposition")
    bound = bind_local(units, draft["stage"], ledger, manifest_pin=manifest_pin)
    recipe = digest(["pending-reader-v2", ledger_pin, digest(coverage),
                     digest(bound), reader_pin, reader.CONTRACT_VERSION_V2])
    guard()
    return dict(ledger, reader_contract=reader.CONTRACT_VERSION_V2, recipe=recipe), bound
