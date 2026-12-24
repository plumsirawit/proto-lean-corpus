"""Compare two independently signed returns without granting production authority.

The trusted caller freezes the challenge and both public keys out of band.
The reference is opened using the existing Zahedi verifier. A shadow response
cannot populate an admission ledger or replace the live signing authority.
"""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from . import formalmath_custody as original
from .formalmath_admission import digest, pin, require

AUTHORITY = "euler-isolated"
NAMESPACE = "formalmath-euler-comparison-v1"


def revision(policy):
    require(pin(policy), "missing reference policy")
    return digest([NAMESPACE, AUTHORITY, policy])


def _verify(raw, signature, public, work):
    require(re.fullmatch(rb"ssh-ed25519 [A-Za-z0-9+/]{68}", public)
            and 0 < len(signature) <= 8192, "invalid comparison credentials")
    with TemporaryDirectory(dir=work) as tmp:
        key, sig = Path(tmp)/"allowed", Path(tmp)/"signature"
        key.write_bytes(AUTHORITY.encode() + b" " + public + b"\n")
        sig.write_bytes(signature)
        result = subprocess.run(
            ["/usr/bin/ssh-keygen", "-Y", "verify", "-f", str(key), "-I", AUTHORITY,
             "-n", NAMESPACE, "-s", str(sig)], input=raw, capture_output=True,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, timeout=10)
        require(result.returncode == 0, "comparison signature")


def compare(rows, ledger, coverage, reference, challenge, challenge_pin,
            public, manifest, manifest_pin, signature, decisions, *, refresh):
    """Require identical families, members, dispositions, holds and subset.

    refresh() returns the currently authorized challenge digest and UTC time,
    failing closed on objections, invalid ancestry, expiry or key revocation.
    A new comparison needs a new challenge. Reopening it yields no new credit.
    """
    def current():
        reference["guard"]()
        active, now = refresh()
        require(pin(active) and active == challenge_pin == digest(challenge)
                and type(now) is int, "comparison superseded")
        return now

    now = current()
    original.ingest(rows, ledger, coverage, **dict(reference, now=now))
    ref = original.parse(reference["manifest"], "schema authority scope request staging "
                         "policy issued expires epoch coverage audit bytes sha256 subset")
    require(type(challenge["generation"]) is int and challenge["generation"] > 0
            and pin(challenge["nonce"]) and public != reference["authority_key"]
            and challenge == dict(request=coverage["request"], staging=coverage["staging"],
                                  coverage=digest(coverage), reference=reference["manifest_pin"],
                                  authority=AUTHORITY, key=original.checksum(public),
                                  source_key=original.checksum(reference["authority_key"]),
                                  policy=revision(ref["policy"]), epoch=ref["epoch"],
                                  generation=challenge["generation"], nonce=challenge["nonce"]),
            "unbound comparison")
    require(0 < len(manifest) <= 8192 and original.checksum(manifest) == manifest_pin,
            "comparison manifest pin")
    _verify(manifest, signature, public, reference["work"])
    out = original.parse(manifest, "schema authority scope request staging policy issued expires "
                         "epoch coverage audit bytes sha256 subset generation challenge")
    require(out["schema"] == NAMESPACE and out["authority"] == AUTHORITY
            and out["scope"] == "comparison-only" and out["challenge"] == challenge_pin
            and out["policy"] == challenge["policy"]
            and type(out["generation"]) is int and out["generation"] == challenge["generation"]
            and all(out[k] == ref[k] for k in
                    ("request", "staging", "epoch", "coverage", "audit", "subset")),
            "comparison scope or audit")
    require(type(out["issued"]) is type(out["expires"]) is int
            and ref["issued"] <= out["issued"] <= now < out["expires"] <= ref["expires"],
            "comparison validity")
    require(type(out["bytes"]) is int and 0 < len(decisions) == out["bytes"]
            <= 1024 * len(coverage["units"]) and out["sha256"] == original.checksum(decisions),
            "comparison data")

    def canonical(data):
        groups = []
        for line in data.splitlines(keepends=True):
            group = original.parse(line, "family members disposition withdrawal")
            require(type(group["members"]) is list, "invalid comparison members")
            group["members"].sort(key=lambda member: member["handle"])
            groups.append(digest(group))
        return sorted(groups)

    groups = canonical(decisions)
    require(groups == canonical(reference["data"]), "comparison disagreement")
    require(now <= current() < out["expires"], "comparison expired")
    return dict(families=len(groups), members=len(coverage["units"]), admitted=0)
