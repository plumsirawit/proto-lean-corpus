#!/usr/bin/env python3
"""Bounded public target module replay with continuous or 48-module scheduling."""
import asyncio
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import time

REPO = None
WORK = None
ROOT = None
MATHLIB = None
TOOLCHAIN = None
MANIFEST = None
RECEIPT = None
PREPARE_RECEIPT = None
REPLAY_RECEIPT = None
JOB = 'local'
EXPECTED_MANIFEST_SHA = '0d2dad66f8158e8baa2d82c1b4e08307048502b9f1f7dad236bbb3602b501e11'
EXPECTED_MATHLIB_MANIFEST_SHA = '1248d33d3a6dcea8891d2144373c3b22d608df2f414a1efac9eb9050a8aa5b65'


def configure_paths():
    global REPO, WORK, ROOT, MATHLIB, TOOLCHAIN, MANIFEST, RECEIPT, JOB
    global PREPARE_RECEIPT, REPLAY_RECEIPT
    REPO = Path(os.environ['EOPT_ROOT']).resolve()
    WORK = REPO / '.work'
    ROOT = Path(os.environ['EOPT_TARGET_ROOT']).resolve()
    MATHLIB = ROOT / 'mathlib4'
    TOOLCHAIN = ROOT / 'toolchain' / 'lean-4.37.0-rc2-linux'
    MANIFEST = Path(os.environ.get('EOPT_MODULE_MANIFEST',
                                   str(REPO / 'tests/fixtures/efast_ii_target_modules.json'))).resolve()
    RECEIPT = Path(os.environ['EOPT_TARGET_SCALING_RECEIPT']).resolve()
    PREPARE_RECEIPT = Path(os.environ['EOPT_TARGET_PREPARE_RECEIPT']).resolve()
    REPLAY_RECEIPT = Path(os.environ['EOPT_TARGET_REPLAY_RECEIPT']).resolve()
    JOB = os.environ.get('SLURM_JOB_ID', 'local')
    assert ROOT.is_relative_to(WORK), 'target root must be isolated under .work'
    assert MANIFEST.is_relative_to(REPO), 'module manifest must be in the public clone'
    assert RECEIPT.parent == WORK, 'receipt must be under .work'
    assert PREPARE_RECEIPT.parent == WORK and REPLAY_RECEIPT.parent == WORK


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def parse_utc(value):
    match = re.fullmatch(r'(.+T\d{2}:\d{2}:\d{2})(?:\.(\d+))?(Z|[+-]\d{2}:\d{2})', value)
    if not match:
        raise ValueError(f'invalid UTC timestamp: {value!r}')
    base, fraction, zone = match.groups()
    if fraction:
        base += '.' + fraction[:6].ljust(6, '0')
    parsed = datetime.datetime.fromisoformat(base + ('+00:00' if zone == 'Z' else zone))
    return parsed.astimezone(datetime.timezone.utc)


def validate_manifest(manifest):
    assert manifest['schema'] == 'efast-ii-public-module-manifest/v1'
    assert manifest['target'] == {'lean': 'leanprover/lean4:v4.37.0-rc2',
        'mathlib': '0c200c9b54fe785fbaeea52be8f47c60245788bc',
        'manifest_sha256': EXPECTED_MATHLIB_MANIFEST_SHA}
    expected = {'calibration': 12, 'development': 48, 'holdout': 18, 'reserve': 6}
    assert manifest['counts'] == expected
    names = [row['name'] for row in manifest['modules']]
    sources = [row['source'] for row in manifest['modules']]
    assert len(names) == len(set(names)) == len(sources) == len(set(sources)) == 84
    for name, count in expected.items():
        assert sum(row['set'] == name for row in manifest['modules']) == count
    for row in manifest['modules']:
        assert set(row) == {'bytes', 'declarations', 'imports', 'lines', 'name', 'set',
                            'sha256', 'source', 'stratum'}
        assert re.fullmatch(r'[0-9a-f]{64}', row['sha256'])
    return manifest


def load_validated_receipt(path, schema):
    data = json.loads(Path(path).read_text())
    digest = sha(path)
    assert data['schema'] == schema and data['ok'] is True and data['stage'] == 'complete'
    assert data['root_relative'] == str(ROOT.relative_to(REPO))
    assert data['production_accessed'] is False and data['production_validated'] is False
    assert data['net_eligible_pairs'] == 0
    assert data.get('default_environment_unchanged') is True
    cleanliness = data['source_cleanliness']
    assert cleanliness and all(repo['clean'] and not repo['status']
        for stage in cleanliness for repo in stage['repositories'])
    return data, digest


