#!/usr/bin/env python3
"""Public Lean 4.37 same-command kernel-ordering witness; no admission."""
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import subprocess
import time

PREFIX_ACCEPT = 'EFAST_II_TARGET_ACCEPT '
PREFIX_HOLD = 'EFAST_II_TARGET_HOLD '
NAMESPACE = 'EFastIITargetOrderingFixture.'
NAMES = [NAMESPACE + name for name in ('first', 'second', 'forward', 'later', 'self')]
EXPECTED = [
    ('accept', 'first', [NAMES[0]]),
    ('accept', 'second', [NAMES[1]]),
    ('hold', 'duplicate', [NAMES[0]]),
    ('hold', 'forward', [NAMES[2]]),
    ('accept', 'later', [NAMES[3]]),
    ('hold', 'self', [NAMES[4]]),
]
# Observed Lean 4.37.0-rc2 adverse behavior: failed addDecl attempts for forward
# and self references threw but still added their names to the environment.
# Membership is therefore evidence of poisoning, never proof of acceptance.
HELD_DELTAS = {'duplicate': frozenset(), 'forward': frozenset({NAMES[2]}),
               'self': frozenset({NAMES[4]})}
CUTOFF = datetime.datetime.fromisoformat('2026-12-26T00:35:11+00:00')


def sha_bytes(value):
    return hashlib.sha256(value).hexdigest()


def sha(path):
    return sha_bytes(Path(path).read_bytes())


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def parse_utc(value):
    match = re.fullmatch(r'(.+T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})', value)
    if not match:
        raise ValueError('invalid UTC timestamp')
    base, fraction, zone = match.groups()
    if fraction:
        base += '.' + fraction[:6].ljust(6, '0')
    return datetime.datetime.fromisoformat(base + ('+00:00' if zone == 'Z' else zone))


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON key')
        result[key] = value
    return result


def parse_output(stdout):
    records = []
    for line in stdout.splitlines():
        if line.startswith(PREFIX_ACCEPT):
            kind, raw = 'accept', line[len(PREFIX_ACCEPT):]
        elif line.startswith(PREFIX_HOLD):
            kind, raw = 'hold', line[len(PREFIX_HOLD):]
        else:
            continue
        row = json.loads(raw, object_pairs_hook=unique_object)
        if type(row) is not dict:
            raise ValueError('record is not an object')
        row['kind'] = kind
        records.append(row)
    return records


def present(row, key):
    value = row[key]
    if type(value) is not list:
        raise ValueError('membership is not a list')
    membership = dict(value)
    if set(membership) != set(NAMES) or len(membership) != len(NAMES):
        raise ValueError('membership coverage')
    if not all(type(present) is bool for present in membership.values()):
        raise ValueError('membership value')
    return {name for name, found in membership.items() if found}


def check_records(records):
    if len(records) != len(EXPECTED):
        raise ValueError('record count')
    previous = set()
    ordinal = 0
    normalized = []
    held_changes = {}
    for row, (kind, label, names) in zip(records, EXPECTED):
        if set(row) != {'kind', 'label', 'names', 'beforeKnown', 'afterKnown'} | (
                {'ordinal'} if kind == 'accept' else set()):
            raise ValueError('record schema')
        if row['kind'] != kind or row['label'] != label or row['names'] != names:
            raise ValueError('record order or identity')
        before, after = present(row, 'beforeKnown'), present(row, 'afterKnown')
        if before != previous:
            raise ValueError('pre-attempt environment')
        if kind == 'accept':
            if row['ordinal'] != ordinal or type(row['ordinal']) is not int:
                raise ValueError('witnessed acceptance order')
            if after != previous | set(names):
                raise ValueError('acceptance membership')
            ordinal += 1
        else:
            if after != previous | HELD_DELTAS[label]:
                raise ValueError('held membership transition')
            held_changes[label] = sorted(after - before)
        previous = after
        normalized.append({'kind': kind, 'label': label, 'names': names,
                           'ordinal': row.get('ordinal'),
                           'before_present': sorted(before), 'after_present': sorted(after)})
    if ordinal != 3 or previous != set(NAMES):
        raise ValueError('final environment or acceptance count')
    return {'accepted': 3, 'held': 3, 'next_ordinal': ordinal,
            'final_present': sorted(previous),
            'accepted_present': sorted({NAMES[0], NAMES[1], NAMES[3]}),
            'held_but_present': sorted({NAMES[2], NAMES[4]}),
            'held_membership_changes': held_changes, 'records': normalized}


