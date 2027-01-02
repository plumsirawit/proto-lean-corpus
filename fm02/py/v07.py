"""FormalMath-02 v0.7 production (schema v1.0): prep, compare (sharded), stratified driver-v2 sample, package, check.

Builds on v07_pilot.py (linearizer, serializer, envinv). Fixes from Apex's driver-v2 preflight (2 Jan):
  * trajectory_id / proof_id include the command index (`<file>::c<cmd>:<decl>::seg<k>`), asserted unique;
  * segments end at closure; actions after closure never enter a trajectory (v07_pilot.segments);
  * driver_v2_input.jsonl is a seeded stratified sample (strata 1 / 2-3 / 4-7 / 8+, per set).

usage:
  v07.py prep OUT_ITEMS.jsonl SPEC [SPEC ...]
        SPEC = name|sources[,sources...]|decls[,decls...]|statements[,...]|licence|filter
        licence: SPDX id, or bysource=<source>:<SPDX>;<source>:<SPDX>
        filter: all | eligible=<parquet with proof_id> | sample=<N>, optionally +disjoint=<parquet,...> (asserted)
  v07.py compare LIN_DIR REPLAY_DIR ENV.json OUT_DIR        -> proofs/steps/replay parquet, metrics.json
  v07.py sample  LIN_DIR OUT_DIR ENV.json PER_STRATUM          -> driver_v2_input.jsonl (stratified)
  v07.py package OUT_DIR PKG_DIR NAME LICENCE [extra=path ...] -> manifest.json + SHA256SUMS
"""
import sys, os, re, json, glob, random, hashlib, collections, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v07_pilot import (sha, ser_state, pp_failed, read_jsonl_zst, by_decl, cmd_lines, WRAP, SER, DRIVER_IFACE, ALLOWED_AX)

SCHEMA = 'lvr-v07-trajectory-1.0'
TOOLCHAIN = 'leanprover/lean4:v4.37.0-rc2'
MATHLIB = '0c200c9b54fe785fbaeea52be8f47c60245788bc'


def pid_of(file_id, d):
    return f"{file_id}::c{d['cmd']}:{d['decl']}"


def stratum(n):
    return '1' if n == 1 else ('2-3' if n <= 3 else ('4-7' if n <= 7 else '8+'))