def validate_target_receipts():
    prepare, prepare_sha = load_validated_receipt(PREPARE_RECEIPT, 'eopt-target-prepare/v1')
    replay, replay_sha = load_validated_receipt(REPLAY_RECEIPT, 'eopt-target-replay/v1')
    assert prepare['mathlib_manifest_sha256'] == EXPECTED_MATHLIB_MANIFEST_SHA
    assert prepare['lean_executable_sha256'] == sha(TOOLCHAIN / 'bin/lean')
    assert replay['target_verified'] is True and replay['toolchain_verified'] is True
    assert replay['small_public_replay'] is True and replay['full_mathlib_import'] is False
    assert replay['distinct_module_scaling'] is False
    assert replay['prepare_receipt_sha256'] == prepare_sha
    assert replay['module'] == 'Mathlib.Data.Nat.Basic'
    return {'prepare': {'path': str(PREPARE_RECEIPT.relative_to(REPO)), 'sha256': prepare_sha},
            'replay': {'path': str(REPLAY_RECEIPT.relative_to(REPO)), 'sha256': replay_sha}}


def source_repositories():
    return [REPO, MATHLIB] + sorted(path for path in (MATHLIB / '.lake/packages').iterdir()
                                   if path.is_dir())


def source_cleanliness(stage):
    rows = []
    for path in source_repositories():
        status = subprocess.check_output(['git', '-C', str(path), 'status', '--porcelain'], text=True)
        rows.append({'path_relative': str(path.relative_to(REPO)), 'clean': not status,
                     'status': status})
    return {'stage': stage, 'repositories': rows}


def require_clean_sources(stage):
    evidence = source_cleanliness(stage)
    assert all(row['clean'] for row in evidence['repositories']), evidence
    return evidence


def percentile(values, fraction):
    values = sorted(values)
    return values[max(0, math.ceil(fraction * len(values)) - 1)] if values else None


def summary(values):
    return {'median': percentile(values, 0.5), 'p95': percentile(values, 0.95),
            'p99': percentile(values, 0.99), 'max': max(values) if values else None}


def build_items(modules, cycles, round_name):
    assert modules and cycles > 0 and round_name in ('forward', 'reverse')
    items = []
    for cycle in range(cycles):
        ordered = list(modules)
        if round_name == 'reverse':
            ordered.reverse()
        for module in ordered:
            items.append({'cycle': cycle, 'module': module})
    if round_name == 'reverse':
        items = [dict(item, cycle=cycles - 1 - item['cycle']) for item in items]
    for index, item in enumerate(items):
        item['index'] = index
    return items


def parse_timing(text):
    match = re.search(r'EOPT_TIME\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+(\d+)', text)
    if not match:
        raise ValueError('missing GNU time record')
    return (float(match.group(1)), float(match.group(2)) + float(match.group(3)),
            int(match.group(4)) / 1024)


def module_output_groups(records):
    groups = {}
    for row in records:
        value = (row['olean_sha256'], row['ilean_sha256'], row['stdout_sha256'],
                 row['stderr_sha256'], row['returncode'], row['passed'])
        groups.setdefault(row['module'], set()).add(value)
    return groups


def fixed_window(records, first, steady_start, steady_window):
    last = max(row['finish_offset'] for row in records)
    lower, upper = first + steady_start, first + steady_start + steady_window
    complete = last >= upper
    selected = [row for row in records if lower <= row['finish_offset'] < upper]
    return {'rate_basis': 'fixed_completion_window', 'seconds': float(steady_window),
            'window_start_offset_seconds': steady_start, 'window_seconds': float(steady_window),
            'trim_fraction_each_end': None, 'common_window_complete': complete,
            'completion_count': len(selected),
            'proxy_process_completions_per_hour': len(selected) / steady_window * 3600 if complete else None,
            'distinct_verified_matches_per_hour': None,
            'lower_offset': lower, 'upper_offset': upper}


