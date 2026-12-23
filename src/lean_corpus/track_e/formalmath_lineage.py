"""Cross-check admitted internal parent metadata. Do not confer any new uses.

Call after delivery verification, with the exact consumer registry bytes, a
pinned source register and the admitted inventory's lineage. Consumer parent
pins, original candidate offers and source-review hashes are different objects.
"""

import hashlib
import json
from collections import Counter


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def match_parents(lineage, register, raw_registry):
    require(sha(raw_registry) == register["consumer_registry"], "registry drift")
    registry = json.loads(raw_registry)
    offers = registry["offers"]
    cohorts = register["cohorts"]
    parents = lineage["parents"]
    require(lineage["uses"] == [] and lineage["training"] is False
            and lineage["release"] is False, "unexpected authorization")
    require(offers.keys() == cohorts.keys() and len(offers) == register["cohort_count"],
            "cohort inventory drift")
    require(len(parents) == len(offers) + 3 and parents[0]["origin"] == "v7"
            and all(p["index"] == i for i, p in enumerate(parents))
            and [(p["origin"], p["cohort"]) for p in parents[-2:]] == [("H9", 1), ("H9", 2)],
            "unexpected parent order")
    prefix = registry["previous_parents"]
    require(1 <= prefix <= 1 + len(offers), "invalid parent prefix")
    prefix_bytes = json.dumps([p["parent_sha256"] for p in parents[:prefix]],
                              separators=(",", ":")).encode()
    require(sha(prefix_bytes) == registry["previous_prefix"], "prefix drift")

    results = Counter()
    for (label, offer), p in zip(offers.items(), parents[1:-2], strict=True):
        entry = cohorts[label]
        require(p["origin"] == "E" and p["parent_sha256"] == offer["pin"]
                and p["producer_revision"] == entry["producer_commit"], "parent drift")
        role = {"proof": "whole", "source_lm": "source"}[entry["role"]]
        require(set(p["records"]) == {role} and p["records"][role] > 0, "role drift")
        origins = entry["sources"]
        require(origins and all(v["origin"] and v["revision"] and v["root_grant_sha256"]
                                for v in origins), "missing source evidence")
        observed = {term for v in origins for term in v.get("observed_file_licenses", [])}
        declared = p["declared_license"]
        if declared is not None:
            require(not observed or observed == {declared}, "license conflict")
            results["declared"] += 1
            if not observed:
                results["registry_only"] += 1
            continue
        level = entry["evidence_level"]
        if level == "historical_producer_rights":
            require(entry["historical_rights_sha256"] and
                    all(v["root_grant_bytes_verified"] is True for v in origins),
                    "missing historical grant check")
        elif level == "exact_historical_staging":
            require(entry["staging_sha256"], "missing staging record")
        else:
            raise ValueError("no historical binding")
        require(all(v["observed_file_licenses"] and v["file_notice_and_attribution_commitment"]
                    for v in origins), "missing earlier notice evidence")
        results[level] += 1
        results["multi_origin"] += int(len(origins) > 1)
        results["missing_declaration_" + role] += p["records"][role]
    return dict(results)


def match_extensions(lineage, register, reports, views):
    """Bind the two H9 inventory deltas without reconstructing excluded rows."""
    require(len(reports) == len(views) == 2, "wrong number of extensions")
    require(sha(reports[-1]) == lineage["register_sha256"], "extension register drift")
    prior = register["snapshot"]
    result = []
    for i, (raw, view, parent) in enumerate(zip(reports, views, lineage["parents"][-2:],
                                                strict=True)):
        report = json.loads(raw)
        require(report["base"] == prior and report["tokenizer"] == register["tokenizer"]
                and report["role_files"] == view["files"], "extension mismatch")
        require(report["release"] is False and report["training"] is False,
                "unexpected extension permission")
        if i:
            require(report["predecessor"] == sha(reports[i - 1]), "predecessor drift")
        submitted = view["counts"]["ready_for_dedup"]
        delta = report["delta"]
        n = parent["records"]["whole"]
        require(0 < n <= submitted and parent["origin"] == "H9" and parent["cohort"] == i + 1
                and all(parent["records"][role] == delta[role]["records"] == n
                        and delta[role]["duplicates"] == submitted - n
                        for role in ("whole", "source")), "extension counts drift")
        result.append(dict(retained=n, duplicates=submitted - n))
        prior = report["snapshot"]
    require(prior == lineage["summary"]["snapshot"]
            and report["counts"] == lineage["summary"]["counts"], "inventory drift")
    return result
