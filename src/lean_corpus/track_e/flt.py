"""Private FLT replay. Only the reviewed pinned subset with Mathlib-only imports."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import subprocess
import time

from ..common import digest, file_hash, read_json, write_json
from . import attribution, cold, library
from .library import require

REV = "019805815d7da565ed1e9f427b6fbd0cbc9d00d3"
MATHLIB = "56a005855ea17e0b0958f73ec801ae140b0a1679"
LEAN = "bf8d54e4714cc4b03d3f6bb34c83b7202b87e49c8bfcbff6895c085bb90ceb38"
LOCK = "24aac77aef584483c8def1e0aa39c00758ca5c8369bd50e6fb583875c45ec909"
MATHLIB_LOCK = "6fcb8417bf0d6056cebf3c9f9bacd4569f21f3b9c571c60649150b9118b55147"
FILES = """Deformations/Algebra/InverseLimit/Basic Mathlib/Algebra/Algebra/Hom
Mathlib/Algebra/IsDirectLimit Mathlib/Algebra/Order/AbsoluteValue/Basic
Mathlib/Data/Fin/Basic Mathlib/Data/Set/Prod Mathlib/LinearAlgebra/Matrix/GeneralLinearGroup/Defs
Mathlib/Order/Filter/Cofinite Mathlib/Topology/Algebra/ContinuousSMulDiscrete
Mathlib/Topology/Algebra/Group/Basic Mathlib/Topology/Algebra/Monoid Mathlib/Topology/HomToDiscrete""".split()
FILES_SHA = "4756e281ffdf01ab7325f5179c3b6e581c5dfcafa9a65e3dcdc802983461de23"
MODULES_SHA = "6d47d6464a4ea19e67c96707b957699798f688b05e6ede776324f932344cf68b"
START = re.compile(library.START.pattern.replace("theorem", "(?:theorem|lemma)"), re.M)


def selection(project: Path):
    files = {}
    by_file = []
    imports = set()
    for f in FILES:
        path = "FLT/" + f + ".lean"
        file = project / path
        require(file.resolve() == file.absolute(), "unsafe file")
        text = file.read_bytes().decode()
        require(
            library.screen(text) == "permissive_candidate"
            and not attribution.assess(text)["signals"],
            "origin hold",
        )
        require(
            not re.search(
                r"(?i)\b(?:admit|axiom|native_decide|sorry|sorryAx|proof_wanted)\b",
                text,
            ),
            "admission hold",
        )
        deps = re.findall(
            r"(?m)^(?:public |private |meta )*import\s+(?:all )?([a-zA-Z0-9._]+)", text
        )
        require(deps and all(d.startswith("Mathlib.") for d in deps), "imports")
        imports.update(deps)
        files[path] = dict(
            sha256=library.sha(text),
            notice=text.partition("-/")[0] + "-/",
            imports=deps,
            license="Apache-2.0",
            explicit_consent="not established",
            uses=[],
        )
        by_file.append(sorted(library.proposals(text, path, START), key=digest))
    require(
        digest({k: v["sha256"] for k, v in files.items()}) == FILES_SHA
        and digest(sorted(imports)) == MODULES_SHA,
        "source drift",
    )
    rows = [
        group[i]
        for i in range(max(map(len, by_file)))
        for group in by_file
        if i < len(group)
    ]
    require(len(rows) == 47, "changed inventory")
    return files, rows


def environment(project, tools, lock, license_file, shadow):
    require(
        file_hash(tools / "bin/lean") == LEAN
        and file_hash(license_file) == library.GRANT
        and file_hash(lock) == LOCK,
        "grant or tool drift",
    )
    require(file_hash(project / "lake-manifest.json") == MATHLIB_LOCK, "mathlib lock")
    expected = {x["name"]: [x["url"], x["rev"]] for x in read_json(lock)["packages"]}
    paths = [(project, MATHLIB)]
    for x in read_json(project / "lake-manifest.json")["packages"]:
        require(expected[x["name"]] == [x["url"], x["rev"]], "different pin")
        paths.append((project / ".lake/packages" / x["name"], x["rev"]))
    libs = []
    hashes = {}
    for repo, rev in paths:

        def git(*args):
            return subprocess.check_output(["git", "-C", str(repo), *args]).strip()

        require(
            git("rev-parse", "HEAD").decode() == rev
            and not git("diff", "--name-only", "HEAD"),
            "changed dependency",
        )
        if repo.name == "proofwidgets":
            for rel in git("ls-files", "-z", "widget").decode().split("\0"):
                if rel:
                    require(
                        file_hash(repo / rel)
                        == file_hash(shadow / Path(rel).relative_to("widget")),
                        "changed asset",
                    )
        lib = repo / ".lake/build/lib/lean"
        if lib.exists():
            libs.append(lib)
            for path in lib.rglob("*"):
                require(not path.is_symlink(), "linked binary")
                if path.is_file():
                    hashes[str(path.relative_to(project))] = file_hash(path)
    return dict(
        compiler=digest(hashes),
        lean=LEAN,
        mathlib=MATHLIB,
        dependencies=expected,
        grant=library.GRANT,
        lock=LOCK,
        revision=REV,
        implementation=[
            file_hash(Path(m.__file__)) for m in (library, cold, attribution)
        ]
        + [file_hash(Path(__file__))],
    ), tuple(libs)


def summary(records):
    passed = [x for x in records if x["status"] == "paired"]
    costs = [c["cost"] for x in records for c in x["checks"]]
    return dict(
        counts=dict(Counter(x["status"] for x in records)),
        checked=len(records),
        distinct_types=len({x["checks"][0]["evidence"]["type_sha256"] for x in passed}),
        calls=len(costs),
        cpu_s=round(sum(c["cpu_s"] for c in costs), 2),
        max_rss_kib=max((c["peak_rss_kib"] for c in costs), default=0),
        uses=[],
    )


def process(root: Path, limit: int, deadline: int):
    require(limit in (32, 47), "unregistered limit")
    project = root / "src/flt"
    source = root.parent / "quarantine"
    tools = root / "lean435"

    def identify():
        return environment(
            root / "compiler435",
            tools,
            source / (REV + "-lake-manifest.json"),
            source / (REV + "-LICENSE"),
            root / "widget-copy",
        )

    pins, libs = identify()
    files, rows = selection(project)
    for f in files.values():
        for dep in f["imports"]:
            require(
                (libs[0] / (dep.replace(".", "/") + ".olean")).is_file(),
                "missing compiler import",
            )
    meta = dict(pins=pins, files=files, rows=rows, uses=[], exposure="unresolved")
    folder = root / "fltchecks" / digest(meta)
    folder.mkdir(parents=True, exist_ok=True)

    def freeze(path, record):
        if path.exists():
            require(read_json(path) == record, "changed receipt")
        else:
            write_json(path, record)

    freeze(folder / "inputs.json", meta)

    def check(row):
        key = digest([folder.name, row])
        path = folder / (key + ".json")
        if path.exists():
            obj = read_json(path)
            require(
                obj["key"] == key and obj["checksum"] == digest([key, obj["result"]]),
                "cache drift",
            )
            return obj["result"]
        require(time.time() < deadline - 125 and not (root / "STOP").exists(), "stop")
        data = (project / row["module"]).read_bytes()
        result = library.check_source(row, data, tools, libs, compact_stack=True)
        freeze(path, dict(key=key, checksum=digest([key, result]), result=result))
        return result

    results = []
    with ThreadPoolExecutor(2) as pool:
        for i in range(0, limit, 2):
            if i == 32:
                prior = read_json(folder / "summary-32.json")
                require(
                    prior == summary(results) and prior["distinct_types"] >= 16,
                    "inconsistent or insufficient yield",
                )
            results.extend(pool.map(check, rows[i : min(i + 2, limit)]))
    require(
        identify()[0] == pins and selection(project) == (files, rows), "input drift"
    )
    stats = summary(results)
    freeze(folder / f"summary-{limit}.json", stats)
    return stats