def queue_summary(records):
    events = {}
    for row in records:
        for key, delta in (('submitted_offset', 1), ('start_offset', -1)):
            stamp = row[key]
            events[stamp] = events.get(stamp, 0) + delta
    ready = maximum = 0
    area = 0.0
    previous = None
    for stamp in sorted(events):
        if previous is not None:
            area += ready * max(0.0, stamp - previous)
        ready += events[stamp]
        maximum = max(maximum, ready)
        previous = stamp
    elapsed = (max(row['finish_offset'] for row in records)
               - min(row['submitted_offset'] for row in records))
    return {'logical_max': maximum, 'logical_mean': area / elapsed if elapsed else 0.0,
            'wait_seconds': summary([row['queue_wait_seconds'] for row in records])}


def slot_summary(records, workers, execution):
    assert execution > 0 and workers > 0
    groups = {(0, slot): [] for slot in range(workers)}
    for row in records:
        assert row['pool'] == 0 and 0 <= row['slot'] < workers
        groups[(row['pool'], row['slot'])].append((row['start_offset'], row['finish_offset']))
    fractions = []
    for slot in range(workers):
        merged = []
        for start, finish in sorted(groups[(0, slot)]):
            assert 0 <= start <= finish
            if merged and start <= merged[-1][1]:
                merged[-1][1] = max(merged[-1][1], finish)
            else:
                merged.append([start, finish])
        fractions.append(sum(finish - start for start, finish in merged) / execution)
    mean = sum(fractions) / len(fractions)
    return {'min': min(fractions), 'mean': mean, 'max': max(fractions), 'idle_mean': 1 - mean,
            'busy_fraction_by_slot': fractions, 'idle_seconds_by_slot': [
                execution * (1 - fraction) for fraction in fractions]}


async def wait_or_raise(tasks, wait_task):
    """Propagate a worker/producer failure instead of deadlocking on queue.join()."""
    monitored = list(tasks) + [wait_task]
    errors = []

    def on_done(task):
        if task.cancelled():
            return
        error = task.exception()
        if error is not None:
            errors.append(error)
            for other in monitored:
                if other is not task and not other.done():
                    other.cancel()

    for task in monitored:
        task.add_done_callback(on_done)

    async def cancel_all():
        for task in monitored:
            if not task.done():
                task.cancel()
        await asyncio.gather(*monitored, return_exceptions=True)

    try:
        await wait_task
    except asyncio.CancelledError:
        if errors:
            await cancel_all()
            raise errors[0]
        await cancel_all()
        raise
    except Exception:
        await cancel_all()
        raise
    if errors:
        await cancel_all()
        raise errors[0]


async def gather_or_raise(tasks):
    try:
        await asyncio.gather(*tasks)
    except Exception:
        for task in tasks:
            if not task.done():
                task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        raise


async def run_scheduler(items, workers, schedule, run_task):
    records = []
    if schedule == 'continuous':
        queue = asyncio.Queue(maxsize=workers * 2)

        async def worker(slot):
            while True:
                item = await queue.get()
                try:
                    if item is None:
                        return
                    record = await asyncio.to_thread(run_task, item, 0, slot, f'0:{slot}', None)
                    records.append(record)
                finally:
                    queue.task_done()

        async def producer():
            for item in items:
                item['submitted'] = time.monotonic()
                await queue.put(item)

        workers_async = [asyncio.create_task(worker(slot)) for slot in range(workers)]
        producer_async = asyncio.create_task(producer())
        join_async = asyncio.create_task(queue.join())
        await wait_or_raise([producer_async] + workers_async, join_async)
        await producer_async
        for _ in workers_async:
            await queue.put(None)
        await gather_or_raise(workers_async)
        metadata = {'batches': 0, 'batch_sizes': [], 'final_batch_size': None,
                    'barrier': 'none', 'queue_bound': workers * 2}
    else:
        assert schedule == 'batch48'
        batch_sizes = []
        for batch, start in enumerate(range(0, len(items), 48)):
            group = items[start:start + 48]
            queue = asyncio.Queue()
            submitted = time.monotonic()
            for item in group:
                item['submitted'] = submitted
                queue.put_nowait(item)

            async def worker(slot):
                while True:
                    item = await queue.get()
                    try:
                        if item is None:
                            return
                        record = await asyncio.to_thread(run_task, item, 0, slot,
                                                        f'{batch}:{slot}', batch)
                        records.append(record)
                    finally:
                        queue.task_done()

            workers_async = [asyncio.create_task(worker(slot)) for slot in range(workers)]
            join_async = asyncio.create_task(queue.join())
            await wait_or_raise(workers_async, join_async)
            for _ in workers_async:
                await queue.put(None)
            await gather_or_raise(workers_async)
            batch_sizes.append(len(group))
        metadata = {'batches': len(batch_sizes), 'batch_sizes': batch_sizes,
                    'final_batch_size': batch_sizes[-1],
                    'barrier': 'all_workers_each_48_modules', 'queue_bound': 48}
    return records, metadata


