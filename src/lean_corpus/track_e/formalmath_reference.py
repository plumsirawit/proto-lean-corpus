"""Validate the offline reference build handoff and key-independent aggregates.

Inputs are pinned by the caller. No command from the delivery is executed.
Sealed bytes depend on a local key. Preserve their historical checksums, but
compare source lists and unsealed aggregate commitments across custodians.
Neither a verified package nor aggregate agreement activates a signer.
"""
from hashlib import sha256
import json
import re

from .formalmath_admission import canon, digest, pin, require
from .formalmath_handoff import _unique


def _load(raw):
    return json.loads(raw, object_pairs_hook=_unique)


def supplement(files, *, expected, manifest_pin, predecessor, predecessor_pin,
               request, batch, guard):
    guard()
    names = set(expected)
    require(names and names.isdisjoint({"manifest.json", "inventory.json"})
            and files.keys() == names | {"manifest.json", "inventory.json"},
            "supplement membership")
    require(sha256(predecessor).hexdigest() == predecessor_pin
            and sha256(files["manifest.json"]).hexdigest() == manifest_pin,
            "handoff pins")
    old, new = map(_load, (predecessor, files["manifest.json"]))
    raw = files["inventory.json"]
    require(old["schema"] == new["schema"] == "zahedi-screen-handoff-v1"
            and old["authority"] == new["authority"] == "zahedi"
            and old["scope"] == new["scope"] == "custody-handoff-procedure-only"
            and old["batch"] == new["supplements"] and new["batch"] == batch != old["batch"]
            and new["responds_to"] == request and old["returns_bound"]
            and old["returns_bound"] == new["returns_bound"]
            and type(old["issued_unix"]) is type(new["issued_unix"]) is int
            and old["issued_unix"] <= new["issued_unix"]
            and new["inventory_sha256"] == sha256(raw).hexdigest()
            and new["inventory_bytes"] == len(raw) and new["file_count"] == len(names),
            "supplement binding")
    index = _load(raw)
    require(index["schema"] == "zahedi-screen-handoff-inventory-v1"
            and index["batch"] == batch and index["supplements"] == old["batch"]
            and index["issued_unix"] == new["issued_unix"], "inventory scope")
    for entry in index["files"]:
        name = entry["path"]
        require(name in names, "repeated or foreign member")
        names.remove(name)
        require(len(files[name]) == entry["bytes"] > 0
                and sha256(files[name]).hexdigest() == entry["sha256"], "member drift")
    require(not names, "incomplete inventory")
    guard()


def check_environment(lock, *, revision, toolchain, manifest, version):
    """Check raw files from an independent checkout, including full Git pins."""
    require(re.fullmatch("[0-9a-f]{40}", revision) and revision == lock["head"]
            and toolchain == ("leanprover/lean4:v" + version + "\n").encode()
            and sha256(toolchain).hexdigest() == lock["lean_toolchain_sha256"]
            and sha256(manifest).hexdigest() == lock["lake_manifest_sha256"], "build lock")
    packages = _load(manifest)["packages"]
    names = set()
    for package in packages:
        name = package["name"]
        require(name and name not in names and package["type"] == "git"
                and re.fullmatch("[0-9a-f]{40}", package["rev"]), "dependency lock")
        names.add(name)
    require(names, "empty lock")
    return len(names)


def _identity(doc):
    receipt = doc["receipt"]
    counts, files = receipt["counts"], receipt["files"]
    require(doc["schema"] == "zahedi-aggregate-identity-v1"
            and receipt["schema"] == "answer-free-index/2"
            and receipt["scoring"] is False and receipt["student"] is False
            and type(receipt["manual_pairs"]) is int and receipt["manual_pairs"] == 0
            and files.keys() == {"modules", "positive", "surface", "types"}
            and all(map(pin, files.values())), "invalid reference receipt")
    require(receipt["pins"].keys() == {"math", "mini", "putnam"}
            and all(re.fullmatch("[0-9a-f]{40}", value) for value in receipt["pins"].values()),
            "source revisions")
    surfaces = {p + "_" + k for p in ("mini", "putnam", "math")
                for k in ("files", "signatures", "unresolved_files", "diagnostic_files")}
    require(doc["surface_counts"].keys() == surfaces
            and all(counts[p + "_files"] > 0 and counts[p + "_signatures"] > 0
                    for p in ("mini", "putnam", "math")), "surface inventory")
    require(counts["absent_modules"] == 0 and counts["loaded_modules"] == counts["math_files"]
            and counts["typed"] > 0 and all(type(x) is int and x >= 0 for x in counts.values())
            and doc["surface_counts"] == {k: v for k, v in counts.items()
                                         if k not in ("absent_modules", "loaded_modules", "typed")},
            "surface coverage")
    populations = doc["benchmark_type_rows"]
    require(populations.keys() == {"mini_native", "mini_common", "putnam_native", "putnam_common"},
            "structural coverage")
    for record in populations.values():
        require(type(record["rows"]) is type(record["distinct_names"]) is int
                and record["rows"] >= record["distinct_names"] > 0
                and pin(record["sorted_names_sha256"])
                and pin(record["sorted_row_digests_sha256"]), "structural identity")
    return dict(counts=counts, sources=receipt["pins"], rows=populations,
                modules=files["modules"], positive=files["positive"])


def compare_aggregates(expected, actual, *, expected_pin, local_pin, audited_rows, guard):
    """Require independent receipt pins. Never return raw rows or differences."""
    guard()
    require(digest(expected) == expected_pin and digest(actual) == local_pin,
            "reference pins")
    type_counts(expected, audited_rows=audited_rows)
    require(canon(_identity(expected)) == canon(_identity(actual)), "reference drift")
    guard()


def type_counts(identity, *, audited_rows):
    """Fail on any unaccounted row, even if distinct-name counts agree."""
    rows = _identity(identity)["rows"]
    count = sum(record["rows"] for record in rows.values())
    require(type(audited_rows) is int and audited_rows == count, "type audit coverage")
    return count


def split_type_stream(lines, *, expected_modules, guard):
    """Read one complete Lean type stream inside the custodian.

    The last numeric record reports declaration, loaded and requested
    module counts. Never count it as a declaration or silently drop a
    malformed record. Keep repeated declaration names for comparison.
    """
    guard()
    require(type(expected_modules) is int and expected_modules > 0, "module count")
    rows = []
    complete = False
    for i, raw in enumerate(lines):
        if i % 128 == 0:
            guard()
        require(not complete, "trailing data")
        item = _load(raw)
        require(type(item) is list and item, "type record")
        if type(item[0]) is int:
            require(rows and all(type(x) is int for x in item)
                    and item == [len(rows), expected_modules, expected_modules],
                    "type summary")
            complete = True
            continue
        require(len(item) == 2 and isinstance(item[0], str) and item[0]
                and type(item[1]) is list and len(item[1]) == 2
                and type(item[1][0]) is int and item[1][0] >= 0
                and type(item[1][1]) is list and item[1][1], "type shape")
        rows.append(item)
    require(complete, "missing type summary")
    guard()
    return rows
