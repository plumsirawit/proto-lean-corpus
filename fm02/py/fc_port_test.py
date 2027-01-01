"""Port-feasibility probe: compile formal-conjectures (pinned checkout) on the fm02 Lean 4.37.0-rc2 / Mathlib 0c200c9b env.

usage: fc_port_test.py FC_ROOT OUTDIR WORKERS SAMPLE_N
Compiles all FormalConjecturesForMathlib / FormalConjecturesUtil modules plus a seeded random sample of
SAMPLE_N FormalConjectures problem files (and any FC module they import), in dependency order, with
`lean -o`.  A module whose FC import failed is recorded as `blocked`.  Writes per-module results.tsv
(private, scratch) and summary.json (aggregates only).
Env: LEAN (lean binary), FM02_LEAN_PATH (Mathlib env search path).
"""
import json, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

fc, out, W, N = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
LEAN = os.environ["LEAN"]
BUILD = os.path.join(out, "build")
os.makedirs(BUILD, exist_ok=True)
LP = BUILD + ":" + os.environ["FM02_LEAN_PATH"]
IMP = re.compile(r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([\w.'«»]+)", re.M)
ROOTS = ("FormalConjecturesForMathlib", "FormalConjecturesUtil", "FormalConjectures")


def split_mod(name):
    """Lean module name -> path components (dots inside «…» belong to the component)."""
    parts, cur, q = [], "", False
    for ch in name:
        if ch == "«":
            q = True
        elif ch == "»":
            q = False
        elif ch == "." and not q:
            parts.append(cur); cur = ""
        else:
            cur += ch
    parts.append(cur)
    return parts


def path_of(mod):
    """mod is a '/'-joined relative path key (from the walk) or a Lean import name."""
    comps = mod.split("/") if "/" in mod else split_mod(mod)
    return os.path.join(fc, *comps) + ".lean"


def mods_under(d):
    res = []
    for dp, _, fs in os.walk(os.path.join(fc, d)):
        for f in fs:
            if f.endswith(".lean"):
                res.append(os.path.relpath(os.path.join(dp, f), fc)[:-5])   # '/'-joined key
    return sorted(res)


deps = {}


def fc_deps(mod):
    if mod not in deps:
        src = open(path_of(mod), encoding="utf-8", errors="replace").read()
        ds = ["/".join(split_mod(m)) for m in IMP.findall(src[:20000]) if split_mod(m)[0] in ROOTS and os.path.exists(path_of(m))]
        deps[mod] = ds
        for d in ds:
            fc_deps(d)
    return deps[mod]


support = mods_under("FormalConjecturesForMathlib") + mods_under("FormalConjecturesUtil")
support += [m for m in ("FormalConjecturesForMathlib", "FormalConjecturesUtil") if os.path.exists(path_of(m))]   # root files
problems = mods_under("FormalConjectures")
random.Random(437).shuffle(problems)
sample = sorted(problems[:N])
targets = set()
for m in support + sample:
    targets.add(m)
    fc_deps(m)
    stack = list(deps[m])
    while stack:
        d = stack.pop()
        if d not in targets:
            targets.add(d)
            stack += deps[d]

PATCH = os.environ.get("FC_PATCH") == "1"   # patch mode: blocked modules compile with failed imports removed
patched = {}
SOFT = os.environ.get("FC_SOFT") == "1"   # soft mode: a failed dependency that still wrote its .olean does not block


def olean_of(m):
    return os.path.join(BUILD, *m.split("/")) + ".olean"


OPTS = ["-DautoImplicit=false", "-DrelaxedAutoImplicit=false", "-Dpp.unicode.fun=true"]
status, info, dur = {}, {}, {}


def err_class(txt):
    t = txt.lower()
    for k, pat in [("unknown_constant", "unknown constant|unknown identifier"), ("unknown_module", "unknown module|object file .* does not exist"),
                   ("deprecated_removed", "deprecated"), ("type_mismatch", "type mismatch"), ("unsolved_goals", "unsolved goals"),
                   ("timeout", "heartbeats|timeout"), ("syntax", "unexpected token|expected"), ("tactic_failed", "failed")]:
        if re.search(pat, t):
            return k
    return "other"


def compile_one(m):
    o = os.path.join(BUILD, *m.split("/")) + ".olean"
    os.makedirs(os.path.dirname(o), exist_ok=True)
    opts = OPTS + (["-Dwarn.sorry=false"] if m.startswith("FormalConjectures/") else [])
    t0 = time.time()
    try:
        p = subprocess.run([LEAN, *opts, "-o", o, "-i", o[:-6] + ".ilean", path_of(m)], capture_output=True, text=True,
                           timeout=900, env={**os.environ, "LEAN_PATH": LP}, cwd=fc)
        errs = [l for l in (p.stdout + p.stderr).splitlines() if ": error" in l]
        ok = p.returncode == 0 and not errs
        tail = (p.stderr or p.stdout).strip().splitlines()
        first = "" if ok else (errs[0] if errs else (tail[-1] if tail else f"rc={p.returncode}"))
        return m, ("ok" if ok else "fail"), first[:300], time.time() - t0
    except subprocess.TimeoutExpired:
        return m, "fail", "timeout 900s", time.time() - t0


pending = set(targets)
t_start = time.time()
with ThreadPoolExecutor(W) as ex:
    running = {}
    while pending or running:
        for m in sorted(pending):
            ds = deps[m]
            bad = [d for d in ds if status.get(d) in ("fail", "blocked", "fail_patched")]
            if bad and PATCH and all(d in status for d in ds) and len(running) < W:
                # patch mode: drop the imports of failed/blocked modules and compile anyway
                src = open(path_of(m), encoding="utf-8").read()
                badset = set(bad)
                def keep(line):
                    mm = IMP.match(line)
                    return not (mm and "/".join(split_mod(mm.group(1))) in badset)
                open(path_of(m), "w", encoding="utf-8").write("\n".join(l for l in src.split("\n") if keep(l)))
                patched[m] = len(bad)
                running[ex.submit(compile_one, m)] = m
                pending.discard(m)
            elif bad and not PATCH and not (SOFT and all(os.path.exists(olean_of(d)) for d in bad)):
                status[m], info[m], dur[m] = "blocked", "dep:" + bad[0], 0.0
                pending.discard(m)
            elif all(status.get(d) in ("ok", "ok_patched") or (SOFT and d in status and os.path.exists(olean_of(d))) for d in ds) and len(running) < W:
                running[ex.submit(compile_one, m)] = m
                pending.discard(m)
        done = [f for f in running if f.done()]
        if not done:
            time.sleep(0.5)
            continue
        for f in done:
            m, s, e, d = f.result()
            if m in patched:
                s = s + "_patched"
            status[m], info[m], dur[m] = s, e, d
            del running[f]
            print(f"{time.time()-t_start:7.0f}s {s:7s} {m} {e[:160]}", flush=True)

with open(os.path.join(out, "results.tsv"), "w") as fh:
    for m in sorted(targets):
        fh.write(f"{m}\t{status[m]}\t{dur[m]:.1f}\t{info[m]}\n")


def agg(ms):
    c = {"n": len(ms)}
    for s in ("ok", "fail", "blocked", "ok_patched", "fail_patched"):
        c[s] = sum(status[m] == s for m in ms)
    c["fail_classes"] = {}
    for m in ms:
        if status[m] in ("fail", "fail_patched"):
            k = err_class(info[m])
            c["fail_classes"][k] = c["fail_classes"].get(k, 0) + 1
    return c


sup_all = sorted(t for t in targets if not t.startswith("FormalConjectures/"))
summary = {"fc_rev": subprocess.run(["git", "-C", fc, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() or "n/a",
           "lean": "4.37.0-rc2", "mathlib": "0c200c9b", "n_problem_files_total": len(problems), "sample_seed": 437, "soft_mode": SOFT, "patch_mode": PATCH,
           "failed_with_olean": sum(1 for m in targets if status[m] == "fail" and os.path.exists(olean_of(m))),
           "support": agg(sup_all), "problems_sample": agg(sample), "wall_s": round(time.time() - t_start)}
json.dump(summary, open(os.path.join(out, "summary.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))
