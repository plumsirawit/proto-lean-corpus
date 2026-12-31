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
            st, why = axiomize(p['lean_statement_file'])
            if st is None:
                C['held_stmt_' + why] += 1; continue
            simps = re.findall(r'(?m)^import\s+(\S+)', st)
            if any(not m.startswith('Mathlib') for m in simps):
                C['held_stmt_imports'] += 1; continue
            body_s = re.sub(r'(?m)^import\s+\S+[ \t]*$', '', st)
            body_p = re.sub(r'(?m)^import\s+\S+[ \t]*$', '', proof)
            header = ''.join(f'import {m}\n' for m in sorted(set(simps) | {m for m in imps if m != mod}))
            prelude = header + body_s.rstrip() + '\n\n'
            code = prelude + body_p.lstrip('\n')
            prov = {c: r[c] for c in keep_cols}
            prov['catalogue'] = {c: p[c] for c in pcols}
            prov['source_commit'] = SRC_COMMIT
            pool.append(dict(id=f"lts:{r['id']}", code=code, source='left-to-solve', source_revision=SRC_COMMIT, source_licence='Apache-2.0',
                             parent_id='lts-problem:' + str(r['problem_id']), family_id='lts-problem:' + str(r['problem_id']), family_method='catalogue_problem_id', prelude_lines=prelude.count('\n'), target=p.get('lean_declaration'),
                             statement_file_sha256=h(p['lean_statement_file']), proof_sha256=h(proof), provenance=prov))
            C['pool'] += 1
    random.Random(61).shuffle(pool)
    with open(OUT + '/items.jsonl', 'w') as f:
        for it in pool[:N]:
            f.write(json.dumps(it, ensure_ascii=False, default=str) + '\n')
    agg = dict(counts=dict(C), sample=min(N, len(pool)), keep_cols=keep_cols, catalogue_cols=pcols, schema=schema.names)
    json.dump(agg, open(OUT + '/prep.json', 'w'), indent=1)
    print(json.dumps(agg, indent=1))


def report(OUT):
    items = {json.loads(l)['id']: json.loads(l) for l in open(OUT + '/items.jsonl')}
    C = collections.Counter(); errs = collections.Counter(); sup = 0; nrows = 0; fams = collections.Counter(); famok = collections.Counter()
    for f in glob.glob(OUT + '/trace/items-*.jsonl'):
        for l in open(f):
            r = json.loads(l); it = items.get(r['id'])
            if it is None:
                continue
            fam = (it['provenance'].get('catalogue') or {}).get('source') or it['provenance'].get('problem_source')
            fams[str(fam)] += 1; C['traced'] += 1
            if r.get('ok'):
                C['ok'] += 1; famok[str(fam)] += 1
            else:
                for e in (r.get('errors') or [])[:1]:
                    errs[re.sub(r'`[^`]*`', '`_`', e)[:90]] += 1
                if r.get('bad_axioms'):
                    C['fail_axioms'] += 1
                if r.get('exception'):
                    C['fail_exception'] += 1
    import pyarrow.parquet as pq2
    for f in glob.glob(OUT + '/trace/rows-*.parquet'):
        t = pq2.read_table(f, columns=['proof_id', 'tactic', 'start_line']).to_pylist()
        for x in t:
            it = items.get(x['proof_id'])
            if it is None or x['start_line'] <= it['prelude_lines']:
                C['rows_in_prelude'] += 1; continue
            nrows += 1; sup += len(x['tactic']) + 1
    rep = dict(counts=dict(C), rows=nrows, sup_chars=sup, by_family={k: [famok[k], v] for k, v in fams.most_common()},
               top_first_errors=errs.most_common(25))
    json.dump(rep, open(OUT + '/report.json', 'w'), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == '__main__':
    if sys.argv[1] == 'prep':
        prep(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    else:
        report(sys.argv[2])
