"""Separate, finite attestations over immutable candidate decisions.

The caller owns authenticated originals, trusted key selection, producer
review, a protected append-only acceptance log, STOPs and atomic adoption.
No supplied response can choose its own key, original, review or predecessor.
"""
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from .formalmath_admission import digest, frame, pin, require
from .formalmath_custody import checksum, parse
from .formalmath_withdrawals import epoch, SCHEMA as STATUS, RANK

NAMESPACE = "formalmath-validity-v1"
SCOPE = "candidate-screening-only"
ORIGINAL = {"zahedi": "formalmath-screen-v1", "euler-formalmath": "formalmath-euler-screen-v1"}


def request(manifest, old, new, *, authority, key, review, previous=None, limit):
    """Rebuild from verified local inputs only. Previous is the validated tip."""
    require(authority in ORIGINAL and manifest["authority"] == authority
            and manifest["schema"] == ORIGINAL[authority] and manifest["scope"] == SCOPE
            and manifest["coverage"] == manifest["audit"] == "complete"
            and re.fullmatch(rb"ssh-ed25519 [A-Za-z0-9+/]{68}", key), "custody")
    origin = checksum(frame(manifest))
    prev = manifest if previous is None else previous
    require(all(pin(v) for v in (review, manifest["sha256"], manifest["subset"],
                                  manifest["request"], manifest["policy"], manifest["staging"])),
            "unbound decision")
    require(all(doc["schema"] == STATUS and pin(doc["registry"]) and doc["epoch"] == epoch(doc)
                and all(doc[k] == manifest[k] for k in ("request", "staging", "policy"))
                and set(doc) == set("schema policy request staging generation registry issued expires statuses epoch".split())
                for doc in (old, new)), "producer scope")
    require(old["statuses"] and old["statuses"] == new["statuses"]
            and all(pin(h) and v in RANK for h, v in old["statuses"].items())
            and old["registry"] != new["registry"], "changed population or review")
    require(all(type(v) is int for v in (old["issued"], old["expires"], new["issued"],
                new["expires"], old["generation"], new["generation"], prev["issued"],
                prev["expires"], limit)) and new["generation"] == old["generation"] + 1
            and old["generation"] >= 2 and 0 <= old["issued"] <= prev["issued"]
            < new["issued"] < prev["expires"] <= old["expires"] < new["expires"]
            <= min(limit, prev["expires"] + 86400), "renewal term")
    if previous is None:
        require(old["epoch"] == manifest["epoch"] and (authority == "zahedi"
                or manifest["generation"] == old["generation"]), "original epoch")
    else:
        require(previous["manifest"] == origin and previous["new_status"] == checksum(frame(old))
                and previous["new_epoch"] == old["epoch"] and previous["review"] != review
                and previous["generation"] == old["generation"]
                and previous["key"] == checksum(key), "predecessor mismatch")
    return dict(schema=NAMESPACE, scope=SCOPE, authority=authority, key=checksum(key),
                manifest=origin, decisions=manifest["sha256"], request=manifest["request"],
                staging=manifest["staging"], policy=manifest["policy"], subset=manifest["subset"],
                audit="complete", coverage="complete", population=digest(sorted(old["statuses"])),
                dispositions=digest(old["statuses"]), previous=checksum(frame(prev)),
                predecessor_expires=prev["expires"], old_status=checksum(frame(old)),
                new_status=checksum(frame(new)), old_epoch=old["epoch"], new_epoch=new["epoch"],
                generation=new["generation"], reviewed=new["issued"], expires=new["expires"],
                review=review)


def authenticate(raw, signature, *, expected, key, now, work):
    """At first verification use actual time. Replay only at pinned receipt time."""
    require(0 < len(raw) <= 8192 and 0 < len(signature) <= 8192
            and expected["schema"] == NAMESPACE and expected["authority"] in ORIGINAL
            and expected["scope"] == SCOPE and checksum(key) == expected["key"]
            and re.fullmatch(rb"ssh-ed25519 [A-Za-z0-9+/]{68}", key), "validity credentials")
    obj = parse(raw, " ".join(expected) + " issued effective")
    t = obj["issued"]
    require(type(t) is type(now) is int and frame(dict(expected, issued=t, effective=t)) == raw
            and expected["reviewed"] <= t <= now < expected["predecessor_expires"]
            < expected["expires"], "invalid validity interval or binding")
    with TemporaryDirectory(dir=work) as tmp:
        keys, sig = Path(tmp) / "keys", Path(tmp) / "signature"
        name = expected["authority"]
        keys.write_bytes(name.encode("ascii") + b" " + key + b"\n")
        sig.write_bytes(signature)
        result = subprocess.run(
            ["/usr/bin/ssh-keygen", "-Y", "verify", "-I", name, "-n", NAMESPACE,
             "-f", str(keys), "-s", str(sig)], input=raw, capture_output=True,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, timeout=10)
        require(result.returncode == 0, "validity signature")
    return obj


def chain(manifest, initial, links, *, authority, key, limit, tip, now, work, guard):
    """Verify immutable links at recorded acceptance, then require current validity.

    Links are (producer status, independent review digest, signed bytes, signature,
    accepted second) from the pinned log. Original verification remains mandatory
    outside this function, using the original authenticated interval.
    """
    guard()
    prev, old, accepted = None, initial, manifest["issued"]
    require(type(now) is int and pin(tip) and links, "missing chain")
    for new, review, raw, sig, seen in links:
        guard()
        expected = request(manifest, old, new, authority=authority, key=key,
                           review=review, previous=prev, limit=limit)
        require(type(seen) is int and accepted <= new["issued"] <= seen <= now,
                "receipt chronology")
        prev = authenticate(raw, sig, expected=expected, key=key, now=seen, work=work)
        old, accepted = new, seen
    guard()
    require(checksum(frame(prev)) == tip and now < prev["expires"], "stale or forked tip")
    return prev
