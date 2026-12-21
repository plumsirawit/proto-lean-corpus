"""Internal release policy. A compatible label alone never grants permission."""

import hashlib
import re
from ..common import canonical, digest

POLICY = "track-e/rights-v1"
# Consumer 85dc505, reports/track_d2/night/withdrawal.json, effective
# 2026-12-21T03:16:14Z. First withdrawal. Further holds below.
SEED29 = frozenset(
    [
        "be7b07d16de527043e6392b1fcc5cbd94605cfd6edfa38fdfef4f1a848c90b50",
        "a3682b8ada564f1d06693863e9c71a6413b6b77eb6edf165fc2dd18fa350c3b4",
        "7ebc823efc4c024e34eecd347617f6b858c66f8d302398d98bed3a4b47ac55c0",
        "97dcd5ce6d265a68f504d5bbe4f2d08ad903f462be77d17016779840fc04267d",
        "fa13d75adb2d746440ee826c9286764e9b2859aec16a58a2aec0ee1b22f4a8b3",
        "fe6a7b2c68cd6b88f8881a202a69dbe529c44c5174d9901dbb9a6629fb9d0641",
        "eb22899462b22a658c83e8e2da177cf45fe8acb54c710b953ca92b39be8c78ee",
        "7cd2bf13949d04171388d246d1a7c6aaccdf014015eccde9184655416587f2b8",
        "d01d0172b985e813a6a7eb0dcf1935f675a551563f87d702e93a634510e3314b",
        "7e99f0a4a6fc5d82359d53152c32e5f666dbd184aefcc35ce2a30ffade108b4f",
        "3ca36396917e864de1cda8ce65e8b6cacb115eca9ec233aae9743e999d42b761",
        "e4ad0961024a6677702463be5b0b7f9ae004a1629c44de539bee7d9cf7a51c18",
        "100e3b4078009ce96cf7bcf785898b2b6c8c87e53b1a6b8689bf00a831a037a0",
        "2b8b1df9676148a7b413256323441a44fe8a72dbdae8cd36c80c92722b858899",
        "40a3a3a66c58f3d1837e72b3cbcbc07ade73f08a000bc3591bed5460be572eb6",
    ]
)
# Consumer 15b185e, reports/track_d2/night/history_hold.json, effective
# 2026-12-21T04:18:02Z. Historical disposition.
V3 = frozenset(
    [
        "53226cef83b5fc97a65fbc7dd96301ea49c669339d9a25071096b1b2387356d3",
        "2ff3bb1e5a0d01bf1e959f6e7863826bd0f6f9063d6a994bfb14b21cd97e28aa",
        "243795e91180fcefa382da91968bedd2018998efecdcb29faa9ae515a72568dd",
        "4ee45a30553171191db8581dbf3237359f64bb9babd8b50cd33c3ed402992261",
        "03abf138e7637f28f6b03412239efef4ad88ca4091763537be9c143def0b97fe",
        "05ce03a43f2abed3a6bd6b3fb0c8e712bcea0b0c171a41baade5f11b1d65dccc",
        "abd0e6c1db4e9dfdfff2a7f374a1279caae5f6c77994334cedcce0f393984b52",
        "37d10eb11b2344bd40a7fff6a712dd449ea0ad9959f20e92af01e1ef6ef8a26c",
        "26ae098fdc39459754ca71829177ba5755db6fd3021c0a6c792e8b2c42b66e32",
    ]
)
# Producer hold on the original manifest and detached rights receipt per
# integration d2d38c2. Preserve both original receipts.
PILOT = frozenset(
    [
        "d686d10f47741e2db36015b70af31f8c4a029e02a1bb4def8d9e7761e1560b56",
        "e1dd129810f63df8a6105d6cd297fb9874b0de9d5a5f20abfed90790cb499952",
    ]
)
PILOT_MANIFEST = "d686d10f47741e2db36015b70af31f8c4a029e02a1bb4def8d9e7761e1560b56"
PILOT_SIDECAR = "e1dd129810f63df8a6105d6cd297fb9874b0de9d5a5f20abfed90790cb499952"
HISTORICAL_WITHDRAWALS = SEED29 | V3 | PILOT
# D2 7206df1 restored internal data rights. Only D2 authenticates its own
# artifact roles. A producer sidecar may not relabel these as new sources.
CONSUMER_MANAGED = SEED29 | V3
ACTIVE_ORIGIN_HOLDS = frozenset()
RESERVED_BATCHES = frozenset({"e-logic-20261221-01"})


def require_new_id(batch):
    if batch in RESERVED_BATCHES:
        raise ValueError("immutable batch identifier")


