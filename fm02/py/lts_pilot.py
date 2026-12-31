"""Left-To-Solve bounded pilot (Cobra/Apex v0.6.1 priority 3): direct proofs only, replayed on 4.37 / Mathlib 0c200c9b.

usage: lts_pilot.py prep SRC_DIR PROBLEMS_DIR OUTDIR N_SAMPLE
       lts_pilot.py report OUTDIR        (after tracing OUTDIR/chunks into OUTDIR/trace)

Selection (prep):
  kind == 'proof' and not is_reduction_step (step proofs and the reductions are held);
  catalogue problem proof_outcome in {known, open, warmup} and statement_review != 'misstated' (pending/misstated held);
  target formalized in the project (OMAStatements.S_<id>, lean_statement_file present); FormalConjectures targets are
  counted and held for this pilot (formal-conjectures@9097e2f9 is on v4.33.1 / Mathlib 0df444a3, a separate port).
Replay item: the catalogue statement file with its single `theorem main ... := by sorry` turned into `axiom main ...`,
  followed by the proof file (imports merged into the header). `type_of% @OMA.S_<id>.main` therefore elaborates to the
  exact catalogue statement, and the tracer's axiom audit rejects any proof that uses `main` itself (the axiom is not
  in the allowed set), which is the project's own guard. ATOM rows are kept only for lines after the statement prelude.
Each item binds provenance (source commit, file path, credit, PR, problem id, target declaration, catalogue family and
fidelity fields); informal catalogue prose is not copied. Output: OUTDIR/items.jsonl, OUTDIR/prep.json (aggregates).
"""
import sys, os, re, json, glob, random, collections, hashlib
import pyarrow.parquet as pq

SRC_COMMIT = '29d577d1'
IMPORT_LINE = r'(?m)^[ \t]*import[ \t]+\S+[ \t]*\r?$'    # CRLF-safe (r0 missed `import X\r`)
ALT = re.compile(r"Invalid alternative name `([^`]+)`: Expected `([^`]+)`")
ALLOWED_ALT = {('h', 'ind')}        # sealing condition 2: the only rewrite measured in the pilot (Nat.strong_induction_on)
CAT_COMMIT = '6a910b84'
BIND = re.compile(r"(?m)^theorem\s+OMA\.(solution|disproof)\s*:\s*(¬\s*\(?\s*)?type_of%\s*@([\w.'’]+)")
PROSE = re.compile(r'informal|description|prose|comment|notes?$|summary|text$|statement_md|title|abstract', re.I)


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()


def axiomize(stmt):
    """theorem main ... := by sorry  ->  axiom main ... ; None if the file is not of that exact shape."""
    if len(re.findall(r'\bsorry\b', stmt)) != 1:
        return None, 'sorry_count'
    m = re.search(r'(?m)^(\s*)theorem\s+main\b', stmt)
    if not m or len(re.findall(r'(?m)^\s*theorem\s+main\b', stmt)) != 1:
        return None, 'main_shape'
    s = re.search(r':=\s*by\s+sorry\b', stmt[m.end():])
    if not s:
        s = re.search(r':=\s*sorry\b', stmt[m.end():])
    if not s:
        return None, 'sorry_shape'
    a, b = m.end() + s.start(), m.end() + s.end()
    out = stmt[:m.start()] + m.group(1) + 'axiom main' + stmt[m.end():a].rstrip() + stmt[b:]
    return out, None


