"""Internal release policy. A compatible label alone never grants permission."""

import re
from ..common import digest

POLICY = "track-e/rights-v1"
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


def verify(record, expected_artifact, use):
    """Verify a complete content-addressed graph after authenticating the sidecar.

    Upstream decisions and completeness require independent review. This routine
    rejects broken links, unsupported roles, implicit grants and restricted parents.
    """
    if (
        record.get("schema") != POLICY
        or record.get("artifact_sha256") != expected_artifact
    ):
        raise ValueError("wrong rights binding")
    nodes = record["nodes"]
    seen = set()

    def visit(key):
        if key in seen:
            return
        node = nodes.get(key)
        if not node or digest(node) != key:
            raise ValueError("unresolved parent")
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
