"""Turn raw tracer records into item outcomes, ATOM rows, sources and decls (shared by trace_chunk and reatomize)."""
import os, re, json, hashlib, collections
import pyarrow as pa, pyarrow.parquet as pq
from atom import atomize, v11_ok

TOOLCHAIN = 'leanprover/lean4:v4.37.0-rc2'
MATHLIB = '0c200c9b54fe785fbaeea52be8f47c60245788bc'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def slice_bytes(b, sp):
    if not sp:
        return None
    return b[sp[0]['byte']:sp[1]['byte']]


def run(lines, byid, OUT, TASK, TRACER_REV, ATOM_REV, original_only=True):
    """lines: iterable of raw JSONL lines. original_only drops synthetic steps (older tracer revs emitted them)."""
    C = collections.Counter(); rows = collections.defaultdict(list)
    srcs = collections.defaultdict(list); decls = collections.defaultdict(list)
    seen = set()
    fitems = open(f'{OUT}/items-{TASK}.jsonl', 'w')
    for line in lines:
        try:
            r = json.loads(line)
        except ValueError:
            C['partial_line'] += 1; continue
        it = byid.get(r['id'])
        if it is None:
            continue
        if r['id'] in seen:
            C['dup_record'] += 1; continue
        seen.add(r['id'])
        C['items'] += 1
        ok = bool(r.get('ok'))
        rec = dict(id=r['id'], ok=ok, ms=r.get('ms'), n_errors=r.get('n_errors'), exception=r.get('exception'),
                   errors=[e.get('msg', '')[:200] for e in (r.get('errors') or [])][:2],
                   bad_axioms=sorted({a for d in (r.get('decls') or []) for a in d.get('bad_axioms', [])}))
        if os.environ.get('FM02_ERRPOS') == '1':   # v3 pilot: keep error positions (tracer emits up to 5)
            rec['errors_pos'] = [[e.get('line'), e.get('column'), e.get('msg', '')[:300]] for e in (r.get('errors') or [])]
        if not ok:
            C['fail'] += 1
            if r.get('exception'):
                C['fail_' + r['exception'].split()[0][:20]] += 1
            elif r.get('n_errors'):
                C['fail_error'] += 1
            elif rec['bad_axioms']:
                C['fail_axioms'] += 1
            elif not r.get('decls'):
                C['fail_nodecl'] += 1
            else:
                C['fail_other'] += 1
            fitems.write(json.dumps(rec, ensure_ascii=False) + '\n'); continue
        C['pass'] += 1
        steps = r['steps']
        if original_only:
            n0 = len(steps); steps = [s for s in steps if s.get('original')]
            C['synthetic_steps_dropped'] += n0 - len(steps)
        A, AC = atomize(steps)
        C.update({'atom.' + k: v for k, v in AC.items()})
        rec['atom_rows'] = len(A)
        fitems.write(json.dumps(rec, ensure_ascii=False) + '\n')
        main = it.get('theorem')
        code_b = it['code'].encode()
        srcs['proof_id'].append(it['id']); srcs['code'].append(it['code']); srcs['sha256'].append(sha(code_b))
        srcs['source'].append(it['source']); srcs['source_revision'].append(it['source_revision'])
        dinfo = {}
        for cm in r.get('cmds') or []:
            if not cm or not cm.get('decl_name'):
                continue
            sig = slice_bytes(code_b, cm.get('sig_span')); val = slice_bytes(code_b, cm.get('val_span'))
            d = dict(decl_kind=cm.get('decl_kind'), decl_span=cm.get('decl_span'),
                     decl_sig_sha256=sha(re.sub(rb'\s+', b' ', sig).strip()) if sig is not None else None,
                     decl_body_sha256=sha(re.sub(rb'\s+', b' ', val).strip()) if val is not None else None)
            dinfo[cm['decl_name']] = d
            decls['proof_id'].append(it['id']); decls['parent_id'].append(it['parent_id'])
            decls['decl_name'].append(cm['decl_name']); decls['decl_kind'].append(d['decl_kind'])
            decls['is_main'].append(cm['decl_name'] == main)
            decls['decl_start_byte'].append(cm['decl_span'][0]['byte'] if cm.get('decl_span') else None)
            decls['decl_end_byte'].append(cm['decl_span'][1]['byte'] if cm.get('decl_span') else None)
            decls['decl_sig_sha256'].append(d['decl_sig_sha256']); decls['decl_body_sha256'].append(d['decl_body_sha256'])
        for st, cls, tac, p1 in A:
            d = dinfo.get(st['decl'], {})
            ok11, why = v11_ok(st, cls, tac)
            if not ok11:
                C['v11_drop_' + why] += 1
            rows['atom_v11'].append(ok11); rows['pilot1_keep'].append(p1)
            C['pilot1_keep_' + str(p1)] += 1
            rows['is_original'].append(st['original']); rows['is_substantive'].append(st.get('substantive'))
            rows['used_constants'].append(st.get('used_constants') or [])
            rows['decl_kind'].append(d.get('decl_kind'))
            rows['decl_start_byte'].append(d['decl_span'][0]['byte'] if d.get('decl_span') else None)
            rows['decl_end_byte'].append(d['decl_span'][1]['byte'] if d.get('decl_span') else None)
            rows['decl_sig_sha256'].append(d.get('decl_sig_sha256')); rows['decl_body_sha256'].append(d.get('decl_body_sha256'))
            rows['ordinal'].append(st['ord'])
            rows['source'].append(it['source']); rows['source_revision'].append(it['source_revision'])
            rows['source_licence'].append(it['source_licence']); rows['parent_id'].append(it['parent_id'])
            rows['family_id'].append(it['family_id']); rows['family_method'].append(it['family_method'])
            rows['proof_id'].append(it['id']); rows['file'].append(it['id'] + '.lean'); rows['decl'].append(st['decl'])
            rows['start_line'].append(st['start']['line']); rows['start_col'].append(st['start']['column'])
            rows['end_line'].append(st['end']['line']); rows['end_col'].append(st['end']['column'])
            rows['start_byte'].append(st['start']['byte']); rows['end_byte'].append(st['end']['byte'])
            rows['kind'].append(st['kind']); rows['atom_class'].append(cls); rows['tactic'].append(tac)
            rows['tactic_source'].append(st['text'])
            rows['goals_before'].append(st['goals_before']); rows['goals_after'].append(st['goals_after'])
            region = 'solution' if (main and st['decl'] == main) else 'pre-solution'
            rows['region'].append(region); rows['region_method'].append('elaborated_decl_name')
            rows['toolchain'].append(TOOLCHAIN); rows['mathlib_rev'].append(MATHLIB)
            rows['proof_origin'].append(it.get('proof_origin') or ('migrated' if it.get('migrated') else 'upstream'))
            rows['migrated'].append(bool(it.get('migrated', False))); rows['migration_note'].append(it.get('migration_note', ''))
            rows['tracer_rev'].append(TRACER_REV); rows['atom_rev'].append(ATOM_REV)
            rows['norm_statement_sha256'].append(it.get('norm_statement_sha256', ''))
            rows['statement_match'].append(it.get('statement_match'))
            rows['subject'].append(it.get('subject'))
            rows['placeholder_def'].append(it.get('placeholder_def')); rows['n_local_defs'].append(it.get('n_local_defs'))
            rows['selection_rank'].append(it.get('selection_rank'))
            C['region_' + region] += 1
            g = '\n'.join(st['goals_before'])
            C['sup_chars'] += len(tac) + 1; C['total_chars'] += len(g) + len(tac)
            for L in (1200, 2400, 4096):
                if len(g) > L:
                    C[f'state_gt{L}'] += 1
    fitems.close()
    for name, tab in (('rows', rows), ('sources', srcs), ('decls', decls)):
        if tab:
            pq.write_table(pa.table(dict(tab)), f'{OUT}/{name}-{TASK}.parquet', compression='zstd')
    return C
