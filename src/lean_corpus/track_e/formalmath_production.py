"""Wall-clock throughput from Slurm allocations and distinct, checked stage sets."""

from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Allocation:
    submitted: int
    started: int | None
    ended: int | None
    cpus: int
    mib: int
    failed: bool = False


def window(start, stop, allocations, *, verified, screening_ready, admitted):
    """Measure one cohort over [start, stop). Supply sets of distinct identities.

    Screening may be prepared before native verification. Only the intersection
    may contribute admissions. Queue-only and idle seconds exclude running time.
    CPU-seconds measure allocation, not processor busy time.
    """
    if stop <= start or not admitted <= (verified & screening_ready):
        raise ValueError("invalid interval or unsupported admissions")
    events = Counter()
    events[start] = events[stop] = 0
    for a in allocations:
        if (a.cpus <= 0 or a.mib <= 0 or
                (a.started is not None and a.started < a.submitted) or
                (a.ended is not None and a.ended < (a.started if a.started is not None else a.submitted))):
            raise ValueError("invalid allocation")
        for t in [a.submitted, a.started, a.ended]:
            if t is not None and start < t < stop:
                events[t] += 1
    seconds = Counter(running=0, queued_only=0, idle=0, failed_only=0)
    cpu_seconds = peak_mib = peak_cpus = 0
    times = sorted(events)
    for t, u in zip(times, times[1:]):
        active = [a for a in allocations if a.submitted <= t and (a.ended is None or t < a.ended)]
        running = [a for a in active if a.started is not None and a.started <= t]
        dt = u - t
        if not running:
            seconds["queued_only" if active else "idle"] += dt
            continue
        seconds["running"] += dt
        if all(a.failed for a in running):
            seconds["failed_only"] += dt
        cpus = sum(a.cpus for a in running)
        cpu_seconds += dt * cpus
        peak_cpus = max(peak_cpus, cpus)
        peak_mib = max(peak_mib, sum(a.mib for a in running))
    elapsed = stop - start
    counts = dict(verified=len(verified), screening_ready=len(screening_ready), admitted=len(admitted))
    return dict(elapsed=elapsed, seconds=dict(seconds), allocated_cpu_seconds=cpu_seconds,
                peak_cpus=peak_cpus, peak_mib=peak_mib,
                active_fraction=seconds["running"] / elapsed, counts=counts,
                per_hour={k: v * 3600 / elapsed for k, v in counts.items()})


def from_slurm(submitted, started, ended, cpus, mib, *, state, allocated):
    """Convert an allocation record, ignoring projected pending start times.

    A cancelled dependency can have a nominal start, no end and zero
    allocated CPUs. Count only the confirmed wait through the last timestamp
    in that case. Never extend a terminal record to the observation time.
    """
    if state == "PENDING":
        return Allocation(submitted, None, None, cpus, mib)
    if state.split()[0] == "CANCELLED" and allocated == 0:
        until = ended if ended is not None else started
        return Allocation(submitted, None, submitted if until is None else until,
                          cpus, mib, True)
    if state != "RUNNING" and ended is None:
        raise ValueError("missing terminal timestamp")
    if started is None or allocated <= 0:
        raise ValueError("missing allocation")
    return Allocation(submitted, started, ended, cpus, mib, state not in {"RUNNING", "COMPLETED"})