# ---------------------------------------------------------------- prep
def prep(out, specs):
    import pyarrow.parquet as pq
    items = {}
    C = collections.Counter()
    for spec in specs:
        name, srcs, decls, stmts, lic, filt = spec.split('|')
        main, parent = {}, {}
        for f in decls.split(','):
            for r in pq.read_table(f, columns=['proof_id', 'decl_name', 'is_main', 'parent_id']).to_pylist():
                if r['is_main']:
                    main[r['proof_id']] = r['decl_name']
                parent.setdefault(r['proof_id'], r['parent_id'])
        fam, norm, wb, wbl = {}, {}, {}, {}
        for f in stmts.split(','):
            if not f:
                continue
            cols = ['parent_id', 'family_id', 'norm_sha256'] + (['wb_names'] if 'wb_names' in pq.read_schema(f).names else [])
            for r in pq.read_table(f, columns=cols).to_pylist():
                fam[r['parent_id']] = r['family_id']; norm[r['parent_id']] = r['norm_sha256']; wb[r['parent_id']] = bool(r.get('wb_names'))
                if r.get('wb_names'):
                    wbl[r['parent_id']] = list(r['wb_names'])
        rows = {}
        for f in srcs.split(','):                      # later package overrides earlier for the same proof id
            for r in pq.read_table(f, columns=['proof_id', 'code', 'sha256', 'source', 'source_revision']).to_pylist():
                rows[r['proof_id']] = r
        t = [r for r in rows.values() if 'native_decide' not in r['code']]
        meta, allow, rec, plic, lmap = {}, None, {}, None, None
        for ff in filt.split('+')[1:]:
            k, v = ff.split('=', 1)
            if k == 'disjoint':                           # hard guard, e.g. disjoint=<cc-by_sa sources.parquet,...>
                bad = set()
                for f in v.split(','):
                    bad |= set(pq.read_table(f, columns=['proof_id']).column(0).to_pylist())
                hit = sum(r['proof_id'] in bad for r in t)
                assert hit == 0, f'{hit} proof ids also in {ff}'
                C[name + '_disjoint_checked_against'] = len(bad)
            elif k == 'rowsmeta':                         # per-proof licence / migrated / wb_name from the v0.6.1 rows shards
                import pyarrow as pa
                for f in sorted(glob.glob(v)):
                    have = pq.read_schema(f).names
                    cols = ['proof_id'] + [c for c in ('licence', 'migrated', 'wb_name') if c in have]
                    g = pq.read_table(f, columns=cols).group_by('proof_id').aggregate([(c, 'distinct') for c in cols[1:]])
                    for r in g.to_pylist():
                        m = meta.setdefault(r['proof_id'], collections.defaultdict(set))
                        for c in cols[1:]:
                            m[c].update(x for x in r[c + '_distinct'])
                C[name + '_rowsmeta_proofs'] = len(meta)
            elif k == 'allow':                            # hard guard: every resolved licence must be in this set
                allow = set(v.split('^'))                    # '^'-separated (licence strings contain ';')
            elif k == 'receipts':                         # migration receipts (v0.6.1 jsonl), keyed by proof_id
                for f in v.split(','):
                    with open(f, 'rb') as fh:
                        for line in fh:
                            j = json.loads(line)
                            rec[j['proof_id']] = dict(receipt_file=os.path.basename(os.path.dirname(f)) + '/' + os.path.basename(f),
                                                      receipt_line_sha256=sha(line.rstrip(b'\n')), original_id=j.get('original_id'),
                                                      statement_changed=j.get('statement_changed'))
                C[name + '_receipts_read'] = len(rec)
            else:
                raise AssertionError(ff)
        filt = filt.split('+')[0]
        C[name + '_native_decide_dropped'] = len(rows) - len(t)
        if filt.startswith('eligible='):
            E = pq.read_table(filt.split('=', 1)[1]); col = 'proof_id' if 'proof_id' in E.column_names else 'id'
            el = set(E.column(col).to_pylist()); t = [r for r in t if r['proof_id'] in el]
        elif filt.startswith('sample='):
            t.sort(key=lambda r: r['proof_id']); random.Random(437).shuffle(t); t = t[:int(filt.split('=', 1)[1])]
        for r in sorted(t, key=lambda r: r['proof_id']):
            p = parent.get(r['proof_id'])
            L = lic
            if lic.startswith('bysource='):          # bysource=srcA:MIT;srcB:Apache-2.0 (from the v0.6.1 manifest)
                L = dict(x.split(':', 1) for x in lic.split('=', 1)[1].split(';'))[r['source']]
            elif lic.startswith('text='):            # verbatim licence string; '^' stands for '|' (spec separator)
                L = lic[5:].replace('^', '|')
            elif lic.startswith('wbnames='):         # wbnames=<no Workbook statement>^<Workbook statement> (STP, v0.6.1 rule)
                L = lic.split('=', 1)[1].split('^')[1 if wb.get(p) else 0]
            elif lic.startswith('map='):              # per-proof licence from the original lane items (custody archive), code hash bound
                if lmap is None:
                    lmap, lsha = {}, collections.defaultdict(set)
                    for l in open(lic.split('=', 1)[1]):
                        j = json.loads(l); lmap[j['id']] = j; lsha[j['code_sha256']].add(j['source_licence'])
                cs = sha(r['code'].encode()); m = lmap.get(r['proof_id'])
                if m is not None and m['code_sha256'] == cs:
                    L = m['source_licence']; C[name + '_licence_by_id'] += 1
                else:                                 # re-numbered package (e.g. stp2:<n>): match the lane item by exact code bytes
                    ls = lsha.get(cs, set()); assert len(ls) == 1, ('lane code match', r['proof_id'], ls)
                    L = next(iter(ls)); C[name + '_licence_by_code_sha256'] += 1
                if meta and r['proof_id'] in meta and meta[r['proof_id']].get('licence'):   # cross-check the v0.6.1 rows licence
                    assert meta[r['proof_id']]['licence'] == {L}, (r['proof_id'], L, meta[r['proof_id']]['licence'])
                    C[name + '_licence_rows_agree'] += 1
            elif lic == 'rows':                       # per-proof licence from the rows shards (exactly one per proof)
                if r['proof_id'] in meta:
                    ls = meta[r['proof_id']]['licence']
                else:                                 # proof without step rows: the statement licence of its parent's other proofs
                    if plic is None:
                        plic = collections.defaultdict(set)
                        for q, m in meta.items():
                            if parent.get(q) is not None:
                                plic[parent[q]] |= m['licence']
                    ls = plic.get(p, set()); C[name + '_licence_from_parent'] += 1
                assert len(ls) == 1, (r['proof_id'], p, ls); L = next(iter(ls))
            if allow is not None:
                assert L in allow, (r['proof_id'], L)
            C[f'{name}_licence={L}'] += 1
            extra = {}
            if meta:
                mr = meta.get(r['proof_id'], {}); C[name + '_no_rows'] += not mr
                mg = mr.get('migrated')
                if mg:
                    assert len(mg) == 1, (r['proof_id'], mg); extra['migrated'] = bool(next(iter(mg)))
                    C[f'{name}_migrated={extra["migrated"]}'] += 1
                wn = sorted(x for x in mr.get('wb_name', ()) if x)
                if wn:
                    extra['wb_name'] = wn[0] if len(wn) == 1 else wn; C[name + '_with_wb_name'] += 1
            if wbl.get(p):
                extra['wb_names'] = wbl[p]
            if r['proof_id'] in rec:
                extra['migration'] = rec[r['proof_id']]; C[name + '_with_receipt'] += 1
            items[r['proof_id']] = dict(id=r['proof_id'], code=r['code'], source_file_sha256=r['sha256'], source=r['source'],
                                        source_revision=r['source_revision'], source_licence=L, theorem=main.get(r['proof_id']),
                                        parent_id=p, family_id=fam.get(p), norm_statement_sha256=norm.get(p),
                                        family_method='v061_package', pilot_set=name, **extra)
        C[name] = len(t)
    with open(out, 'w') as f:
        for it in items.values():
            f.write(json.dumps(it, ensure_ascii=False) + '\n')
    print(json.dumps(dict(C)))


