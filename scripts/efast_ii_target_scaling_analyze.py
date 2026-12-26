#!/usr/bin/env python3
"""Independent public-receipt checks; analysis only, never admission."""
import hashlib
import json
from pathlib import Path
import sys

FIELDS = ('olean_sha256', 'ilean_sha256', 'stdout_sha256', 'stderr_sha256',
          'returncode', 'passed')


def load(path):
    path = Path(path)
    data = json.loads(path.read_text())
    return data, hashlib.sha256(path.read_bytes()).hexdigest()


def output(row):
    return tuple(row[field] for field in FIELDS)


def check_arm(data, digest):
    assert data['schema'] == 'efast-ii-target-scaling/v1'
    assert data['ok'] and data['stage'] == 'complete'
    module_set = data['module_set']
    assert module_set in ('development', 'holdout')
    cycles, module_count = (48, 48) if module_set == 'development' else (128, 18)
    assert data['cycles'] == cycles
    if module_set == 'holdout':
        assert data['schedule'] == 'continuous'
    executions = cycles * module_count
    assert data['pools'] == 1 and data['requested_executions'] == executions
    assert data['passed_executions'] == executions
    assert data['distinct_verified_public_modules'] == module_count
    assert data['output_parity'] and data['source_clean'] and not data['holds']
    assert data['sustained_requirement_met'] and data['execution_seconds'] >= 210
    assert data['net_eligible_pairs'] == 0 and data['production_rate'] is None
    assert data['distinct_verified_matches'] == 0
    rows = data['tasks']
    assert len(rows) == executions
    assert sorted(row['index'] for row in rows) == list(range(executions))
    modules = sorted(set(row['module'] for row in rows))
    assert len(modules) == module_count
    for cycle in range(cycles):
        assert sum(row['cycle'] == cycle for row in rows) == module_count
    for module in modules:
        selected = [row for row in rows if row['module'] == module]
        assert len(selected) == cycles
        assert len(set(output(row) for row in selected)) == 1
    steady = data['steady_state']
    assert steady['rate_basis'] == 'fixed_completion_window'
    assert steady['window_start_offset_seconds'] == 15
    assert steady['window_seconds'] == 180 and steady['common_window_complete']
    assert steady['proxy_process_completions_per_hour'] == steady['completion_count'] / 180 * 3600
    return {
        'arm': data['arm'], 'job_id': data['job_id'], 'revision': data['revision'],
        'receipt_sha256': digest, 'workers': data['workers'], 'schedule': data['schedule'],
        'round': data['round'], 'execution_seconds': data['execution_seconds'],
        'window_completions': steady['completion_count'],
        'proxy_completions_per_hour': steady['proxy_process_completions_per_hour'],
        'task_wall_seconds': data['task_wall_seconds'], 'task_cpu_seconds': data['task_cpu_seconds'],
        'peak_rss_mib': data['peak_rss_mib'], 'child_cpu_seconds': data['child_cpu_seconds'],
        'queue': data['queue'], 'slots': data['slots'],
        'timing_boundaries': data['timing_boundaries'], 'coordinator': data['coordinator'],
        'batches': data['batches'], 'batch_sizes': data['batch_sizes'],
        'source_clean': data['source_clean'], 'output_parity': data['output_parity'],
        'net_eligible_pairs': data['net_eligible_pairs'], 'production_rate': data['production_rate'],
    }, {module: output(next(row for row in rows if row['module'] == module)) for module in modules}


def main():
    arms = []
    outputs = {}
    revision = None
    module_set = None
    module_count = None
    for path in sys.argv[1:]:
        data, digest = load(path)
        if revision is None:
            revision = data['revision']
            module_set = data['module_set']
            module_count = 48 if module_set == 'development' else 18
        assert data['revision'] == revision and data['module_set'] == module_set
        summary, module_outputs = check_arm(data, digest)
        for module, value in module_outputs.items():
            if module in outputs:
                assert outputs[module] == value, f'cross-arm output drift: {module}'
            outputs[module] = value
        arms.append(summary)
    assert len(outputs) == module_count
    result = {'schema': 'eopt-target-scaling-independent-analysis/v1', 'ok': True,
              'revision': revision, 'distinct_public_modules': len(outputs),
              'cross_arm_output_parity': True, 'arms': arms,
              'net_eligible_pairs': 0, 'production_rate': None,
              'eligible_throughput_claim': False}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
