"""Build a public-safe source register from frozen producer and consumer metadata.

This is a catalogue and reconciliation aid. Source review commitments bind
private per-file attribution, environment, and proof records. They never serve
as a redistribution grant or an independent per-example admission decision.
"""

import hashlib
import json
import lzma
from pathlib import Path
import re

from ..common import digest, file_hash, read_json
from . import original, source_review


def hash_value(value):
    return value if isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value) else None


def source_evidence(parent, review):
    if digest(review) != parent or review.get("uses", []) != []:
        raise ValueError("source review commitment drift")
    origin = review["origin"].removeprefix("https://github.com/")
    revision = review["revision"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", origin) or not re.fullmatch(r"[a-f0-9]{40,64}", revision):
        raise ValueError("unknown upstream identity")
    files = review["files"]
    notices = {
        path: dict(source_sha256=file["sha256"], license=file["license"],
                   notice_sha256=digest(file.get("notice", "")),
                   attribution_sha256=digest(file.get("attribution")))
        for path, file in files.items()
    }
    environment = review["environment"]
    compiler = environment[0] if isinstance(environment, list) and environment else {}
    pins = {key: hash_value(compiler.get(key)) for key in ("lean", "lake", "release")} if isinstance(compiler, dict) else {}
    refs = {key: hash_value(review.get(key)) for key in (
        "root_notice_sha256", "notice_sha256", "citation", "references", "source_inventory",
        "source_manifest", "original_configuration", "derived_build_plan", "library_inventory",
        "dependency_review", "native_import_closure", "contribution_review", "source_signal_review"
    ) if hash_value(review.get(key))}
    return dict(origin="https://github.com/" + origin, revision=revision,
                root_grant_sha256=hash_value(review["license"]),
                observed_file_licenses=sorted({file["license"] for file in files.values()}),
                source_review_sha256=parent, reviewed_file_count=len(files),
                file_notice_and_attribution_commitment=digest(notices),
                environment_commitment=digest(environment),
                compiler_pins={key: v for key, v in pins.items() if v},
                dependency_notice_commitment=digest(review.get("dependency_notices")),
                provenance_receipts=refs,
                original_proof_replay=review.get("semantic_module_profile") == "approved-original-module-v1",
                teacher_status="none_reported" if review.get("teacher") is None else "review_required",
                teacher_commitment=digest(review["teacher"]) if review.get("teacher") is not None else None,
                modification_commitment=digest(review.get("modification")),
                permission_commitment=digest(review.get("permission")),
                redistribution="pending_affirmative_independent_review")


def cohort_name(batch):
    match = re.fullmatch(r"e-screen-([a-z0-9]+)-[0-9]{8}-01", batch)
    return match[1] if match else None


def registered_origins():
    """Fallback reviewed origin pins for cohorts with older projection formats."""
    result = {}
    for registry, license_id in ((original._EXTERNAL_APACHE_REVIEWS, "Apache-2.0"),
                                 (original._EXTERNAL_MIT_REVIEWS, "MIT")):
        for batch, (receipt, origin, revision, grant, _) in registry.items():
            result[cohort_name(batch)] = dict(origin="https://github.com/" + origin, revision=revision,
                                              root_grant_sha256=grant, observed_file_licenses=[license_id],
                                              source_review_sha256=receipt)
    for batches, origin, revision, grant, license_id in (
        (original._JAMES_BATCHES, source_review.JAMES_ORIGIN, source_review.JAMES_REVISION, source_review.JAMES_GRANT, "MIT"),
        (original._TAUTOLOGY_BATCHES, source_review.TAUTOLOGY_ORIGIN, source_review.TAUTOLOGY_REVISION, source_review.TAUTOLOGY_GRANT, "MIT"),
        (original._ECON_BATCHES, "matheconlib/matheconlib", "d8863a6e174d5c6d210595c9367280f187fda8bf", "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1", "Apache-2.0"),
        (original._MATHLIB_BATCHES, "leanprover-community/mathlib4", "0c200c9b54fe785fbaeea52be8f47c60245788bc", "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1", "Apache-2.0"),
    ):
        for batch in batches:
            result[cohort_name(batch)] = dict(origin="https://github.com/" + origin, revision=revision,
                                              root_grant_sha256=grant, observed_file_licenses=[license_id])
    for name, prefix in (
        ("bhptrecovery", "JAMES"),
        ("foundationclosure", "FOUNDATION"),
        ("foundationexpansiondefinitions", "FOUNDATION"),
        ("alphacentauridefinitions", "ALPHACENTAURI"),
        ("geometrydefinitionspilot", "DIFFERENTIAL"),
        ("geometrydefinitionsvolume", "DIFFERENTIAL"),
    ):
        # These are source-family pins. A consumer per-record join is still needed.
        result[name] = dict(
            origin="https://github.com/" + getattr(source_review, prefix + "_ORIGIN"),
            revision=getattr(source_review, prefix + "_REVISION"),
            root_grant_sha256=getattr(source_review, prefix + "_GRANT"),
        )
    return result


_EARLY_STAGES = {
    "607d8dc6b84e95541786b7d614f9d6bb93fb678369711cbf7d16ab9230f5a410": "init",
    "76d83ee8c701499aaaccf08f7a0e0b8d0ccd9bf88d0e89bec35abf914cee1fa0": "range",
}


def historical_rights_evidence(path):
    rights = read_json(path)
    if rights["uses"] != [] or rights["training_authorization"] or rights["release_approved"]:
        raise ValueError("unexpected historical rights state")
    by_origin = {}
    grants = rights["original_grants"]
    for origin in rights["origins"].values():
        key = (origin["origin"], origin["revision"], origin["grant"])
        if key[2] not in grants or origin["review"]["uses"] != []:
            raise ValueError("missing historical grant or file review")
        by_origin.setdefault(key, []).append(origin)
    sources = []
    for (origin, revision, grant), files in sorted(by_origin.items()):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", origin):
            raise ValueError("unknown historical upstream")
        if not isinstance(grants[grant], str) or hashlib.sha256(grants[grant].encode()).hexdigest() != grant:
            raise ValueError("historical grant bytes drift")
        sources.append(dict(
            origin="https://github.com/" + origin, revision=revision,
            root_grant_sha256=grant,
            observed_file_licenses=sorted({row["review"]["license"] for row in files}),
            file_notice_and_attribution_commitment=digest(files),
            grant_record_commitment=digest(grants[grant]),
            root_grant_bytes_verified=True,
            reviewed_origin_record_count=len(files),
            teacher_status="review_required" if any(row["teacher"] is not None for row in files) else "none_reported",
            redistribution="pending_affirmative_independent_review",
        ))
    return dict(historical_rights_sha256=file_hash(path), sources=sources,
                screening_commitment=hash_value(rights["screening_commitment"]),
                evidence_level="historical_producer_rights")


def definition_offer_evidence(directory):
    """Reconcile all source-only candidates with their exact original evidence."""
    directory = Path(directory)
    manifest = read_json(directory / "manifest.json")
    rights = read_json(directory / "rights.json")
    screening = read_json(directory / "screening.json")
    if (
        manifest["schema"] != "track-e/source-definition-pilot-1"
        or rights["schema"] != "track-e/source-definition-candidate-rights-1"
        or rights["role"] != "source_lm"
        or rights["publication"]
        or rights["screening"] != digest(screening)
    ):
        raise ValueError("unexpected source-only candidate offer")
    paths = {row["path"]: row for row in manifest["files"]}
    if set(paths) != {"rights.json", "screening.json", "evidence.json.xz"}:
        raise ValueError("unexpected source-only offer members")
    for path, entry in paths.items():
        member = directory / path
        if file_hash(member) != entry["sha256"] or member.stat().st_size != entry["bytes"]:
            raise ValueError("source-only offer member drift")
    raw = lzma.decompress((directory / "evidence.json.xz").read_bytes())
    if hashlib.sha256(raw).hexdigest() != manifest["evidence_uncompressed_sha256"]:
        raise ValueError("source-only evidence drift")
    evidence = json.loads(raw)
    if evidence["schema"] != "track-e/source-definition-evidence-1":
        raise ValueError("unexpected source-only evidence")
    for obj in (manifest, rights, screening, evidence):
        if obj["batch_id"] != manifest["batch_id"] or obj["uses"] != [] or obj["training_authorization"]:
            raise ValueError("unexpected source-only batch state")
    grants = {row["id"]: row for row in rights["records"]}
    if (
        len(grants) != len(rights["records"])
        or len(grants) != len(evidence["records"])
        or len(grants) != manifest["screening_candidates"]
        or set(grants) != {row["id"] for row in evidence["records"]}
    ):
        raise ValueError("source-only candidate membership drift")
    by_origin = {}
    for row in evidence["records"]:
        grant = grants[row["id"]]
        review = row["review"]
        source = review["source"]
        file = review["file"]
        anchor = row["source_anchor"]
        origin = source["origin"]
        if (
            grant["evidence"] != digest(row)
            or grant["source_id"] != row["source_id"]
            or grant["grant"] != source["license"]
            or grant["license"] != file["license"]
            or grant["permitted_use_after_screening"] != "source_lm"
            or not grant["consumer_admission_required"]
            or hashlib.sha256(review["license_text"].encode()).hexdigest() != grant["grant"]
            or row["path"] != anchor["path"]
            or row["path"] != file["upstream_path"]
            or anchor["revision"] != source["revision"]
            or any(obj["uses"] != [] for obj in (row, grant, review, file, source))
            or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", origin)
        ):
            raise ValueError("source-only source or grant mismatch")
        by_origin.setdefault((origin, source["revision"], grant["grant"]), []).append(row)
    sources = []
    for (origin, revision, grant), rows in sorted(by_origin.items()):
        files = {r["path"]: r["review"]["file"] for r in rows}
        if any(r["review"]["file"] != files[r["path"]] for r in rows):
            raise ValueError("ambiguous source-only file review")
        sources.append(dict(
            origin="https://github.com/" + origin, revision=revision,
            root_grant_sha256=grant, root_grant_bytes_verified=True,
            observed_file_licenses=sorted({f["license"] for f in files.values()}),
            reviewed_file_count=len(files),
            file_notice_and_attribution_commitment=digest(files),
            source_review_commitment=digest(sorted({digest(r["review"]["source"]) for r in rows})),
            environment_commitment=digest(sorted({digest(r["review"]["source"]["environment"]) for r in rows})),
            candidate_count=len(rows),
            teacher_status="review_required" if any(r["review"]["source"]["teacher"] is not None for r in rows) else "none_reported",
            redistribution="pending_affirmative_independent_review",
        ))
    return dict(
        offer_manifest_sha256=file_hash(directory / "manifest.json"),
        candidate_rights_sha256=file_hash(directory / "rights.json"),
        evidence_sha256=manifest["evidence_uncompressed_sha256"], sources=sources,
        evidence_level="exact_source_definition_offer",
    )


def build_register(supply, fallback, stages, early_stages=(), historical_rights=None, definition_offers=None):
    if supply["snapshot"] != fallback["internal"]["snapshot"] or fallback["cleared_for_redistribution"] != 0:
        raise ValueError("unexpected fallback snapshot or redistribution state")
    producer = supply["producer"]
    names = {key.removeprefix("source_") for key in producer}
    local = {}
    for p in sorted(set(map(Path, stages))):
        manifest_path = p.with_name("manifest.json")
        if not manifest_path.is_file():
            continue
        manifest = read_json(manifest_path)
        name = cohort_name(manifest.get("batch_id", ""))
        if name not in names or manifest.get("schema") != "zahedi-screen/2":
            continue
        stage = read_json(p)
        if stage.get("schema") != "track-e/private-external-sample-1" or stage.get("uses") != []:
            continue
        if manifest["staging_sha256"] != file_hash(p):
            raise ValueError("staging manifest drift")
        evidence = dict(offer_manifest_sha256=file_hash(manifest_path),
                        producer_code_commit=manifest["producer_commit"],
                        candidate_types=manifest["distinct_structural"],
                        sources=[source_evidence(parent, review) for parent, review in sorted(stage["source_reviews"].items())])
        if name in local and local[name] != evidence:
            raise ValueError("ambiguous producer cohort")
        local[name] = evidence
    early = {}
    for path in early_stages:
        commitment = file_hash(path)
        name = _EARLY_STAGES.get(commitment)
        if name:
            stage = read_json(path)
            if stage["schema"] != "track-e/private-candidate-staging-1" or stage["uses"] != []:
                raise ValueError("unexpected early staging")
            early[name] = dict(staging_sha256=commitment,
                               evidence_level="exact_historical_staging",
                               sources=[dict(source_evidence(digest(review), review),
                                             historical_review_key=parent)
                                        for parent, review in sorted(stage["source_reviews"].items())])
    historical = {name: historical_rights_evidence(path) for name, path in (historical_rights or {}).items()}
    definitions = {}
    for name, directory in (definition_offers or {}).items():
        if cohort_name(read_json(Path(directory) / "manifest.json")["batch_id"]) != name:
            raise ValueError("source-only cohort identity drift")
        definitions[name] = definition_offer_evidence(directory)
    origins = registered_origins()
    cohorts = {}
    for key, commit in sorted(producer.items()):
        name = key.removeprefix("source_")
        info = dict(producer_commit=commit, role="source_lm" if key.startswith("source_") else "proof",
                    redistribution="pending_affirmative_independent_review")
        if name in local:
            info.update(local[name], evidence_level="exact_local_candidate_offer")
        elif name in early:
            info.update(early[name])
        elif name in historical:
            info.update(historical[name])
        elif name in definitions:
            if info["role"] != "source_lm":
                raise ValueError("source-only offer cannot carry proof role")
            info.update(definitions[name])
        elif name in origins:
            info.update(sources=[origins[name]], evidence_level="pinned_registry_origin")
        else:
            info.update(sources=[], evidence_level="consumer_parent_origin_join_required")
        cohorts[key] = info
    return dict(schema="track-e/formalmath-source-register-draft-1", snapshot=supply["snapshot"],
                tokenizer=fallback["internal"]["tokenizer"], consumer_registry=fallback["internal"]["registry"],
                internal_dense_bpe=supply["dense_content"], internal_whole_proofs=fallback["internal"]["roles"]["whole"]["records"],
                redistribution_cleared_proofs=0, redistribution_cleared_dense_bpe=0,
                cohort_count=len(cohorts), fallback_parent_count=fallback["internal"]["parents"],
                historical_base=dict(origin="https://github.com/leanprover-community/mathlib4",
                                     revision="0c200c9b54fe785fbaeea52be8f47c60245788bc",
                                     role="historical_v7_internal_base", redistribution="pending_parent_and_notice_reconciliation"),
                cohorts=cohorts, release_approved=False, training_authorization=False, uses=[])
