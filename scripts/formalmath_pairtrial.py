"""Paired verification experiment. Never issue corpus credit or authorize a switch."""
from base64 import b64decode, b64encode
from hashlib import sha256
from math import isfinite
import zlib

ORDER = ("R1", "AB1", "AB2", "R2")
MAX_OUTPUT = 16 * 1024 * 1024


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def hash_bytes(data):
    return sha256(data).hexdigest()


def pack(raw):
    require(len(raw) <= MAX_OUTPUT, "oversize process output")
    return dict(pin=hash_bytes(raw), packed=b64encode(zlib.compress(raw)).decode("ascii"))


def unpack(item):
    payload = b64decode(item["packed"], validate=True)
    stream = zlib.decompressobj()
    result = stream.decompress(payload, MAX_OUTPUT + 1)
    require(len(result) <= MAX_OUTPUT and stream.eof and not stream.unused_data
            and not stream.unconsumed_tail and hash_bytes(result) == item["pin"],
            "invalid or altered compressed output")
    return result


def outcome(checker, binding, frame, receipt):
    """Validate the actual packed data, even on the second independent read."""
    require(hash_bytes(frame) == receipt["frame"]
            and hash_bytes(checker.compact(binding)) == receipt["binding"],
            "case drift")
    out, err = unpack(receipt["out"]), unpack(receipt["err"])
    require(0 <= receipt["seconds"] <= 55, "case time limit")
    status, strict = "match", None
    if receipt["exit"] != 0:
        require(receipt["exit"] > 0 and not out and b"unreviewed metadata" in err,
                "unexpected process failure")
        status = "metadata"
    else:
        require(not err, "unexpected diagnostics")
        if checker.parse(out)[0] == "parse":
            status = "parse_hold"
        else:
            strict = checker.check(binding, frame, out)
            require(type(strict) is bool, "incomplete native check")
    return (receipt["binding"], receipt["frame"], status, strict, hash_bytes(out))


def compare(arms, shared_cpu, shared_wall):
    """Apply both 1.5x tests with an explicit symmetric common cost per arm.

    Any estimated shared cost makes these ratios estimates. The caller must
    separately check full path coverage, independent validation and authority.
    """
    require(tuple(arms) == ORDER, "missing or reordered arms")
    require(all(isfinite(x) and x >= 0 for x in (shared_cpu, shared_wall)), "common cost")
    for arm in arms.values():
        require(arm["fresh"] is True and arm["oracle"] == arms["R1"]["oracle"]
                and arm["verified"] == arms["R1"]["verified"] > 0
                and all(isfinite(arm[k]) and arm[k] > 0 for k in ("cpu", "wall")),
                "invalid or incomparable arm")
    ratios = []
    for n in ("1", "2"):
        a, b = arms["R"+n], arms["AB"+n]
        cpu = (a["cpu"] + shared_cpu) / (b["cpu"] + shared_cpu)
        wall = (a["wall"] + shared_wall) / (b["wall"] + shared_wall)
        ratios.append(dict(cpu=cpu, wall=wall, threshold=min(cpu, wall) >= 1 and max(cpu, wall) >= 1.5))
    return ratios
