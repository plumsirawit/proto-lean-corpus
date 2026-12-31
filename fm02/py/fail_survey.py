"""v0.6.1 survey: unmined yield in existing Goedel-V2 and Nemotron failure logs (aggregates only; no Lean run).

usage: fail_survey.py OUT.json
For each source, the final status of every original proof (ok in the original trace or any migrated trace) and, for proofs
still failing, the error classes of their latest attempt. 'rename-class' = every error is unknown identifier/constant,
invalid field or unknown namespace (the class a larger mechanical rename table targets). Calibration: among proofs migrated
in the existing repair, the verified fraction by pre-migration class. Nemotron Pass 2 (never repaired): the existing
mechanical transform (repair.py rules, renames_verified.json) is applied text-only to its failures to count what would change.
Cluster coverage: whether a failing proof's own normalized statement already has a verified proof in any FM02 package."""
import sys, os, re, json, glob, collections
import pyarrow.parquet as pq
OUT = sys.argv[1]; R = os.environ['R']; W = R + '/work'; F = os.environ['F']
REN = json.load(open(F + '/data/renames_verified.json'))
ID = r"[A-Za-z_\u0370-\u03ff\u2080-\u209c][A-Za-z0-9_'!?.\u0370-\u03ff\u2080-\u209c]*"
BIG = re.compile(r'([∑∏])\s+([^,∈\n]*?)\s+in\s+')
def transform(code):
    n = BIG.sub(lambda m: f'{m.group(1)} {m.group(2)} ∈ ', code); big = n != code
    used = set()
    def sub(m):
        t = m.group(0)
        if t in REN: used.add(t); return REN[t]
        return t
    n2 = re.sub(ID, sub, n)
    return n2, big, used

CL = [('deletable', re.compile(r"Goal was closed before the tactic could be applied|No goals to be solved|^no goals|made no progress")),
      ('unknown_id', re.compile(r"[Uu]nknown (?:identifier|constant) [`']([^`']+)[`']")),
      ('invalid_field', re.compile(r"[Ii]nvalid field [`']([^`']+)[`']")),
      ('unknown_namespace', re.compile(r"[Uu]nknown namespace [`']([^`']+)[`']")),
      ('unknown_tactic', re.compile(r"unknown tactic")),
      ('syntax', re.compile(r"unexpected token|expected '|unexpected identifier|expected term")),
      ('timeout', re.compile(r"[Tt]imeout|heartbeats")),
      ('max_recursion', re.compile(r"maximum recursion")),
      ('linarith', re.compile(r"linarith failed")),
      ('positivity', re.compile(r"positivity")),
      ('nlinarith_polyrith', re.compile(r"polyrith|Polyrith")),
      ('simp_no_progress', re.compile(r"simp made no progress|simp_all made no progress|dsimp made no progress")),
      ('norm_num', re.compile(r"norm_num")),
      ('omega', re.compile(r"omega could not|The omega algorithm")),
      ('decide', re.compile(r"decide failed|failed to reduce to true|failed to synthesize\s+Decidable")),
      ('rewrite', re.compile(r"rewrite` failed|did not find (?:an )?(?:instance|occurrence) of the pattern|motive is not type correct")),
      ('unsolved_goals', re.compile(r"unsolved goals")),
      ('app_type_mismatch', re.compile(r"[Aa]pplication type mismatch")),
      ('type_mismatch', re.compile(r"[Tt]ype mismatch")),
      ('function_expected', re.compile(r"[Ff]unction expected")),
      ('synth_instance', re.compile(r"failed to synthesize")),
      ('no_goals', re.compile(r"no goals")),
      ('ambiguous', re.compile(r"ambiguous")),
      ('deprecated', re.compile(r"deprecated"))]
RENAME_CLASS = {'unknown_id', 'invalid_field', 'unknown_namespace'}
DEL_CLASS = {'deletable'}
def classify(r):
    errs = r.get('errors') or []
    if not errs:
        if r.get('bad_axioms') and not r.get('exception'): return ['bad_axioms_only'], []
        return ['stall_or_exception'], []
    cls, names = [], []
    for e in errs:
        c = 'other'
        for k, rx in CL:
            m = rx.search(e)
            if m:
                c = k
                if k in RENAME_CLASS: names.append(m.group(1))
                break
        cls.append(c)
    return cls, names

def trace(dirs):
    T = {}
    for d in dirs:
        for f in glob.glob(d + '/items-*.jsonl'):
            for l in open(f):
                r = json.loads(l); T[r['id']] = r
    return T

# verified clusters across all FM02 packages (statements.parquet norm_sha256)
VC = set()
for p in glob.glob(R + '/handoff/fm02-*/statements.parquet'):
    if p.endswith('fm02-goedel-v2-v1/statements.parquet'): continue
    VC.update(x for x in pq.read_table(p, columns=['norm_sha256']).column('norm_sha256').to_pylist() if x)

def norm_key(line):
    i = line.find('"norm_statement_sha256": "'); return line[i + 26:i + 90] if i >= 0 else None