def run_unit_controls():
    controls = []

    def check(name, condition):
        assert condition, name
        controls.append(name)

    modules = [{'name': name} for name in ('a', 'b', 'c')]
    forward = build_items(modules, 2, 'forward')
    reverse = build_items(modules, 2, 'reverse')
    check('forward_cycle_index_coverage', [(r['cycle'], r['module']['name']) for r in forward] ==
          [(0, 'a'), (0, 'b'), (0, 'c'), (1, 'a'), (1, 'b'), (1, 'c')])
    check('reverse_exact_opposite_order', [(r['cycle'], r['module']['name']) for r in reverse] ==
          [(1, 'c'), (1, 'b'), (1, 'a'), (0, 'c'), (0, 'b'), (0, 'a')])
    check('indices_are_exact', [r['index'] for r in forward + reverse] ==
          list(range(6)) + list(range(6)))
    check('gnu_time_parse', parse_timing('noise\nEOPT_TIME 1.25 0.50 0.25 2048\n') ==
          (1.25, 0.75, 2.0))
    try:
        parse_timing('EOPT_TIME malformed')
        raise AssertionError('malformed timing accepted')
    except ValueError:
        controls.append('malformed_timing_rejected')
    base = {'olean_sha256': 'o', 'ilean_sha256': 'i', 'stdout_sha256': 's',
            'stderr_sha256': 'e', 'returncode': 0, 'passed': True}
    check('output_parity_detection', len(module_output_groups([
        dict(base, module='a'), dict(base, module='a')])['a']) == 1)
    check('output_drift_detection', len(module_output_groups([
        dict(base, module='a'), dict(base, module='a', stdout_sha256='different')])['a']) == 2)
    window_records = [{'finish_offset': 14.0}, {'finish_offset': 15.0}, {'finish_offset': 194.9},
                      {'finish_offset': 195.0}]
    complete = fixed_window(window_records, 0.0, 15, 180)
    check('fixed_window_complete_and_exclusive', complete['common_window_complete'] and
          complete['completion_count'] == 2 and complete['proxy_process_completions_per_hour'] == 40)
    incomplete = fixed_window(window_records[:2], 0.0, 15, 180)
    check('fixed_window_incomplete_null_rate', not incomplete['common_window_complete'] and
          incomplete['proxy_process_completions_per_hour'] is None)

    async def scheduler_controls():
        origin = time.monotonic()
        active = 0
        maximum_active = 0
        import threading
        lock = threading.Lock()

        def fake_task(item, pool, slot, worker_instance, batch):
            nonlocal active, maximum_active
            with lock:
                active += 1
                maximum_active = max(maximum_active, active)
            claimed = time.monotonic()
            time.sleep(0.002)
            finished = time.monotonic()
            with lock:
                active -= 1
            return {'index': item['index'], 'pool': pool, 'slot': slot,
                    'submitted_offset': item['submitted'] - origin,
                    'start_offset': claimed - origin, 'finish_offset': finished - origin,
                    'queue_wait_seconds': claimed - item['submitted']}

        continuous_items = build_items(modules, 7, 'forward')
        records, metadata = await run_scheduler(continuous_items, 3, 'continuous', fake_task)
        check('continuous_exact_coverage', sorted(r['index'] for r in records) == list(range(21)))
        check('continuous_queue_bound', metadata['queue_bound'] == 6 and metadata['batches'] == 0)
        check('continuous_maximum_active', maximum_active <= 3)
        check('continuous_queue_summary', queue_summary(records)['logical_max'] >= 1)
        check('continuous_slot_summary', len(slot_summary(records, 3,
              max(r['finish_offset'] for r in records) - min(r['start_offset'] for r in records)
              )['busy_fraction_by_slot']) == 3)

        batch_items = build_items(modules, 17, 'forward')[:50]
        for index, item in enumerate(batch_items):
            item['index'] = index
        records, metadata = await run_scheduler(batch_items, 4, 'batch48', fake_task)
        check('batch48_barrier_and_final_partial', metadata['batch_sizes'] == [48, 2] and
              metadata['final_batch_size'] == 2 and metadata['batches'] == 2)
        check('batch48_exact_coverage', sorted(r['index'] for r in records) == list(range(50)))
        check('batch48_maximum_active', maximum_active <= 4)

        def failing_task(item, pool, slot, worker_instance, batch):
            raise RuntimeError('injected worker failure')

        try:
            await asyncio.wait_for(run_scheduler(build_items(modules, 2, 'forward'), 3,
                                                 'continuous', failing_task), timeout=2)
            raise AssertionError('worker failure did not propagate')
        except RuntimeError as error:
            check('worker_failure_propagates_without_deadlock', str(error) == 'injected worker failure')

    asyncio.run(scheduler_controls())
    manifest = validate_manifest(json.loads(MANIFEST.read_text()))
    check('manifest_sha256', sha(MANIFEST) == EXPECTED_MANIFEST_SHA)
    check('manifest_counts_and_disjointness', len(manifest['modules']) == 84)
    try:
        invalid = dict(manifest)
        invalid['counts'] = dict(manifest['counts'], development=47)
        validate_manifest(invalid)
        raise AssertionError('invalid manifest accepted')
    except AssertionError as error:
        assert str(error) != 'invalid manifest accepted'
        controls.append('invalid_manifest_rejected')
    return {'passed': len(controls), 'controls': controls}