def run_command(command, cwd, env, timeout):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.monotonic()
    completed = subprocess.run(command, cwd=cwd, env=env, capture_output=True, timeout=timeout)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return completed, {'wall_seconds': round(time.monotonic() - started, 6),
        'cpu_seconds': round(after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime, 6),
        'peak_rss_mib': round(after.ru_maxrss / 1024, 6),
        'returncode': completed.returncode,
        'stdout_sha256': sha_bytes(completed.stdout), 'stderr_sha256': sha_bytes(completed.stderr)}


def main():
    started = time.monotonic()
    wall_started = time.time()
    root = Path(os.environ['EOPT_ROOT']).resolve()
    work = root / '.work'
    target = Path(os.environ['EOPT_TARGET_ROOT']).resolve()
    receipt = Path(os.environ['EOPT_RECEIPT']).resolve()
    prepare_path = Path(os.environ['EOPT_TARGET_PREPARE_RECEIPT']).resolve()
    replay_path = Path(os.environ['EOPT_TARGET_REPLAY_RECEIPT']).resolve()
    revision = os.environ['EOPT_REVISION']
    submitted = os.environ['EOPT_SUBMITTED_UTC']
    allocated = os.environ['EOPT_ALLOCATION_START_UTC']
    assert target.is_relative_to(work) and receipt.parent == work
    assert prepare_path.parent == work and replay_path.parent == work
    assert parse_utc(submitted) <= parse_utc(allocated).astimezone(datetime.timezone.utc)
    assert datetime.datetime.now(datetime.timezone.utc) < CUTOFF
    actual = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    assert actual == revision and not subprocess.check_output(
        ['git', '-C', str(root), 'status', '--porcelain'], text=True)
    mathlib = target / 'mathlib4'
    toolchain = target / 'toolchain' / 'lean-4.37.0-rc2-linux'
    lean = toolchain / 'bin' / 'lean'
    prepare = json.loads(prepare_path.read_text())
    replay = json.loads(replay_path.read_text())
    assert prepare['ok'] and prepare['stage'] == 'complete'
    assert replay['ok'] and replay['target_verified'] and replay['toolchain_verified']
    assert prepare['root_relative'] == replay['root_relative'] == str(target.relative_to(root))
    assert replay['prepare_receipt_sha256'] == sha(prepare_path)
    assert prepare['lean_executable_sha256'] == sha(lean)
    for data in (prepare, replay):
        assert data['production_accessed'] is False and data['production_validated'] is False
        assert all(row['clean'] and not row['status'] for stage in data['source_cleanliness']
                   for row in stage['repositories'])
    report = {'schema': 'efast-ii-target-ordering/v2', 'ok': False, 'stage': 'initialize',
              'started_utc': utc(), 'job_id': os.environ.get('SLURM_JOB_ID'), 'revision': revision,
              'target_root_relative': str(target.relative_to(root)),
              'submitted_utc': submitted, 'allocation_start_utc': allocated,
              'production_accessed': False, 'production_validated': False,
              'proxy_only': True, 'net_eligible_pairs': 0, 'production_rate': None,
              'resolver_adapter_validated': False, 'inputs': {}, 'checks': []}

    def save():
        report['finished_utc'] = utc()
        report['elapsed_seconds'] = round(time.monotonic() - started, 6)
        report['submission_to_receipt_seconds'] = round(time.time() - parse_utc(submitted).timestamp(), 6)
        temporary = receipt.with_suffix(receipt.suffix + '.tmp')
        temporary.write_text(json.dumps(report, sort_keys=True, separators=(',', ':')) + '\n')
        os.replace(temporary, receipt)

    def clean_sources(stage):
        paths = [root, mathlib] + sorted(path for path in (mathlib / '.lake/packages').iterdir()
                                        if path.is_dir())
        rows = []
        for path in paths:
            status = subprocess.check_output(['git', '-C', str(path), 'status', '--porcelain'], text=True)
            rows.append({'path': str(path.relative_to(root)), 'clean': not status, 'status': status})
        assert all(row['clean'] for row in rows), (stage, rows)
        report.setdefault('source_cleanliness', []).append({'stage': stage, 'repositories': rows})

    try:
        report['stage'] = 'inputs'
        clean_sources('before')
        for relative in ('tests/fixtures/formalmath_target_ordering.lean',
                         'scripts/efast_ii_target_ordering.py',
                         'scripts/efast_ii_target_ordering.sbatch',
                         'tests/test_efast_ii_target_ordering.py',
                         'src/lean_corpus/track_e/formalmath_dependency.py',
                         'tests/test_formalmath_dependency.py',
                         'tests/test_formalmath_dependency_holdout.py'):
            report['inputs'][relative] = sha(root / relative)
        report['inputs']['lean_executable'] = sha(lean)
        report['inputs']['prepare_receipt'] = sha(prepare_path)
        report['inputs']['replay_receipt'] = sha(replay_path)
        report['inputs']['mathlib_manifest'] = sha(mathlib / 'lake-manifest.json')
        assert report['inputs']['mathlib_manifest'] == prepare['mathlib_manifest_sha256']
        env = os.environ.copy()
        env.update({'HOME': str(target / 'home'), 'LAKE_HOME': str(target / 'lake'),
                    'XDG_CACHE_HOME': str(target / 'cache'),
                    'GIT_CONFIG_GLOBAL': str(target / 'gitconfig'), 'GIT_CONFIG_NOSYSTEM': '1',
                    'LEAN_SYSROOT': str(toolchain), 'LEAN_NUM_THREADS': '1',
                    'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
                    'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONPATH': str(root / 'src')})
        env['PATH'] = str(toolchain / 'bin') + os.pathsep + env.get('PATH', '')
        version = subprocess.run([str(lean), '--version'], cwd=root, env=env,
                                 capture_output=True, text=True, timeout=30)
        assert version.returncode == 0 and '4.37.0-rc2' in version.stdout
        report['lean_version'] = version.stdout.strip()
        tests = [('target_ordering_parser', 'test_efast_ii_target_ordering.py', 6),
                 ('synthetic_dependency', 'test_formalmath_dependency.py', 10),
                 ('synthetic_dependency_holdout', 'test_formalmath_dependency_holdout.py', 7)]
        for label, pattern, expected in tests:
            report['stage'] = label
            completed, metrics = run_command(['python3', '-B', '-m', 'unittest', 'discover',
                '-s', 'tests', '-p', pattern], root, env, 120)
            match = re.search(rb'Ran (\d+) tests?', completed.stderr)
            passed = (completed.returncode == 0 and match and int(match.group(1)) == expected)
            metrics.update({'passed': bool(passed), 'tests': int(match.group(1)) if match else 0,
                            'expected_tests': expected})
            report['checks'].append({'label': label, **metrics})
            assert passed, label
        report['stage'] = 'lean_kernel_witness'
        job_local = work / f'eopt-target-ordering-{os.environ.get("SLURM_JOB_ID", "local")}'
        job_local.mkdir(parents=True, exist_ok=False)
        olean, ilean = job_local / 'witness.olean', job_local / 'witness.ilean'
        command = [str(lean), '-j', '1', '-o', str(olean), '-i', str(ilean),
                   'tests/fixtures/formalmath_target_ordering.lean']
        completed, metrics = run_command(command, root, env, 180)
        log = job_local / 'lean.log'
        log.write_bytes(b'--- stdout ---\n' + completed.stdout + b'--- stderr ---\n' + completed.stderr)
        metrics['log_sha256'] = sha(log)
        metrics['log_relative'] = str(log.relative_to(root))
        try:
            records = parse_output(completed.stdout.decode('utf-8'))
            witness = check_records(records)
            metrics['witness'] = witness
            metrics['passed'] = (completed.returncode == 0
                                 and b'error:' not in completed.stdout.lower()
                                 and b'error:' not in completed.stderr.lower()
                                 and olean.is_file() and ilean.is_file())
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as error:
            metrics['passed'] = False
            metrics['error_type'] = type(error).__name__
            metrics['error'] = str(error)
        metrics['olean_sha256'] = sha(olean) if olean.is_file() else None
        metrics['ilean_sha256'] = sha(ilean) if ilean.is_file() else None
        report['checks'].append({'label': 'lean_kernel_witness', **metrics})
        report['stage'] = 'reconciliation'
        clean_sources('after')
        report['source_clean'] = True
        report['ok'] = all(row['passed'] for row in report['checks'])
        report['target_validated'] = report['ok']
        report['same_command_kernel_witness'] = report['ok']
        report['failed_add_membership_observed'] = bool(report['ok'] and metrics['witness']['held_but_present'])
        report['stage'] = 'complete' if report['ok'] else 'failed'
        save()
        print(json.dumps({'ok': report['ok'], 'stage': report['stage'],
                          'witness': metrics.get('witness'), 'receipt': str(receipt)}))
        return 0 if report['ok'] else 1
    except Exception as error:
        report['ok'] = False
        report['error_type'] = type(error).__name__
        report['error'] = str(error)
        save()
        print(json.dumps({'ok': False, 'stage': report['stage'], 'error': str(error)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
