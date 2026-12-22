"""Quarantined, prefix-exact candidate census for the pinned Batteries pilot.

The lexical pass only proposes boundaries. No student output, exclusion grant
or claims of semantic novelty. Cold Lean processes inspect both names.
"""

import argparse
from collections import Counter
import concurrent.futures
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

from ..common import digest, file_hash, read_json, write_json
from . import cold
from .fixture import PINS, sha
from .logic import AXIOMS

REV = "e8e5cbcdeaa844fd93d3b5cab6b64b05f16d633b"
GRANT = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
MODULES = """List.Count List.Interleave List.Lemmas List.Pairwise List.Perm List.Scan
Vector.Lemmas Fin.Coding Fin.Fold Fin.Lemmas Array.Lemmas Array.Pairwise Array.Scan
Nat.Bisect Nat.Digits Nat.Lemmas""".split()
SIGNALS = re.compile(
    r"based on|derived from|\bported from\b|\bport of\b|copied|adapted from|licen[sc]e:|from mathlib|\b(?:GPL|MIT|non[- ]?commercial|no[-_ ]?(?:ai|ml|training)|do not use|opt[- ]?out|prohibit\w*|forbid\w*|not (?:for|permitted|authorized|allowed)|all training rights reserved)\b|miniF2F|putnam|proofnet",
    re.I,
)
START = re.compile(
    r"^(?:@\[[^\n]*?\] +)?(?:public +)?(?P<keyword>theorem) +(?P<name>[A-Za-z_][\w'?!]*)\s", re.M
)
PROOF_START = re.compile(START.pattern.replace("(?P<keyword>theorem)", "(?P<keyword>theorem|lemma)"), re.M)
UNSAFE = re.compile(
    r'--|/-|-/|["`«»#]|\b(?:axiom|sorry|admit|sorryAx|native_decide|run_tac|unsafe|set_option|elab|macro|where|termination_by)\b'
)
PROBE = """
#print axioms NAME
set_option format.width 1000000
set_option pp.all true in
#check @NAME
"""


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def paths(project):
    return {
        m: project / "Batteries/Data" / (m.replace(".", "/") + ".lean") for m in MODULES
    }


def pin(project, tools, lib):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(project), *args]).strip()

    require(
        git("rev-parse", "HEAD").decode() == REV
        and not git("diff", "--name-only", "HEAD"),
        "source drift",
    )
    require(
        file_hash(project / "LICENSE") == GRANT and not (project / "NOTICE").exists(),
        "grant drift",
    )
    require(
        (project / "lean-toolchain").read_text().strip() == PINS["lean"]
        and file_hash(tools / "bin/lean") == PINS["lean_sha256"],
        "toolchain drift",
    )
    require(
        read_json(project / "lake-manifest.json")["packages"] == [],
        "unreviewed dependency",
    )
    hashes = {}
    for name, path in paths(project).items():
        require(
            not path.is_symlink() and path.resolve().is_relative_to(project.resolve()),
            "unsafe source",
        )
        rel = str(path.relative_to(project))
        require(
            git("rev-parse", "HEAD:" + rel) == git("hash-object", rel), "blob mismatch"
        )
        require((lib / rel).with_suffix(".olean").is_file(), "unbuilt dependency")
        hashes[name] = file_hash(path)
    compiled = {}
    for path in lib.rglob("*"):
        require(not path.is_symlink(), "linked binary")
        if path.is_file():
            compiled[str(path.relative_to(lib))] = file_hash(path)
    return dict(
        revision=REV,
        grant=GRANT,
        toolchain=PINS,
        source=hashes,
        compiler=digest(compiled),
        runner=file_hash(Path(cold.__file__)),
        implementation=file_hash(Path(__file__)),
        lock=file_hash(project / "lake-manifest.json"),
    )


def screen(text):
    notice, sep, _ = text.partition("-/")
    if not (
        text.startswith("/-")
        and sep
        and "Apache 2.0 license as described in the file LICENSE" in notice
        and text.count("Copyright") == 1
        and "Authors:" in notice
    ):
        return "missing_or_ambiguous_notice"
    if SIGNALS.search(text):
        return "origin_review"
    if re.search(r"(?m)^\s*(?:#eval|run_cmd|axiom |unsafe |initialize )", text):
        return "active_command"
    return "permissive_candidate"