def restored(record, artifact, use):
    # One raw offer, exact canonical graph including the final newline on disk.
    # No tokenizer projections, descendant uses or override of a later veto.
    return (
        artifact == PILOT_MANIFEST
        and use == "proof_supervision"
        and hashlib.sha256((canonical(record) + "\n").encode()).hexdigest()
        == PILOT_SIDECAR
    )


GREEN = {
    "MIT",
    "Apache-2.0",
    "BSD-2-Clause",
    "BSD-3-Clause",
    "0BSD",
    "CC0-1.0",
    "verified-public-domain",
    "compatible-permission",
    *(f"CC-BY-{v}" for v in ("1.0", "2.0", "2.5", "3.0", "4.0")),
}
REQUIRED = {
    "source": set(),
    "supervision": {"source"},
    "batch": {"supervision"},
    "tokenizer": {"fit_data"},
    "checkpoint": {"training_data", "tokenizer"},
    "teacher": set(),
    "fit_data": {"source"},
    "training_data": {"batch"},
}


def classify(license_id, *, objection=False, unauthorized=False):
    if (
        objection
        or unauthorized
        or not license_id
        or license_id in ("NONE", "NOASSERTION")
        or re.search(r"(^|-)(NC|ND)(-|$)", license_id)
    ):
        return "RED"
    return "GREEN" if license_id in GREEN else "YELLOW"


def verify(record, expected_artifact, use, *, additional_holds=()):
    """Verify a complete content-addressed graph after authenticating the sidecar.

    Upstream decisions and completeness require independent review. This routine
    rejects broken links, unsupported roles, implicit grants and restricted parents.
    """
    if (
        record.get("schema") != POLICY
        or record.get("artifact_sha256") != expected_artifact
    ):
        raise ValueError("wrong rights binding")
    holds = frozenset(additional_holds)
    blocked = PILOT | ACTIVE_ORIGIN_HOLDS
    if restored(record, expected_artifact, use) and not holds.intersection(PILOT):
        blocked = blocked - PILOT
    blocked = blocked.union(holds)
    if expected_artifact in blocked:
        raise ValueError("withdrawn artifact")
    if expected_artifact in CONSUMER_MANAGED:
        raise ValueError("consumer lineage requires D2 review")
    nodes = record["nodes"]
    seen = set()

    def visit(key):
        if key in seen:
            return
        node = nodes.get(key)
        if not node or digest(node) != key:
            raise ValueError("unresolved parent")
        if key in blocked or node.get("sha256") in blocked:
            raise ValueError("withdrawn ancestry")
        if key in CONSUMER_MANAGED or node.get("sha256") in CONSUMER_MANAGED:
            raise ValueError("consumer lineage requires D2 review")
        role = node["role"]
        if (
            role not in REQUIRED
            or node.get("review") != "GREEN"
            or classify(
                node.get("license"),
                objection=node.get("objections", True),
                unauthorized=node.get("unauthorized", True),
            )
            != "GREEN"
            or node.get("objections") is not False
            or node.get("unauthorized") is not False
            or not isinstance(node.get("uses"), list)
            or use not in node["uses"]
            or not re.fullmatch("[0-9a-f]{64}", node["sha256"])
            or not node["evidence"]
        ):
            raise ValueError("unapproved ancestry")
        if role == "teacher" and (
            not isinstance(node["evidence"], dict)
            or not re.fullmatch(
                "[0-9a-f]{64}", str(node["evidence"].get("terms_sha256"))
            )
            or not all(
                node["evidence"].get(key)
                for key in ("identity", "revision", "terms_sha256", "output_review")
            )
        ):
            raise ValueError("teacher evidence required")
        parents = node["parents"]
        for parent in parents:
            visit(parent)
        roles = {nodes[p]["role"] for p in parents}
        if not REQUIRED[role] <= roles:
            raise ValueError("missing lineage")
        if role == "checkpoint":
            if node["initialization"] == "random":
                if "checkpoint" in roles:
                    raise ValueError("unexpected parent")
            elif node["initialization"] != "resume" or "checkpoint" not in roles:
                raise ValueError("checkpoint parent required")
        if role == "supervision":
            if node["method"] == "model":
                if "teacher" not in roles:
                    raise ValueError("teacher required")
            elif node["method"] not in ("symbolic", "original"):
                raise ValueError("unknown supervision")
        seen.add(key)

    visit(record["root"])
    root = nodes[record["root"]]
    if (
        root["role"] not in ("batch", "checkpoint", "tokenizer")
        or root["sha256"] != expected_artifact
        or seen != set(nodes)
    ):
        raise ValueError("incomplete binding")
