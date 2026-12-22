"""Bounded E-Opt study accounting and semantic receipt comparison.

Reservations are pessimistically charged until validated completion. Expired or
failed starts retain their reservation pending independent reconciliation.
"""

from contextlib import contextmanager
import fcntl
from pathlib import Path
import time

from ..common import read_json, write_json

SEMANTIC_FIELDS = ("source", "output", "qualified", "axioms", "type_sha256",
                   "type_refs", "proof_refs", "semantic_module", "uses")


def same_replay(a, b):
    """Compare all substantive fields while ignoring measured execution cost."""
    if "error" in a or "error" in b:
        return "unresolved"
    if any(key not in a or key not in b for key in SEMANTIC_FIELDS):
        return "unresolved"
    return "match" if all(a[key] == b[key] for key in SEMANTIC_FIELDS) else "disagree"


def measured_call_costs(costs):
    """Keep unavailable child metrics visible. Service cgroup CPU is authoritative."""
    measured_cpu = [c["cpu_s"] for c in costs if c and isinstance(c.get("cpu_s"), (int, float))]
    measured_rss = [c["peak_rss_kib"] for c in costs if c and isinstance(c.get("peak_rss_kib"), (int, float))]
    return dict(cpu=sum(measured_cpu), rss=max(measured_rss, default=None),
                unpriced_calls=len(costs)-len(measured_cpu))


@contextmanager
def ledger(path):
    path = Path(path)
    with path.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read_json(path)
        if data['schema'] != 'track-e/e-opt-budget-1' or data['gpu_seconds'] != 0:
            raise ValueError('unexpected E-Opt accounting policy')
        yield data
        write_json(path, data)


def totals(data):
    charged = sum(row['core_seconds'] for row in data['charges'])
    active = [row for row in data['reservations'] if row['state'] == 'reserved']
    return charged, sum(row['reserved_core_seconds'] for row in active), sum(row['cores'] for row in active)


def reserve(path, job, cores, seconds):
    if type(cores) is not int or type(seconds) is not int or cores <= 0 or not 0 < seconds <= 86400:
        raise ValueError('invalid resource reservation')
    with ledger(path) as data:
        charged, reserved, concurrent = totals(data)
        if any(row['id'] == job for row in data['reservations']):
            raise ValueError('job identity already reserved')
        deadline = min(data['deadline_utc'], int(time.time()) + seconds)
        if deadline - time.time() < seconds - 1:
            raise ValueError('individual runtime crosses E-Opt cutoff')
        if charged + reserved + cores * seconds > data['ceiling_core_seconds'] or concurrent + cores > data['concurrent_core_ceiling']:
            raise ValueError('E-Opt resource ceiling')
        item = dict(id=job, cores=cores, runtime_seconds=seconds, deadline_utc=deadline,
                    reserved_core_seconds=cores * seconds, state='reserved')
        data['reservations'].append(item)
    return item


def active_reservation(path, job):
    data = read_json(path)
    item, = [row for row in data['reservations'] if row['id'] == job]
    if item['state'] != 'reserved' or time.time() >= item['deadline_utc']:
        raise ValueError('inactive or expired E-Opt reservation')
    return item


def finish(path, job, core_seconds, receipt_sha256):
    if core_seconds < 0:
        raise ValueError('invalid measured CPU charge')
    with ledger(path) as data:
        row, = [v for v in data['reservations'] if v['id'] == job]
        if row['state'] != 'reserved':
            raise ValueError('reservation already reconciled')
        # Preserve even a measured overrun in the ledger. Later reservations
        # still enforce the absolute total. Never round a measured charge down.
        row['state'] = 'reconciled'
        data['charges'].append(dict(id=job, core_seconds=core_seconds, receipt_sha256=receipt_sha256))


def cgroup_metrics():
    """Observe the entire service cgroup, including all cold Lean children."""
    line, = [x for x in Path('/proc/self/cgroup').read_text().splitlines() if x.startswith('0::')]
    root = Path('/sys/fs/cgroup') / line[3:].lstrip('/')
    cpu = dict(line.split() for line in (root / 'cpu.stat').read_text().splitlines())
    io = {}
    io_path = root / 'io.stat'
    if io_path.is_file():
        for line in io_path.read_text().splitlines():
            for field in line.split()[1:]:
                key, value = field.split('=')
                io[key] = io.get(key, 0) + int(value)
    peak = root / 'memory.peak'
    return dict(cpu_seconds=int(cpu['usage_usec']) / 1_000_000,
                memory_peak_bytes=int(peak.read_text()) if peak.is_file() else None,
                io_available=io_path.is_file(), io=io)