# ---------------------------------------------------------------- compare (sharded by replay raw file)
def compare(lin_dir, replay_dir, env_json, out_dir):
    import pyarrow as pa, pyarrow.parquet as pq
    os.makedirs(out_dir, exist_ok=True)
    env = json.load(open(env_json))
    drv_sha = os.environ.get('FM02_TRACER_SHA256', ''); adapter_sha = sha(open(__file__, 'rb').read())
    run_id = os.environ.get('FM02_RUN_ID', 'run-0'); tracer_rev = os.environ.get('FM02_TRACER_REV', '')
    C = collections.Counter(); strata = collections.defaultdict(collections.Counter)
    # part files: unified schema at the end (a part may infer null types). Rows are buffered and flushed every FLUSH
    # rows, and parts live in node-local $TMPDIR (2 Jan: one part per file per table put ~94k files on $SCRATCH).
    parts = collections.defaultdict(list); buf = collections.defaultdict(list); FLUSH = 100000
    pdir = os.path.join(os.environ.get('TMPDIR') or out_dir, 'v07parts'); os.makedirs(pdir, exist_ok=True)

    def flush(name):
        if buf[name]:
            p = f'{pdir}/{name}-{len(parts[name]):05d}.parquet'
            pq.write_table(pa.Table.from_pylist(buf[name]), p, compression='zstd'); parts[name].append(p); buf[name] = []

    def writer(name, rows):
        buf[name].extend(rows)
        if len(buf[name]) >= FLUSH:
            flush(name)

    seen_tid, seen_pid = set(), set()

    def process(ex, r):
        proofs_t, steps_t, replay_t = [], [], []
        by_start = collections.defaultdict(list)
        if r is not None:
            for s in r.get('steps') or []:
                if s.get('original') and s['kind'] not in WRAP:
                    by_start[s['start']['byte']].append(s)
        rax = {d['name']: d for d in (r or {}).get('decls') or []}
        base = dict(source=ex['source'], source_revision=ex['source_revision'], source_licence=ex.get('source_licence'),
                    parent_id=ex.get('parent_id'), family_id=ex.get('family_id'), pilot_set=ex['pilot_set'])
        if ex.get('migrated') is not None:                 # Wave B / Goedel-V2: lock section 7 migration flag
            base['migrated'] = ex['migrated']
        if ex.get('is_module') is not None:                # Wave B: module-system header flag
            base.update(is_module=ex['is_module'], module_name=ex.get('module_name'))
        for k in ('wb_name', 'wb_names'):                  # Goedel-V2: former wb:<name> parent (statement lineage is parent_id stmt:)
            if ex.get(k) is not None:
                base[k] = ex[k] if isinstance(ex[k], list) else [ex[k]]
        for d in ex['decls']:
            pid = pid_of(ex['id'], d)
            assert pid not in seen_pid, f'duplicate proof_id {pid}'
            seen_pid.add(pid)
            ax = d.get('axioms')
            closure = 'verified' if ax is not None and set(ax) <= ALLOWED_AX else ('rejected' if ax is not None else 'unavailable')
            vs = d['val_span']
            proofs_t.append(dict(proof_id=pid, file_proof_id=ex['id'], **base, norm_statement_sha256=ex.get('norm_statement_sha256'),
                                 source_ref=json.dumps(ex['source_ref'], sort_keys=True), source_ref_sha256=ex['source_ref_sha256'],
                                 source_file_sha256=ex['source_file_sha256'], constructed_file_sha256=ex['flat_sha256'],
                                 decl_name=d['decl'], command_index=d['cmd'], decl_kind=d['decl_kind'], is_main=d['is_main'],
                                 decl_span=[d['decl_span'][0]['byte'], d['decl_span'][1]['byte']] if d.get('decl_span') else None,
                                 signature_span=[d['sig_span'][0]['byte'], d['sig_span'][1]['byte']] if d.get('sig_span') else None,
                                 proof_span=[vs[0]['byte'], vs[1]['byte']], source_lean_commit='v4.37.0-rc2', mathlib_commit=MATHLIB,
                                 environment_inventory_sha256=env['environment_inventory_sha256'],
                                 transitive_axioms=sorted(ax) if ax else [], closure_status=closure,
                                 linearization=d.get('exclusion') or 'linearized'))
            if d.get('exclusion'):
                continue
            acts, segs = d['actions'], d['segments']
            offs = d.get('flat_action_offsets_tracer') or []
            observed = []
            for k in range(len(acts)):
                cand = by_start.get(offs[k]) if k < len(offs) else None
                observed.append(min(cand, key=lambda s: (-(s['end']['byte'] - s['start']['byte']), s['ord'])) if cand else None)
            rcm = ((r or {}).get('cmds') or [])
            rcm = rcm[d['cmd']] if d['cmd'] < len(rcm) else None
            rd = by_decl(rax, d['decl'], cmd_lines(rcm))
            rclosure = rd is not None and not rd.get('bad_axioms') and r is not None
            seg_of = {}
            for si, seg in enumerate(segs):
                tid = f'{pid}::seg{si}'
                assert tid not in seen_tid, f'duplicate trajectory_id {tid}'
                seen_tid.add(tid)
                for j, ai in enumerate(seg):
                    seg_of[ai] = (tid, j)
                n = len(seg)
                closed = ser_state(acts[seg[-1]]['full_after']) == []
                assert all(ser_state(acts[ai]['full_after']) != [] for ai in seg[:-1]), f'premature closure in {tid}'
                expected_terminal = 'closed' if closed else 'open_segment'
                status, fm, fclass, matched = 'passed', None, None, 0
                if r is None:
                    status, fclass = 'missing', 'transport'
                elif r.get('exception') and 'stall' in str(r.get('exception')):
                    status, fclass = 'timeout', 'elaboration'
                else:
                    o0 = observed[seg[0]]
                    if o0 is None or ser_state(o0.get('goals_before')) != ser_state(acts[seg[0]]['full_before']):
                        status, fclass, fm = 'failed', ('header' if o0 is None else 'state'), 0
                    else:
                        for j, ai in enumerate(seg):
                            o = observed[ai]
                            if o is None:
                                status, fclass, fm = 'failed', 'step', j; break
                            if ser_state(o.get('goals_after')) != ser_state(acts[ai]['full_after']):
                                status, fclass, fm = 'failed', 'state', j; break
                            matched += 1
                        if status == 'passed' and closed and not rclosure:
                            status, fclass = 'failed', 'closure'
                Lb = stratum(n)
                strata[(ex['pilot_set'], Lb)][status] += 1
                replay_t.append(dict(trajectory_id=tid, proof_id=pid, pilot_set=ex['pilot_set'], run_id=run_id, attempt=0,
                                     driver_name='fm02trace', driver_sha256=drv_sha, adapter_sha256=adapter_sha,
                                     state_serializer_version=SER, replay_environment_sha256=env['replay_environment_sha256'],
                                     environment_inventory_sha256=env['environment_inventory_sha256'],
                                     constructed_file_sha256=ex['flat_sha256'],
                                     prefix_end_byte=(d.get('flat_action_offsets') or [None] * (seg[0] + 1))[seg[0]],
                                     action_sequence_sha256=sha(json.dumps([acts[ai]['text'] for ai in seg], ensure_ascii=False)),
                                     expected_terminal=expected_terminal, status=status, tested_steps=n, matched_steps=matched,
                                     first_mismatch_step=fm, failure_class=fclass, length_stratum=Lb,
                                     elapsed_ms=int((r or {}).get('ms') or 0)))
            region = 'solution' if d['is_main'] else 'pre-solution'
            for k, a in enumerate(acts):
                tid, j = seg_of.get(k, (None, None))
                proj = 'unbound' if (a['unbound'] or a.get('after_closure')) else a['projection_status']
                steps_t.append(dict(proof_id=pid, **base, region=region, command_index=a['command_index'], event_index=a['event_index'],
                                    in_trajectory=tid is not None, trajectory_id=tid, step_index=j,
                                    previous_step_index=(j - 1 if j else None) if tid else None,
                                    observation_role='action', after_closure=bool(a.get('after_closure')),
                                    source_action_span=a['src_span'], source_action_sha256=sha(a['text']), tactic=a['text'],
                                    action_kind=a['action_kind'], is_compound=a['is_compound'], is_shortened_head=a['is_shortened_head'],
                                    has_nested_by=a['has_nested_by'], projection_status=proj,
                                    goals_before=ser_state(a['full_before']), goals_after=ser_state(a['full_after']),
                                    goals_before_ids=a['ids_before'], goals_after_ids=a['ids_after'],
                                    focused_before_id=a['ids_before'][0] if a['ids_before'] else None,
                                    focused_after_id=a['ids_after'][0] if a['ids_after'] else None,
                                    goal_count_before=len(a['full_before']) if a['full_before'] is not None else None,
                                    goal_count_after=len(a['full_after']) if a['full_after'] is not None else None,
                                    goals_before_pp_failed=a['pp_failed_before'], goals_after_pp_failed=a['pp_failed_after'],
                                    focus_evidence='native_ids' if a['ids_before'] is not None else 'unknown',
                                    toolchain=TOOLCHAIN, mathlib_rev=MATHLIB, tracer_rev=tracer_rev))
                C['steps_in_trajectory' if tid else 'actions_outside_trajectory'] += 1
                if tid and a['action_kind'] == 'head' and proj != 'rewritten':
                    C['CHECK_unbound_head_in_trajectory'] += 1
                if a['action_kind'] in ('compound_line', 'compound_block') and not a['is_compound']:
                    C['CHECK_compound_unflagged'] += 1
            for o in d.get('observations') or []:
                gb, ga = o.get('goals_before'), o.get('goals_after')
                steps_t.append(dict(proof_id=pid, **base, region=region, command_index=o['command_index'], event_index=o['event_index'],
                                    in_trajectory=False, trajectory_id=None, step_index=None, previous_step_index=None,
                                    observation_role=o['role'], after_closure=False, source_action_span=o['src_span'],
                                    source_action_sha256=sha(o['text']) if o.get('text') is not None else None, tactic=o.get('text'),
                                    action_kind='focus' if o['role'] == 'focus' else None, is_compound=None, is_shortened_head=None,
                                    has_nested_by=None, projection_status=None,
                                    goals_before=ser_state(gb), goals_after=ser_state(ga), goals_before_ids=None, goals_after_ids=None,
                                    focused_before_id=None, focused_after_id=None,
                                    goal_count_before=len(gb) if gb is not None else None, goal_count_after=len(ga) if ga is not None else None,
                                    goals_before_pp_failed=pp_failed(gb), goals_after_pp_failed=pp_failed(ga), focus_evidence='local_scope',
                                    toolchain=TOOLCHAIN, mathlib_rev=MATHLIB, tracer_rev=tracer_rev))
                C['observations'] += 1
        writer('proofs', proofs_t); writer('steps', steps_t); writer('replay', replay_t)

    # replay raw files are processed in groups under a compressed-byte budget; records are held as text lines (about 10x
    # the compressed size) and parsed only when used. Within a group the earliest file wins, as across groups.
    def ex_id(line):                                   # lines are bytes; linearize writes id as the first key
        if line.startswith(b'{"id": "'):
            i = line.find(b'"', 8)
            if i > 0 and b'\\' not in line[8:i]:
                return line[8:i].decode('utf-8')
        return json.loads(line)['id']
    budget = int(float(os.environ.get('FM02_CMP_GROUP_BYTES', '4e8')))
    groups, cur, sz = [], [], 0
    for path in sorted(glob.glob(f'{replay_dir}/raw-*.jsonl.zst')):
        s_ = os.path.getsize(path)
        if cur and sz + s_ > budget:
            groups.append(cur); cur, sz = [], 0
        cur.append(path); sz += s_
    if cur:
        groups.append(cur)
    C['compare_groups'] = len(groups)
    done = set()
    for grp in groups:
        obsd = {}
        for path in grp:
            local = {}
            for line in read_jsonl_zst(path):
                try:
                    rid = json.loads(line)['id']
                except ValueError:
                    continue
                local[rid[:-5] if rid.endswith('#flat') else rid] = line
            for k, v in local.items():
                obsd.setdefault(k, v)
            del local
        for line in read_jsonl_zst(f'{lin_dir}/expected.jsonl.zst'):
            eid = ex_id(line)
            if eid in obsd and eid not in done:
                process(json.loads(line), json.loads(obsd[eid])); done.add(eid)
        del obsd
    for line in read_jsonl_zst(f'{lin_dir}/expected.jsonl.zst'):   # files with no replay record (no linearized decl, or missing)
        ex = json.loads(line)
        if ex['id'] not in done:
            process(ex, None); done.add(ex['id'])
    for name in list(buf):
        flush(name)
    for name, ps in parts.items():
        sch = pa.unify_schemas([pq.read_schema(p) for p in ps], promote_options='permissive')
        with pq.ParquetWriter(f'{out_dir}/{name}.parquet', sch, compression='zstd') as w:
            for p in ps:
                t = pq.read_table(p)
                w.write_table(t.select(sch.names).cast(sch) if t.schema != sch else t)
    shutil.rmtree(pdir)
    M = dict(schema=SCHEMA, counters=dict(C), n_trajectories=len(seen_tid), n_proofs=len(seen_pid),
             strata={f'{a}|{b}': dict(v) for (a, b), v in sorted(strata.items())})
    for s in sorted({a for a, _ in strata} | {'all'}):
        c = collections.Counter()
        for (a, b), v in strata.items():
            if b == '8+' and (s == 'all' or a == s):
                c.update(v)
        tot = sum(c.values())
        M[f'cold_replay_8plus_{s}'] = dict(total=tot, rate=round(c['passed'] / tot, 4) if tot else None, by_status=dict(c))
    json.dump(M, open(f'{out_dir}/metrics.json', 'w'), indent=1)
    print(json.dumps(M, indent=1))


