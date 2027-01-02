"""Backport probe (Wave B): compile pinned Lean repos on the fm02 Lean 4.37.0-rc2 / Mathlib 0c200c9b env, in dependency order.

usage: port_probe.py OUTDIR WORKERS EXCLUDE_REGEX NAME=REPO_DIR:ROOT[,ROOT...] [NAME=...]
Every .lean file under REPO_DIR/ROOT/ and REPO_DIR/ROOT.lean is a module.  Imports of modules of any listed repo are
dependencies; everything else must come from the env.  Patch mode (always on): a module whose repo dependency failed is
compiled with that import removed and recorded as `*_patched`, so the breakage count is not hidden behind one root.
Writes results.tsv (private, scratch) and summary.json (aggregates per repo).
Env: LEAN, FM02_LEAN_PATH.
"""
import json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

out, W, EXCL = sys.argv[1], int(sys.argv[2]), re.compile(sys.argv[3])
LEAN = os.environ["LEAN"]
BUILD = os.path.join(out, "build"); os.makedirs(BUILD, exist_ok=True)
LP = BUILD + ":" + os.environ["FM02_LEAN_PATH"]
IMP = re.compile(r"^\s*(?:public\s+)?(?:meta\s+)?import\s+(?:all\s+)?([\w.'«»]+)", re.M)

path, repo_of, rdir = {}, {}, {}            # module name -> file, repo name, repo dir (lean must run with cwd = repo root)
for spec in sys.argv[4:]:
    name, rest = spec.split("=", 1); d, roots = rest.split(":", 1)
    for root in roots.split(","):
        cand = [os.path.join(d, root + ".lean")]
        for dp, _, fs in os.walk(os.path.join(d, root)):
            cand += [os.path.join(dp, f) for f in fs if f.endswith(".lean")]
        for p in cand:
            if os.path.exists(p):
                m = os.path.relpath(p, d)[:-5].replace(os.sep, ".")
                if not EXCL.search(m):
                    path[m] = p; repo_of[m] = name; rdir[m] = d
deps = {}
for m, p in path.items():
    src = open(p, encoding="utf-8", errors="replace").read()[:20000]
    deps[m] = [i.replace("«", "").replace("»", "") for i in IMP.findall(src)]
    deps[m] = [i for i in deps[m] if i in path]
status, info, dur, patched = {}, {}, {}, set()
OPTS = ["-DautoImplicit=false", "-DrelaxedAutoImplicit=false"]


def err_class(txt):
    t = txt.lower()
    for k, pat in [("unknown_constant", "unknown constant|unknown identifier|unknown namespace"), ("unknown_module", "unknown module|object file .* does not exist"),
                   ("type_mismatch", "type mismatch"), ("unsolved_goals", "unsolved goals"), ("timeout", "heartbeats|timeout"),
                   ("syntax", "unexpected token|expected"), ("already_declared", "already been declared"), ("tactic_failed", "failed")]:
        if re.search(pat, t):
            return k
    return "other"


def compile_one(m, src):
    o = os.path.join(BUILD, *m.split(".")) + ".olean"; os.makedirs(os.path.dirname(o), exist_ok=True)
    f = src if src else path[m]
    t0 = time.time()
    try:
        p = subprocess.run([LEAN, *OPTS, "-o", o, "-i", o[:-6] + ".ilean", f], capture_output=True, text=True, timeout=1800,
                           env={**os.environ, "LEAN_PATH": LP}, cwd=rdir[m])
        errs = [l for l in (p.stdout + p.stderr).splitlines() if ": error" in l]
        ok = p.returncode == 0 and not errs
        if not ok and os.environ.get("PROBE_ERRDIR"):          # full diagnostics for failing modules (private, scratch)
            open(os.path.join(os.environ["PROBE_ERRDIR"], m + ".txt"), "w").write(p.stdout + p.stderr)
        tail = (p.stderr or p.stdout).strip().splitlines()
        return m, ("ok" if ok else "fail"), "" if ok else (errs[0] if errs else (tail[-1] if tail else f"rc={p.returncode}"))[:300], time.time() - t0, len(errs)
    except subprocess.TimeoutExpired:
        return m, "fail", "timeout 1800s", time.time() - t0, 1


nerr = {}
pending, t_start = set(path), time.time()
with ThreadPoolExecutor(W) as ex:
    running = {}
    while pending or running:
        for m in sorted(pending):
            if len(running) >= W:
                break
            ds = deps[m]
            if not all(d in status for d in ds):
                continue
            bad = {d for d in ds if not status[d].startswith("ok")}
            src = None
            if bad:
                txt = open(path[m], encoding="utf-8").read()
                keep = [l for l in txt.split("\n") if not ((mm := IMP.match(l)) and mm.group(1).replace("«", "").replace("»", "") in bad)]
                open(path[m], "w", encoding="utf-8").write("\n".join(keep)); patched.add(m)   # in place: sources are a $TMPDIR copy
            running[ex.submit(compile_one, m, src)] = m; pending.discard(m)
        done = [f for f in running if f.done()]
        if not done:
            if not running and pending:                    # import cycle / unresolved: should not happen
                for m in pending:
                    status[m], info[m], dur[m], nerr[m] = "blocked", "unresolved", 0.0, 0
                break
            time.sleep(0.5); continue
        for f in done:
            m, s, e, d, n = f.result()
            status[m], info[m], dur[m], nerr[m] = s + ("_patched" if m in patched else ""), e, d, n
            del running[f]
            print(f"{time.time()-t_start:7.0f}s {status[m]:12s} {m} {e[:160]}", flush=True)

with open(os.path.join(out, "results.tsv"), "w") as fh:
    for m in sorted(path):
        fh.write(f"{repo_of[m]}\t{m}\t{status[m]}\t{dur[m]:.1f}\t{nerr[m]}\t{info[m]}\n")
S = {"lean": "4.37.0-rc2", "mathlib": "0c200c9b", "exclude": EXCL.pattern, "wall_s": round(time.time() - t_start), "repos": {}}
for r in sorted(set(repo_of.values())):
    ms = [m for m in path if repo_of[m] == r]
    c = {"modules": len(ms), "error_lines": sum(nerr[m] for m in ms), "core_s": round(sum(dur[m] for m in ms))}
    for s in ("ok", "fail", "ok_patched", "fail_patched", "blocked"):
        c[s] = sum(status[m] == s for m in ms)
    c["fail_classes"] = {}
    for m in ms:
        if status[m].startswith("fail"):
            k = err_class(info[m]); c["fail_classes"][k] = c["fail_classes"].get(k, 0) + 1
    S["repos"][r] = c
json.dump(S, open(os.path.join(out, "summary.json"), "w"), indent=1)
print(json.dumps(S, indent=1))