def prep(S, PD, OUT, N):
    os.makedirs(OUT, exist_ok=True)
    P = {r['id']: r for r in pq.read_table(PD + '/data/open-problems.parquet').to_pylist()}
    files = sorted(glob.glob(S + '/data/train-*.parquet'))
    schema = pq.read_schema(files[0])
    keep_cols = [c for c in schema.names if c != 'proof' and not PROSE.search(c)]
    pcols = [c for c in next(iter(P.values())).keys() if c not in ('lean_statement_file',) and not PROSE.search(c)]
    C = collections.Counter(); pool = []
    for f in files:
        for r in pq.read_table(f).to_pylist():
            if r['kind'] != 'proof' or r['is_reduction_step']:
                C['held_step_or_reduction_or_nonproof'] += 1; continue
            C['direct'] += 1
            p = P.get(r['problem_id'])
            if p is None:
                C['held_no_catalogue_row'] += 1; continue
            if p.get('proof_outcome') not in ('known', 'open', 'warmup'):
                C[f"held_outcome_{p.get('proof_outcome')}"] += 1; continue
            if p.get('statement_review') == 'misstated':
                C['held_misstated_review'] += 1; continue
            C['direct_keepable'] += 1
            if not (p.get('formalized_here') and p.get('lean_statement_file')):
                C['held_fc_target'] += 1; continue
            proof = r['proof'] or ''
            mod = p.get('lean_module') or ''
            imps = re.findall(r'(?m)^import\s+(\S+)', proof)
            bad = [m for m in imps if m != mod and not m.startswith('Mathlib')]
            if bad or mod not in imps:
                C['held_proof_imports'] += 1; continue
            # sealing condition 1: exactly one bound main theorem, its polarity and its catalogue target
            B = BIND.findall(proof)
            if len(B) != 1:
                C['held_binding_count'] += 1; continue
            kind, neg, tgt = B[0]
            if tgt != p.get('lean_declaration') or (kind == 'disproof') != bool(neg):
                C['held_binding_target'] += 1; continue
            st, why = axiomize(p['lean_statement_file'])
            if st is None:
                C['held_stmt_' + why] += 1; continue
            simps = re.findall(r'(?m)^import\s+(\S+)', st)
            if any(not m.startswith('Mathlib') for m in simps):
                C['held_stmt_imports'] += 1; continue
            body_s = re.sub(IMPORT_LINE, '', st)
            body_p = re.sub(IMPORT_LINE, '', proof)
            header = ''.join(f'import {m}\n' for m in sorted(set(simps) | {m for m in imps if m != mod}))
            prelude = header + body_s.rstrip() + '\n\n'
            code = prelude + body_p.lstrip('\n')
            prov = {c: r[c] for c in keep_cols}
            prov['catalogue'] = {c: p[c] for c in pcols}
            prov['source_commit'] = SRC_COMMIT
            pool.append(dict(id=f"lts:{r['id']}", code=code, source='left-to-solve', source_revision=SRC_COMMIT, source_licence='Apache-2.0',
                             parent_id='lts-problem:' + str(r['problem_id']), family_id='lts-problem:' + str(r['problem_id']), family_method='catalogue_problem_id', prelude_lines=prelude.count('\n'), target=p.get('lean_declaration'),
                             statement_file_sha256=h(p['lean_statement_file']), proof_sha256=h(proof), provenance=prov,
                             main_decl='OMA.' + kind, polarity='proof' if kind == 'solution' else 'disproof',
                             catalogue_revision=CAT_COMMIT, replayed_prelude_sha256=h(prelude),
                             replayed_proof_sha256=h(code[len(prelude):]), rewrites=[]))
            C['pool'] += 1
    random.Random(61).shuffle(pool)
    N = N or len(pool)                       # 0 = the whole pool (scale run)
    with open(OUT + '/items.jsonl', 'w') as f:
        for it in pool[:N]:
            f.write(json.dumps(it, ensure_ascii=False, default=str) + '\n')
    agg = dict(counts=dict(C), sample=min(N, len(pool)), keep_cols=keep_cols, catalogue_cols=pcols, schema=schema.names)
    json.dump(agg, open(OUT + '/prep.json', 'w'), indent=1)
    print(json.dumps(agg, indent=1))