# ---------------------------------------------------------------- stratified driver-v2 sample
def sample(lin_dir, out_dir, env_json, per_stratum):
    env = json.load(open(env_json)); per_stratum = int(per_stratum)
    cands = collections.defaultdict(list)          # (set, stratum) -> [(file_id, decl_idx, seg_idx)]
    for line in read_jsonl_zst(f'{lin_dir}/expected.jsonl.zst'):
        ex = json.loads(line)
        for di, d in enumerate(ex['decls']):
            if d.get('exclusion'):
                continue
            for si, seg in enumerate(d['segments']):
                cands[(ex['pilot_set'], stratum(len(seg)))].append((ex['id'], di, si))
    pick = set(); C = {}
    for k in sorted(cands):
        L = sorted(cands[k]); random.Random(437).shuffle(L); pick.update(L[:per_stratum]); C[f'{k[0]}|{k[1]}'] = [min(per_stratum, len(L)), len(L)]
    want = {p[0] for p in pick}
    flats = {}
    for l in open(f'{lin_dir}/flat_items.jsonl'):
        it = json.loads(l)
        if it['id'][:-5] in want:
            flats[it['id'][:-5]] = it['code'].encode()
    n = 0; tids = set()
    with open(f'{out_dir}/driver_v2_input.jsonl', 'w') as f:
        for line in read_jsonl_zst(f'{lin_dir}/expected.jsonl.zst'):
            ex = json.loads(line)
            if ex['id'] not in want:
                continue
            fb = flats[ex['id']]
            for di, d in enumerate(ex['decls']):
                if d.get('exclusion'):
                    continue
                acts, offs, ends = d['actions'], d['flat_action_offsets'], d['flat_action_ends']
                for si, seg in enumerate(d['segments']):
                    if (ex['id'], di, si) not in pick:
                        continue
                    tid = f"{pid_of(ex['id'], d)}::seg{si}"
                    assert tid not in tids; tids.add(tid)
                    pre = fb[:offs[seg[0]]]
                    closed = ser_state(acts[seg[-1]]['full_after']) == []
                    init = ser_state(acts[seg[0]]['full_before'])
                    assert init != [], f'open-initial segment {tid}'
                    rec = dict(schema=DRIVER_IFACE, trajectory_id=tid, pilot_set=ex['pilot_set'], length_stratum=stratum(len(seg)),
                               environment_inventory_sha256=env['environment_inventory_sha256'],
                               replay_environment_sha256=env['replay_environment_sha256'],
                               source_ref=ex['source_ref'], source_ref_sha256=ex['source_ref_sha256'], source_file_sha256=ex['flat_sha256'],
                               prefix_utf8=pre.decode('utf-8'), prefix_source_sha256=sha(pre), expected_initial_goals=init,
                               actions=[dict(step_index=j, action_utf8=fb[offs[ai]:ends[ai]].decode('utf-8'),
                                             expected_goals_after=ser_state(acts[ai]['full_after'])) for j, ai in enumerate(seg)],
                               state_serializer_version=SER, expected_terminal='closed' if closed else 'open_segment')
                    if ex.get('is_module') is not None:        # Wave B: module-system header (Apex's adapter) + migration flag
                        rec.update(is_module=ex['is_module'], module_name=ex.get('module_name'), migrated=ex.get('migrated'))
                    elif ex.get('migrated') is not None:
                        rec['migrated'] = ex['migrated']
                    for a in rec['actions']:
                        a['action_sha256'] = sha(a['action_utf8'])
                    f.write(json.dumps(rec, ensure_ascii=False) + '\n'); n += 1
    assert n == len(tids)
    json.dump(dict(records=n, per_stratum=per_stratum, seed=437, strata_sampled_of_total=C), open(f'{out_dir}/driver_v2_sample.json', 'w'), indent=1)
    print('driver_v2 sample records', n, json.dumps(C))