def proposals(text, module, pattern=START):
    for match in pattern.finditer(text):
        end = re.search(r"\n(?=\S)", text[match.end() - 1 :])
        stop = match.end() - 1 + end.start() if end else len(text)
        decl = text[match.start() : stop].rstrip()
        name = match["name"]
        if (
            decl.count(":=") != 1
            or UNSAFE.search(decl)
            or len(decl) > 4096
            or re.search(
                r"(?<!\w)" + re.escape(name) + r"(?!\w)",
                decl[match.end("name") - match.start() :],
            )
        ):
            continue
        header, body = decl.split(":=")
        if not body.strip() or not header.strip():
            continue
        prefix = text[: match.start()]
        off = len(prefix.encode())
        yield dict(
            module=module,
            name=name,
            start=off,
            stop=off + len(decl.encode()),
            declaration=sha(decl),
            prefix=sha(prefix),
            name_offset=match.start("name") - match.start(),
            header=sha(header),
            body=sha(body),
            body_bytes=len(body.encode()),
            source_bytes=len(decl.encode()),
        )


def inventory(project):
    by_file = {}
    files = {}
    for module, path in paths(project).items():
        raw = path.read_bytes()
        text = raw.decode()
        status = screen(text)
        files[module] = dict(
            path=str(path.relative_to(project)),
            sha256=hashlib.sha256(raw).hexdigest(),
            notice=text.partition("-/")[0] + "-/",
            review=status,
            ai_permission="not_established",
            uses=[],
            markers=len(START.findall(text)),
        )
        if status == "permissive_candidate":
            by_file[module] = sorted(proposals(text, module), key=digest)
    # Cover modules first. Long files should not dominate the pilot.
    rows = [
        rs[i]
        for i in range(max(map(len, by_file.values()), default=0))
        for rs in by_file.values()
        if i < len(rs)
    ]
    return dict(
        files=files,
        rows=rows,
        exposure="unresolved",
        uses=[],
        license_text=(project / "LICENSE").read_text(),
    )


def source_for(raw, row, fresh):
    prefix = raw[: row["start"]].decode()
    decl = raw[row["start"] : row["stop"]].decode()
    require(
        sha(prefix) == row["prefix"] and sha(decl) == row["declaration"], "changed span"
    )
    name = row["name"]
    if fresh:
        pos = row["name_offset"]
        require(decl[pos : pos + len(name)] == name, "changed name")
        new = "teReplay_" + row["declaration"][:24]
        require(new not in prefix + decl, "name collision")
        decl = decl[:pos] + new + decl[pos + len(name) :]
        name = new
    return prefix + decl + "\n" + PROBE.replace("NAME", name), name


def report(output, name):
    lines = output.splitlines()
    if len(lines) < 2 or any(not s.startswith(" ") for s in lines[2:]):
        return None
    if len(lines) > 2:
        if any('"' in s or "«" in s for s in lines[1:]):
            return None
        lines[1] = " ".join(s.lstrip() for s in lines[1:])
    target = re.match(r"^'([^ ]+)' (?:depends|does not)", lines[0])
    if not target:
        return None
    full = target[1]
    require(full.split(".")[-1] == name, "target resolution")
    if lines[0] == f"'{full}' does not depend on any axioms":
        axioms = []
    else:
        m = re.fullmatch(
            "'" + re.escape(full) + r"' depends on axioms: \[([^\]]+)\]", lines[0]
        )
        if not m:
            return None
        axioms = m[1].split(", ")
    require(set(axioms) <= set(AXIOMS), "forbidden axiom")
    # Lean can omit the display marker on fully explicit declarations.
    start = ("@" if lines[1].startswith("@") else "") + full
    if not lines[1].startswith(start):
        return None
    typ = lines[1][len(start) :]
    if not re.match(r"^(?:\.\{[^}]*\})? : ", typ) or "…" in typ or "?m." in typ:
        return None
    # In dependent types Lean can synthesize proof constants named after
    # the declaration. Do not discard them or infer equivalence by renaming.
    if full + "." in typ:
        return None
    # Fully explicit Lean pretty-printing is a screening key only. Preserve
    # all binders. Remove only the target name and formatter line wraps.
    return dict(
        qualified=full,
        axioms=sorted(axioms),
        type_sha256=sha(typ),
        type_repr=typ,
        dependency_review="pending",
    )


