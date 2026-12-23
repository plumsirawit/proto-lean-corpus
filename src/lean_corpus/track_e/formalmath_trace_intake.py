"""Read-only inspection of the Programme A ordinary pre-split trace archive.

Port of the trace_intake checks in the pinned Zahedi reference. No extraction,
Lean subprocess, historical assignment, protected input or eligibility output.
The caller must authenticate the input pins and Mathlib source tree separately.
"""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import PurePosixPath
import re
import tarfile
import zlib

from .formalmath_reduction import require


MIB = 1 << 20


def _object(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def _nat(value):
    return type(value) is int and value >= 0


def _trace(compressed, path):
    stream = zlib.decompressobj(31)
    raw = stream.decompress(compressed, 32 * MIB + 1)
    require(len(raw) <= 32 * MIB and stream.eof and not stream.unused_data,
            "invalid or oversized gzip member")
    doc = json.loads(raw.decode("utf-8"), object_pairs_hook=_object)
    require(isinstance(doc, dict) and set(doc) == {"file", "n_lines", "errors", "tactics"}
            and doc["file"] == path and _nat(doc["n_lines"]) and _nat(doc["errors"])
            and isinstance(doc["tactics"], list), "trace header")
    keys = set("file decl_kind decl decl_line line col tactic goals used first".split())
    usable_length = 0
    for row in doc["tactics"]:
        require(isinstance(row, dict) and row.keys() == keys and row["file"] == path
                and all(_nat(row[k]) for k in ("decl_line", "line", "col"))
                and all(isinstance(row[k], str) for k in ("tactic", "goals"))
                and all(row[k] is None or isinstance(row[k], str) for k in ("decl", "decl_kind"))
                and isinstance(row["used"], list)
                and all(isinstance(s, str) for s in row["used"])
                and type(row["first"]) is bool, "trace action schema")
        if row["goals"].strip() and row["tactic"].strip() and len(row["tactic"]) <= 192:
            usable_length += 1
    total = len(doc["tactics"])
    return total, bool(doc["errors"]), usable_length


def _inspect(archive, register, paths, guard):
    expected = {}
    for path in paths:
        key = "traces/" + path.replace("/", "__") + ".json.gz"
        require(path.startswith("Mathlib/") and path.endswith(".lean")
                and "\\" not in path and ".." not in PurePosixPath(path).parts
                and str(PurePosixPath(path)) == path and key not in expected,
                "invalid or ambiguous source name")
        expected[key] = path
    pending = {}
    for line in register.decode("utf-8").splitlines():
        digest, sep, key = line.partition("  ")
        require(sep and re.fullmatch("[0-9a-f]{64}", digest)
                and key in expected and key not in pending, "checksum entry")
        pending[key] = digest
    require(expected and pending.keys() == expected.keys(), "checksum coverage")

    errors = actions = clean = length = 0
    with tarfile.open(fileobj=BytesIO(archive), mode="r:") as tar:
        for i, member in enumerate(tar):
            if i % 32 == 0:
                guard()
            require(member.name in pending and member.type == tarfile.REGTYPE
                    and not member.sparse and 0 < member.size <= 4 * MIB, "tar member")
            with tar.extractfile(member) as handle:
                data = handle.read()
            require(len(data) == member.size and
                    sha256(data).hexdigest() == pending.pop(member.name), "member digest")
            n, hold, bounded = _trace(data, expected[member.name])
            actions += n
            if hold:
                errors += 1
            else:
                clean += n
                length += bounded
        require(not pending and len(archive) >= tar.offset + 1024
                and not any(memoryview(archive)[tar.offset:]), "tar inventory or trailer")
    guard()
    return dict(modules=len(expected), files_with_errors=errors, raw_actions=actions,
                error_free_actions=clean, nonempty_within_limit=length)


def inspect_ordinary(archive, register, paths, *, archive_pin, register_pin, guard):
    """Use independent trace_delivery pins and all 8,743 authenticated tree paths."""
    guard()
    require(type(archive) is bytes and len(archive) == 77_240_320
            and type(register) is bytes and 0 < len(register) <= 4 * MIB
            and sha256(archive).hexdigest() == archive_pin
            and sha256(register).hexdigest() == register_pin, "transport drift")
    require(len(paths) == 8743, "tree coverage")
    counts = _inspect(archive, register, paths, guard)
    require(counts == dict(modules=8743, files_with_errors=124, raw_actions=581874,
                           error_free_actions=563330, nonempty_within_limit=542686),
            "unexpected pre-split inventory")
    return counts