# ---------------------------------------------------------------- package
def package(out_dir, pkg_dir, name, licence, extras):
    import pyarrow.parquet as pq
    os.makedirs(pkg_dir, exist_ok=True)
    files = ['proofs.parquet', 'steps.parquet', 'replay.parquet', 'metrics.json', 'driver_v2_input.jsonl', 'driver_v2_sample.json']
    for f in files:
        shutil.copy2(f'{out_dir}/{f}', f'{pkg_dir}/{f}')
    for e in extras:
        src, dst = e.split('=', 1) if '=' in e else (e, os.path.basename(e))
        shutil.copy2(src, f'{pkg_dir}/{dst}'); files.append(dst)
    M = json.load(open(f'{out_dir}/metrics.json'))
    P = pq.read_table(f'{pkg_dir}/proofs.parquet', columns=['proof_id', 'file_proof_id', 'closure_status', 'linearization', 'source'])
    R = pq.read_table(f'{pkg_dir}/replay.parquet', columns=['trajectory_id', 'status'])
    S = pq.read_table(f'{pkg_dir}/steps.parquet', columns=['in_trajectory', 'trajectory_id'])
    tids = R.column('trajectory_id').to_pylist()
    assert len(set(tids)) == len(tids), 'trajectory_id not unique'
    pids = P.column('proof_id').to_pylist(); assert len(set(pids)) == len(pids), 'proof_id not unique'
    st_t = {t for t in S.column('trajectory_id').to_pylist() if t is not None}
    assert st_t == set(tids), 'steps/replay trajectory sets differ'
    man = dict(name=name, schema=SCHEMA, screening_status='pending', licence=licence, producer='FormalMath-02 (Boulder)',
               toolchain=TOOLCHAIN, mathlib=MATHLIB, state_serializer_version=SER,
               sources=sorted(set(P.column('source').to_pylist())),
               counts=dict(files=len(set(P.column('file_proof_id').to_pylist())), declarations=len(pids),
                           linearized=sum(1 for x in P.column('linearization').to_pylist() if x == 'linearized'),
                           closure=dict(collections.Counter(P.column('closure_status').to_pylist())),
                           trajectories=len(tids), replay=dict(collections.Counter(R.column('status').to_pylist())),
                           steps_rows=S.num_rows, steps_in_trajectory=sum(S.column('in_trajectory').to_pylist())),
               cold_replay_8plus={k: v for k, v in M.items() if k.startswith('cold_replay_8plus')},
               checks={k: v for k, v in M['counters'].items() if k.startswith('CHECK')} or 'all zero',
               files=files)
    json.dump(man, open(f'{pkg_dir}/manifest.json', 'w'), indent=1)
    with open(f'{pkg_dir}/SHA256SUMS', 'w') as f:
        for fn in sorted(files + ['manifest.json']):
            f.write(f"{sha(open(f'{pkg_dir}/{fn}', 'rb').read())}  {fn}\n")
    print(json.dumps(man, indent=1))


if __name__ == '__main__':
    cmd, a = sys.argv[1], sys.argv[2:]
    if cmd == 'prep':
        prep(a[0], a[1:])
    elif cmd == 'compare':
        compare(*a[:4])
    elif cmd == 'sample':
        sample(*a[:4])
    elif cmd == 'package':
        package(a[0], a[1], a[2], a[3], a[4:])