def main():
    configure_paths()
    process_wall_started = time.time()
    started = time.monotonic()
    workers = int(os.environ['EOPT_WORKERS'])
    schedule = os.environ['EOPT_SCHEDULE']
    module_set = os.environ['EOPT_MODULE_SET']
    cycles = int(os.environ['EOPT_CYCLES'])
    round_name = os.environ['EOPT_ROUND']
    sustained = int(os.environ.get('EOPT_SUSTAINED_SECONDS', '0'))
    steady_start = int(os.environ.get('EOPT_STEADY_START_SECONDS', '0'))
    steady_window = int(os.environ.get('EOPT_STEADY_WINDOW_SECONDS', '0'))
    submitted_utc = os.environ['EOPT_SUBMITTED_UTC']
    allocation_start_utc = os.environ['EOPT_ALLOCATION_START_UTC']
    submitted_epoch = parse_utc(submitted_utc).timestamp()
    allocation_epoch = parse_utc(allocation_start_utc).timestamp()
    assert submitted_epoch <= allocation_epoch <= process_wall_started
    assert sustained >= 0 and steady_start >= 0 and steady_window >= 0
    assert not steady_window or sustained >= steady_start + steady_window
    revision = subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip()
    assert revision == os.environ['EOPT_REVISION'], 'EOPT_REVISION must equal exact HEAD'
    manifest = validate_manifest(json.loads(MANIFEST.read_text()))
    assert sha(MANIFEST) == EXPECTED_MANIFEST_SHA, 'pinned module manifest hash mismatch'
    modules = [row for row in manifest['modules'] if row['set'] == module_set]
    assert modules and cycles > 0 and workers in (8, 16, 32)
    assert schedule in ('continuous', 'batch48') and round_name in ('forward', 'reverse')
    assert schedule != 'batch48' or module_set == 'development'
    report = {'schema': 'efast-ii-target-scaling/v1', 'ok': False,
              'stage': 'initialize', 'started_utc': utc(), 'job_id': JOB,
              'revision': revision, 'arm': os.environ['EOPT_ARM'], 'round': round_name,
              'workers': workers, 'coordinator_cpus': 1, 'allocated_cpus': workers + 1,
              'schedule': schedule, 'module_set': module_set, 'cycles': cycles, 'pools': 1,
              'manifest_sha256': sha(MANIFEST), 'target_root_relative': str(ROOT.relative_to(REPO)),
              'target': manifest['target'], 'production_accessed': False,
              'production_validated': False, 'net_eligible_pairs': 0, 'production_rate': None,
              'submitted_utc': submitted_utc, 'allocation_start_utc': allocation_start_utc,
              'submission_to_allocation_seconds': allocation_epoch - submitted_epoch,
              'allocation_to_wrapper_start_seconds': process_wall_started - allocation_epoch,
              'slurm': {'job_id': os.environ.get('SLURM_JOB_ID'),
                        'cpus_per_task': os.environ.get('SLURM_CPUS_PER_TASK'),
                        'mem_per_cpu': os.environ.get('SLURM_MEM_PER_CPU'),
                        'partition': os.environ.get('SLURM_JOB_PARTITION'),
                        'node': os.environ.get('SLURM_JOB_NODELIST')},
              'coordinator': {'cpu_seconds': None, 'max_rss_mib': None, 'wall_seconds': None},
              'tasks': []}

    def save():
        usage = resource.getrusage(resource.RUSAGE_SELF)
        report['finished_utc'] = utc()
        report['elapsed_seconds'] = round(time.monotonic() - started, 6)
        report['submission_to_receipt_elapsed_seconds'] = round(time.time() - submitted_epoch, 6)
        if 'timing_boundaries' in report:
            report['timing_boundaries']['submission_to_receipt_seconds'] = \
                report['submission_to_receipt_elapsed_seconds']
        report['coordinator'].update({'wall_seconds': round(time.time() - process_wall_started, 6),
            'cpu_seconds': usage.ru_utime + usage.ru_stime, 'max_rss_mib': usage.ru_maxrss / 1024})
        temporary = RECEIPT.with_suffix(RECEIPT.suffix + '.tmp')
        temporary.write_text(json.dumps(report, sort_keys=True, separators=(',', ':')) + '\n')
        os.replace(temporary, RECEIPT)

    try:
        report['stage'] = 'input_validation'
        report['source_cleanliness'] = [require_clean_sources('before_replay')]
        report['target_receipts'] = validate_target_receipts()
        report['input_sha256'] = {
            'driver': sha(Path(__file__).resolve()),
            'sbatch': sha(REPO / 'scripts/efast_ii_target_scaling.sbatch'),
            'unit_tests': sha(REPO / 'tests/test_efast_ii_target_scaling.py'),
            'module_manifest': sha(MANIFEST),
            'target_preparer': sha(WORK / 'eopt_target_prepare.py'),
            'target_replayer': sha(WORK / 'eopt_target_replay.py'),
            'target_prepare_receipt': sha(PREPARE_RECEIPT),
            'target_replay_receipt': sha(REPLAY_RECEIPT)}
        report['unit_controls'] = run_unit_controls()
        base_env = os.environ.copy()
        base_env.update({'HOME': str(ROOT / 'home'), 'LAKE_HOME': str(ROOT / 'lake'),
                         'XDG_CACHE_HOME': str(ROOT / 'cache'), 'GIT_CONFIG_GLOBAL': str(ROOT / 'gitconfig'),
                         'GIT_CONFIG_NOSYSTEM': '1', 'LEAN_SYSROOT': str(TOOLCHAIN),
                         'LEAN_NUM_THREADS': '1', 'OMP_NUM_THREADS': '1', 'OPENBLAS_NUM_THREADS': '1',
                         'PYTHONDONTWRITEBYTECODE': '1'})
        base_env['PATH'] = str(TOOLCHAIN / 'bin') + os.pathsep + base_env.get('PATH', '')
        version = subprocess.run([str(TOOLCHAIN / 'bin/lean'), '--version'], cwd=MATHLIB, env=base_env,
                                 capture_output=True, text=True, timeout=60)
        assert version.returncode == 0 and '4.37.0-rc2' in version.stdout
        report['lean_version'] = version.stdout.strip()
        report['lean_executable_sha256'] = sha(TOOLCHAIN / 'bin/lean')
        report['mathlib_manifest_sha256'] = sha(MATHLIB / 'lake-manifest.json')
        assert report['mathlib_manifest_sha256'] == manifest['target']['manifest_sha256']
        report['stage'] = 'lake_environment'
        env_probe = subprocess.run([str(TOOLCHAIN / 'bin/lake'), 'env', 'python3', '-c',
                                    'import os,json;print(json.dumps(dict(os.environ)))'],
                                   cwd=MATHLIB, env=base_env, capture_output=True, text=True, timeout=60)
        assert env_probe.returncode == 0, env_probe.stderr
        lean_env = json.loads(env_probe.stdout.strip().splitlines()[-1])
        lean_env['LEAN_NUM_THREADS'] = '1'
        lean_env['OMP_NUM_THREADS'] = '1'
        lean_env['OPENBLAS_NUM_THREADS'] = '1'
        report['stage'] = 'scheduler'
        scheduler_started = time.monotonic()

        items = build_items(modules, cycles, round_name)
        assert schedule != 'batch48' or len(modules) == 48, 'batch48 requires the 48-module development set'

        def run_task(item, pool, slot, worker_instance, batch):
            index = item['index']
            module = item['module']
            submitted = item['submitted']
            claimed = time.monotonic()
            relative_dir = Path('.eopt-target-tasks') / JOB / str(index)
            task_dir = MATHLIB / relative_dir
            task_dir.mkdir(parents=True, exist_ok=False)
            relative_olean = relative_dir / 'replay.olean'
            relative_ilean = relative_dir / 'replay.ilean'
            relative_timing = relative_dir / 'timing.txt'
            command = ['/usr/bin/time', '-f', 'EOPT_TIME %e %U %S %M', '-o', str(relative_timing),
                       str(TOOLCHAIN / 'bin/lean'), '-j', '1', '-o', str(relative_olean),
                       '-i', str(relative_ilean), '-R', '.', module['source']]
            process_started = time.monotonic()
            process = subprocess.Popen(command, cwd=MATHLIB, env=lean_env,
                                       stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       start_new_session=True)
            timeout = False
            try:
                stdout, stderr = process.communicate(timeout=300)
            except subprocess.TimeoutExpired:
                timeout = True
                os.killpg(process.pid, signal.SIGTERM)
                try:
                    stdout, stderr = process.communicate(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(process.pid, signal.SIGKILL)
                    stdout, stderr = process.communicate()
            finished = time.monotonic()
            timing_text = (task_dir / 'timing.txt').read_text() if (task_dir / 'timing.txt').exists() else ''
            try:
                wall, cpu, maxrss = parse_timing(timing_text)
            except ValueError as error:
                raise ValueError((index, timing_text, stderr.decode(errors='replace')[-1000:])) from error
            olean = task_dir / 'replay.olean'
            ilean = task_dir / 'replay.ilean'
            assert olean.is_file() and ilean.is_file(), index
            record = {'index': index, 'cycle': item['cycle'], 'module': module['name'],
                      'source': module['source'], 'source_sha256': module['sha256'],
                      'pool': pool, 'slot': slot, 'worker_instance': worker_instance, 'batch': batch,
                      'submitted_offset': round(submitted - started, 6),
                      'start_offset': round(claimed - started, 6),
                      'process_start_offset': round(process_started - started, 6),
                      'finish_offset': round(finished - started, 6),
                      'queue_wait_seconds': round(claimed - submitted, 6),
                      'wall_seconds': wall, 'cpu_seconds': cpu, 'peak_rss_mib': maxrss,
                      'returncode': process.returncode, 'timeout': timeout,
                      'stdout_sha256': hashlib.sha256(stdout).hexdigest(),
                      'stderr_sha256': hashlib.sha256(stderr).hexdigest(),
                      'stdout_lines': len(stdout.splitlines()), 'stderr_lines': len(stderr.splitlines()),
                      'olean_sha256': sha(olean), 'ilean_sha256': sha(ilean),
                      'olean_bytes': olean.stat().st_size, 'ilean_bytes': ilean.stat().st_size,
                      'timing_sha256': sha(task_dir / 'timing.txt')}
            record['passed'] = (process.returncode == 0 and not timeout
                                and b'error:' not in stderr.lower() and olean.stat().st_size > 0)
            record['hold'] = None if record['passed'] else ('timeout' if timeout else 'process_failure')
            if record['passed']:
                shutil.rmtree(task_dir)
            return record

        records, metadata = asyncio.run(run_scheduler(items, workers, schedule, run_task))
        report.update(metadata)
        records.sort(key=lambda row: row['index'])
        expected_order = [row['name'] for row in modules]
        if round_name == 'reverse':
            expected_order.reverse()
        cycle_coverage = []
        for cycle in range(cycles):
            actual_order = [row['module'] for row in records if row['cycle'] == cycle]
            cycle_coverage.append({'cycle': cycle, 'exact_order': actual_order == expected_order,
                                   'executions': len(actual_order)})
        exact_indices = sorted(row['index'] for row in records) == list(range(len(items)))
        report['coverage'] = {'exact_index_coverage': exact_indices,
                              'expected_executions': len(items), 'actual_executions': len(records),
                              'cycles': cycle_coverage}
        assert exact_indices and all(row['exact_order'] and row['executions'] == len(modules)
                                    for row in cycle_coverage)
        report['tasks'] = records
        report['requested_executions'] = len(items)
        report['passed_executions'] = sum(row['passed'] for row in records)
        report['verified_module_replays'] = report['passed_executions']
        holds = {}
        for row in records:
            if not row['passed']:
                holds[row['hold']] = holds.get(row['hold'], 0) + 1
        report['holds'] = holds
        by_module = module_output_groups(records)
        report['distinct_verified_public_modules'] = sum(
            len(values) == 1 and next(iter(values))[-1] for values in by_module.values())
        report['output_parity'] = all(len(values) == 1 for values in by_module.values())
        starts = [row['start_offset'] for row in records]
        finishes = [row['finish_offset'] for row in records]
        first, last = min(starts), max(finishes)
        execution = last - first
        report['execution_seconds'] = execution
        report['startup_dispatch_seconds'] = first - (scheduler_started - started)
        report['drain_seconds'] = (time.monotonic() - started) - last
        report['task_wall_seconds'] = summary([row['wall_seconds'] for row in records])
        report['task_cpu_seconds'] = summary([row['cpu_seconds'] for row in records])
        report['peak_rss_mib'] = max(row['peak_rss_mib'] for row in records)
        report['child_cpu_seconds'] = sum(row['cpu_seconds'] for row in records)
        report['slowest_worker_finish_offset'] = last - first
        report['queue'] = queue_summary(records)
        report['slots'] = slot_summary(records, workers, execution)
        report['setup_seconds'] = scheduler_started - started
        report['retries'] = 0
        report['timing_boundaries'] = {
            'submission_to_receipt_seconds': None,  # populated by save()
            'allocation_to_wrapper_start_seconds': report['allocation_to_wrapper_start_seconds'],
            'wrapper_setup_seconds': scheduler_started - started,
            'startup_dispatch_seconds': report['startup_dispatch_seconds'],
            'execution_seconds': execution, 'drain_seconds': report['drain_seconds'],
            'reconciliation_seconds': None,  # populated below
        }
        if steady_window:
            report['steady_state'] = fixed_window(records, first, steady_start, steady_window)
        else:
            report['steady_state'] = {'rate_basis': 'full_execution_interval', 'seconds': execution,
                'window_start_offset_seconds': None, 'window_seconds': None, 'trim_fraction_each_end': None,
                'common_window_complete': True, 'completion_count': len(records),
                'proxy_process_completions_per_hour': len(records) / execution * 3600 if execution else None,
                'distinct_verified_matches_per_hour': None}
        report['sustained_minimum_seconds'] = sustained
        report['sustained_requirement_met'] = execution >= sustained and report['steady_state']['common_window_complete']
        report['unique_input_identities'] = len(by_module)
        report['distinct_verified_matches'] = 0
        report['toolchain_matches_target'] = True
        report['small_public_replay_verified'] = True
        report['stage'] = 'reconciliation'
        reconciliation_started = time.monotonic()
        if all(row['passed'] for row in records):
            job_tasks = MATHLIB / '.eopt-target-tasks' / JOB
            shutil.rmtree(job_tasks, ignore_errors=True)
            try:
                job_tasks.parent.rmdir()
            except OSError:
                pass
        report['source_cleanliness'].append(require_clean_sources('after_replay'))
        report['source_clean'] = all(row['clean'] for stage in report['source_cleanliness']
                                    for row in stage['repositories'])
        report['timing_boundaries']['reconciliation_seconds'] = time.monotonic() - reconciliation_started
        report['ok'] = (report['passed_executions'] == len(items) and report['output_parity']
                        and not holds and report['sustained_requirement_met']
                        and report['coverage']['exact_index_coverage'] and report['source_clean'])
        report['stage'] = 'complete' if report['ok'] else 'failed'
        save()
        print(json.dumps({key: value for key, value in report.items() if key != 'tasks'}))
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