def survey(name, items, tdir, mig, sup_per_proof, transform_failures=False):
    T0 = trace([tdir]); M = {}; MT = {}
    for mi, md in mig:
        MT.update(trace([md]))
        for l in open(mi):
            i = l.find('"id": "'); mid = l[i + 7:l.find('"', i + 7)]; M[mid.split('~')[0]] = mid
    C = collections.Counter(); names = collections.Counter(); names_in_table = collections.Counter()
    calib = collections.Counter(); cls_ct = collections.Counter(); single = collections.Counter()
    rename_only_names = collections.Counter(); per_proof_names = []
    other = collections.Counter()
    fail_keys_cov = collections.Counter(); trans = collections.Counter(); code_len_fail = 0; code_len_ok = 0
    for l in open(items):
        i = l.find('"id": "'); oid = l[i + 7:l.find('"', i + 7)]
        r0 = T0.get(oid)
        if r0 is None: C['not_traced'] += 1; continue
        C['items'] += 1
        mid = M.get(oid); rm = MT.get(mid) if mid else None
        if mid:
            C['migrated'] += 1
            c0, n0 = classify(r0)
            pre = 'rename_class' if set(c0) <= RENAME_CLASS else ('mixed_rename' if set(c0) & RENAME_CLASS else 'other')
            calib[pre + '_n'] += 1; calib[pre + '_ok'] += bool(rm and rm.get('ok'))
        ok = r0.get('ok') or bool(rm and rm.get('ok'))
        if ok: C['verified'] += 1; code_len_ok += len(l); continue
        C['failing'] += 1; code_len_fail += len(l)
        last = rm if rm is not None else r0
        cls, nm = classify(last)
        S = set(cls)
        for c in S: cls_ct[c] += 1
        single[cls[0] if cls else 'none'] += 1
        for c, e in zip(cls, last.get("errors") or []):
            if c == "other": other[re.sub(r"[0-9]+", "N", e.split("\n")[0])[:70]] += 1; break
        k = norm_key(l)
        cov = 'cluster_has_verified' if k in VC else 'cluster_novel'
        fail_keys_cov[cov] += 1
        if S <= RENAME_CLASS:
            C['fail_rename_class_only'] += 1; C['fail_rename_class_only_' + cov] += 1
            u = set(nm)
            for x in u: rename_only_names[x] += 1
            per_proof_names.append(u)
            if any(x in REN for x in u): C['fail_rename_class_name_already_in_table'] += 1
        elif S & RENAME_CLASS: C['fail_rename_plus_other'] += 1
        if S <= DEL_CLASS: C['fail_deletable_only'] += 1; C['fail_deletable_only_' + cov] += 1
        if S <= DEL_CLASS | RENAME_CLASS and S & DEL_CLASS: C['fail_deletable_or_rename'] += 1; C['fail_deletable_or_rename_' + cov] += 1
        if 'deletable' in S and len(S) > 1: C['fail_deletable_plus_other'] += 1
        for x in set(nm):
            names[x] += 1
        if 'timeout' in S or 'stall_or_exception' in S or 'max_recursion' in S: C['fail_resource'] += 1
        if transform_failures and not mid:
            it = json.loads(l); new, big, used = transform(it['code'])
            if new != it['code']:
                trans['changed'] += 1; trans['changed_' + cov] += 1
                if big: trans['bigop'] += 1
                if used: trans['rename'] += 1
    # coverage curve: proofs fully fixable if their unknown names are all in the top-N names
    curve = {}
    ranked = [x for x, _ in rename_only_names.most_common()]
    for N in (25, 50, 100, 200, 500, 1000, 2000):
        top = set(ranked[:N]); curve[N] = sum(1 for u in per_proof_names if u and u <= top)
    rate = {k[:-2]: round(calib[k[:-2] + '_ok'] / calib[k], 4) for k in calib if k.endswith('_n') and calib[k]}
    res = dict(counts=dict(C), latest_attempt_error_classes=dict(cls_ct.most_common()), first_error_class=dict(single.most_common(25)), other_top=other.most_common(30),
               failing_cluster_coverage=dict(fail_keys_cov), migration_calibration=dict(calib), migration_ok_rate_by_pre_class=rate,
               rename_only_top_names=rename_only_names.most_common(60), all_failing_top_unknown_names=names.most_common(40),
               rename_only_fixable_by_top_n_names=curve, distinct_unknown_names_rename_only=len(rename_only_names),
               transform_on_unmigrated_failures=dict(trans), sup_per_verified_proof=sup_per_proof,
               mean_item_bytes_failing=round(code_len_fail / max(1, C['failing'])), mean_item_bytes_verified=round(code_len_ok / max(1, C['verified'])))
    print(name, json.dumps(res['counts']), flush=True)
    return res

G = W + '/goedel-v2'; N = W + '/nemotron'
out = dict(verified_clusters_all_packages=len(VC))
out['goedel_v2'] = survey('goedel_v2', G + '/items.jsonl', G + '/trace-v3',
                          [(G + '/items_m1_b1.jsonl', G + '/trace-v3-m1-b1'), (G + '/items_m1_b2.jsonl', G + '/trace-v3-m1-b2')], 1585)
out['nemotron_p1'] = survey('nemotron_p1', N + '/items.jsonl', N + '/trace-v3', [(N + '/items_m1.jsonl', N + '/trace-v3-m1')], 1872)
out['nemotron_p2'] = survey('nemotron_p2', N + '/items_p2.jsonl', N + '/trace-p2', [], 1872, transform_failures=True)
json.dump(out, open(OUT, 'w'), indent=1)