def check(row, project, tools, lib):
    raw = paths(project)[row["module"]].read_bytes()
    return check_source(row, raw, tools, (lib,))


def check_source(row, raw, tools, libraries, *, compact_stack=False):
    checks = []
    for fresh in (False, True):
        task, name = source_for(raw, row, fresh)
        try:
            out, cost = cold.run(tools, task, libraries, compact_stack=compact_stack)
        except cold.CheckFailure as err:
            if err.status != 1 or "error:" not in str(err):
                raise
            checks.append(dict(cost=err.cost, diagnostic=str(err), source=sha(task)))
            return dict(status="unresolved", checks=checks)
        evidence = report(out, name)
        checks.append(
            dict(source=sha(task), output=sha(out), cost=cost, evidence=evidence)
        )
        if evidence is None:
            return dict(status="unexpected_output", checks=checks)
    first, last = [c["evidence"] for c in checks]
    for key in ("type_sha256", "axioms"):
        require(first[key] == last[key], "fresh replay drift")
    return dict(status="paired", checks=checks)


def process(root, tools, limit, workers, deadline):
    project = root / "src/batteries"
    lib = project / ".lake/build/lib/lean"
    pins = pin(project, tools, lib)
    selection = inventory(project)
    run_id = digest(dict(pins=pins, selection=digest(selection)))
    folder = root / "checks" / run_id
    folder.mkdir(parents=True, exist_ok=True)

    def freeze(path, obj):
        if path.exists():
            require(read_json(path) == obj, "receipt drift")
        else:
            write_json(path, obj)

    freeze(folder / "inputs.json", dict(pins=pins, selection=selection))

    def one(row):
        key = digest([run_id, row])
        file = folder / (key + ".json")
        if file.exists():
            record = read_json(file)
            require(
                record["key"] == key
                and record["checksum"] == digest([key, record["result"]]),
                "cache corruption",
            )
            return record["result"]
        result = check(row, project, tools, lib)
        freeze(file, dict(key=key, result=result, checksum=digest([key, result])))
        return result

    rows = selection["rows"][:limit]
    results = []
    with concurrent.futures.ThreadPoolExecutor(workers) as executor:
        for start in range(0, len(rows), workers):
            if (root / "STOP").exists() or time.time() >= deadline - 125:
                break
            results.extend(executor.map(one, rows[start : start + workers]))
            if (
                len(results) >= 32
                and sum(r["status"] == "paired" for r in results[:32]) < 16
            ):
                break
    require(pin(project, tools, lib) == pins, "changed build")
    ok = [
        (row, r["checks"][0]["evidence"])
        for row, r in zip(rows, results)
        if r["status"] == "paired"
    ]
    costs = [c["cost"] for r in results for c in r["checks"]]
    report = dict(
        run=run_id,
        total_candidates=len(selection["rows"]),
        checked=len(results),
        status=dict(Counter(r["status"] for r in results)),
        modules=len({r["module"] for r, _ in ok}),
        distinct_types=len({e["type_sha256"] for _, e in ok}),
        body_bytes=sum(r["body_bytes"] for r, _ in ok),
        cpu_s=round(sum(c["cpu_s"] for c in costs), 3),
        wall_sum_s=round(sum(c["wall_s"] for c in costs), 3),
        calls=len(costs),
        max_rss_kib=max((c["peak_rss_kib"] for c in costs), default=0),
        approved=0,
    )
    freeze(folder / f"summary-{len(results)}.json", report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("tools", type=Path)
    parser.add_argument("--limit", type=int, default=32)
    parser.add_argument("--workers", type=int, choices=(1, 2, 4), default=2)
    parser.add_argument("--deadline", type=int, required=True)
    args = parser.parse_args()
    os.umask(0o077)
    require(1 <= args.limit <= 2048, "candidate cap")
    with (args.root / "locks/library.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        print(json.dumps(process(**vars(args)), sort_keys=True))
