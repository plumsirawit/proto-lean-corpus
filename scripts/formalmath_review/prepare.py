#!/usr/bin/env python3
"""Materialize only the private source blobs named by pinned evidence bindings."""

import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import zipfile

from review import (
    SHA256,
    load_json,
    pin_file,
    require,
    safe_path,
    write_json,
)


def prepare(bindings_path, bindings_sha, packets, output):
    pin_file(bindings_path, bindings_sha)
    bindings = load_json(bindings_path)
    require(
        bindings["schema"] == "formalmath-private-replay-bindings-v1",
        "unsupported private binding schema",
    )
    plan = bindings["plan"]
    referenced = {
        unit[field]
        for case in plan["cases"]
        for lane in case["lanes"]
        for unit in lane["definitions"] + lane["obligations"]
        for field in ("sha256", "statement_sha256", "proof_sha256")
        if field in unit
    }
    require(set(bindings["sources"]) == referenced, "source binding coverage differs")
    require(0 < len(referenced) <= 4_000, "binding count exceeds local review ceiling")
    by_archive = defaultdict(dict)
    for sha, spec in bindings["sources"].items():
        require(bool(SHA256.fullmatch(sha)), "invalid source digest")
        archive = spec["archive"]
        member = safe_path(spec["member"]).as_posix()
        require(archive in plan["packet_sha256"], "archive has no independent pin")
        by_archive[archive][sha] = member
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    blobs = output / "blobs"
    blobs.mkdir()
    for archive, entries in by_archive.items():
        path = packets / safe_path(archive)
        pin_file(path, plan["packet_sha256"][archive])
        with zipfile.ZipFile(path) as zipped:
            names = zipped.namelist()
            require(len(set(names)) == len(names), "duplicate packet member")
            for sha, member in entries.items():
                info = zipped.getinfo(member)
                require(
                    info.file_size <= 4_000_000, "source member exceeds local bound"
                )
                data = zipped.read(info)
                require(
                    hashlib.sha256(data).hexdigest() == sha,
                    "source member hash mismatch",
                )
                with (blobs / f"{sha}.txt").open("xb") as handle:
                    handle.write(data)
    write_json(output / "plan.json", plan)
    write_json(
        output / "preparation.json",
        {
            "bindings_sha256": bindings_sha,
            "local_source_blobs": len(referenced),
            "private_packets": len(by_archive),
            "review_holds": bindings["review_holds"],
            "training": False,
            "release": False,
            "uses": [],
            "grants": 0,
        },
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bindings", type=Path)
    parser.add_argument("bindings_sha256")
    parser.add_argument("packets", type=Path)
    parser.add_argument("fresh_output", type=Path)
    args = parser.parse_args()
    prepare(args.bindings, args.bindings_sha256, args.packets, args.fresh_output)


if __name__ == "__main__":
    main()