def retry(OUT):
    """Round 1 (mechanical, proof region only): re-strip CRLF import lines (blanked, positions kept); rename an
    induction/cases alternative where 4.37 reports `Invalid alternative name A: Expected B` at that position
    (Mathlib 0c200c9b names Nat.strong_induction_on's case `ind`, the source's Mathlib named it `h`). All r0
    failures are retried (stalls get FM02_STALL=300 at submit). Output OUTDIR/r1/items.jsonl, same ids."""
    items = {json.loads(l)['id']: json.loads(l) for l in open(OUT + '/items.jsonl')}
    os.makedirs(OUT + '/r1', exist_ok=True); C = collections.Counter(); out = []
    for f in glob.glob(OUT + '/trace/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l)
            if r.get('ok'):
                continue
            it = dict(items[r['id']]); lines = it['code'].split('\n'); P = it['prelude_lines']; ch = []
            rw = list(it.get('rewrites') or [])
            for i in range(P, len(lines)):
                if re.fullmatch(r'[ \t]*import[ \t]+\S+[ \t]*\r?', lines[i]):
                    rw.append([i + 1, 'import-line', lines[i].rstrip('\r'), '']); lines[i] = ''; ch.append('import')
            for L, c, m in sorted(r.get('errors_pos') or [], key=lambda e: -(e[0] or 0)):
                a = ALT.search(m or '')
                if not a or not L or L <= P:
                    continue
                if (a.group(1), a.group(2)) not in ALLOWED_ALT:
                    C['alt_not_allowed_' + a.group(1) + '->' + a.group(2)] += 1; continue
                s0 = lines[L - 1]; mm = re.compile(r'(?<![\w.])' + re.escape(a.group(1)) + r'(?![\w.])').search(s0, max(0, (c or 0) - 2))
                if mm and s0[:mm.start()].rstrip().endswith('|'):
                    new = s0[:mm.start()] + a.group(2) + s0[mm.end():]
                    rw.append([L, 'alt-rename', s0, new]); lines[L - 1] = new; ch.append('alt')
                else:
                    C['alt_position_not_found'] += 1
            if not ch and os.environ.get('LTS_RETRY_CHANGED_ONLY') == '1':
                C['retry_unchanged_skipped'] += 1; continue      # scale run: r0 already used the 300 s wall
            it['code'] = '\n'.join(lines); it['rewrites'] = rw
            it['replayed_proof_sha256'] = h('\n'.join(lines[P:]))
            for k in set(ch): C['fix_' + k] += 1
            C['retry'] += 1; C['retry_stall'] += r.get('exception') == 'stall'
            it['migration_note'] = 'lts-r1:' + ','.join(sorted(set(ch)) or ['none'])
            out.append(it)
    with open(OUT + '/r1/items.jsonl', 'w') as f:
        for it in out:
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
    print(dict(C))


def report(OUT):
    items = {json.loads(l)['id']: json.loads(l) for l in open(OUT + '/items.jsonl')}
    C = collections.Counter(); errs = collections.Counter(); sup = 0; nrows = 0; fams = collections.Counter(); famok = collections.Counter()
    rounds = [d for d in ('trace', 'r1/trace') if os.path.isdir(OUT + '/' + d)]
    final = {}                                  # id -> (round dir, record); a later round overrides an earlier failure
    for d in rounds:
        for f in glob.glob(f'{OUT}/{d}/items-*.jsonl'):
            for l in open(f):
                r = json.loads(l)
                if r['id'] in items and not (final.get(r['id']) or (None, {}))[1].get('ok'):
                    final[r['id']] = (d, r)
    for i, (d, r) in final.items():
        it = items[i]
        fam = (it['provenance'].get('catalogue') or {}).get('source') or it['provenance'].get('problem_source')
        fams[str(fam)] += 1; C['traced'] += 1
        if r.get('ok'):
            C['ok'] += 1; C['ok_' + d] += 1; famok[str(fam)] += 1
        else:
            for e in (r.get('errors') or [])[:1]:
                errs[re.sub(r'`[^`]*`', '`_`', e)[:90]] += 1
            if r.get('bad_axioms'):
                C['fail_axioms'] += 1
            if r.get('exception'):
                C['fail_exception'] += 1; C['fail_' + str(r['exception'])[:12]] += 1
    import pyarrow.parquet as pq2
    for d in rounds:
        for f in glob.glob(f'{OUT}/{d}/rows-*.parquet'):
            t = pq2.read_table(f, columns=['proof_id', 'tactic', 'start_line']).to_pylist()
            for x in t:
                it = items.get(x['proof_id'])
                if it is None or final.get(x['proof_id'], (None,))[0] != d:
                    continue
                if x['start_line'] <= it['prelude_lines']:
                    C['rows_in_prelude'] += 1; continue
                nrows += 1; sup += len(x['tactic']) + 1
    rep = dict(counts=dict(C), rows=nrows, sup_chars=sup, by_family={k: [famok[k], v] for k, v in fams.most_common()},
               top_first_errors=errs.most_common(25))
    json.dump(rep, open(OUT + '/report.json', 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    if sys.argv[1] == 'retry':
        retry(sys.argv[2])
    elif sys.argv[1] == 'prep':
        prep(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    else:
        report(sys.argv[2])
