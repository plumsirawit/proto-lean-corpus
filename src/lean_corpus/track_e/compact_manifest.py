"""Validate private digest-only export manifests before any transport."""

import re


SCREEN_KEYS = {
    "schema", "batch_id", "kind", "producer_commit", "source_revisions",
    "staging_sha256", "projection_sha256", "files", "roles",
    "distinct_structural", "screening_only", "training_authorization", "uses",
}
EVIDENCE_KEYS = {
    "schema", "batch_id", "cohorts", "uses", "training_authorization", "files",
}
FILE_KEYS = {"path", "bytes", "sha256", "uncompressed_bytes", "uncompressed_sha256"}


def validate(manifest):
    """Fail closed on missing, misspelled or unexpected authorization fields."""
    schema = manifest.get("schema")
    if schema == "zahedi-screen/2":
        expected = SCREEN_KEYS
        file_keys = FILE_KEYS | {"rows"}
        if manifest.get("kind") != "digest_only" or manifest.get("screening_only") is not True:
            raise ValueError("not a screening-only manifest")
    elif schema == "track-e/evidence-1":
        expected = EVIDENCE_KEYS
        file_keys = FILE_KEYS
    else:
        raise ValueError("unknown compact manifest schema")
    if (
        set(manifest) != expected
        or manifest["training_authorization"] is not False
        or manifest["uses"] != []
    ):
        raise ValueError("invalid compact manifest authorization or schema")
    files = manifest["files"]
    if not isinstance(files, list) or len(files) != 1:
        raise ValueError("invalid compact manifest file list")
    entry = files[0]
    if set(entry) != file_keys:
        raise ValueError("invalid compact manifest file descriptor")
    for key in ("sha256", "uncompressed_sha256"):
        if not isinstance(entry[key], str) or not re.fullmatch(r"[0-9a-f]{64}", entry[key]):
            raise ValueError("invalid file digest")
    for key in file_keys & {"bytes", "uncompressed_bytes", "rows"}:
        if type(entry[key]) is not int or entry[key] <= 0:
            raise ValueError("invalid file size or row count")


def validate_detached_source(manifest, payload):
    """Bind a detached source-only manifest to the actual immutable grant bytes."""
    import hashlib
    import json

    grant = json.loads(payload)
    fields = ("batch_id", "original_manifest", "supplement_manifest", "positive_return", "role")
    if (
        manifest.get("schema") != "track-e/source-definition-detached-manifest-1"
        or grant.get("schema") != "track-e/source-definition-detached-grant-1"
        or any(manifest.get(key) != grant.get(key) for key in fields)
        or manifest.get("role") != "source_lm"
        or grant.get("consumer_admission_required") is not True
        or any(
            obj.get("training_authorization") is not False
            or obj.get("release") is not False
            or obj.get("uses") != []
            for obj in (manifest, grant)
        )
    ):
        raise ValueError("detached source grant identity or authorization mismatch")
    records = grant.get("records")
    if (
        not isinstance(records, list)
        or not records
        or any(
            r.get("role") != "source_lm"
            or r.get("kind") != "source"
            or r.get("problem_id") is not None
            or r.get("proof_id") is not None
            or r.get("consumer_admission_required") is not True
            or r.get("uses") != []
            or not isinstance(r.get("id"), str)
            for r in records
        )
        or len({r["id"] for r in records}) != len(records)
    ):
        raise ValueError("invalid detached source-only records")
    count = len(records)
    if manifest.get("counts") != dict(source=count, statement=0, proof=0, segment=0, transition=0):
        raise ValueError("detached source count mismatch")
    if manifest.get("file") != dict(
        path="grant.json", bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest(), rows=count
    ):
        raise ValueError("detached source file descriptor mismatch")
