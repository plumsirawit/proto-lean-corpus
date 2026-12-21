"""Separate dense predictions from supervised labels in full-pass estimates.

Inputs are measured update rates for a specific configuration or explicitly
labelled assumptions. Counts must come from the appropriate reviewed tokenizer.
No training, job launch or automatic clearance.
"""

from dataclasses import dataclass
from math import ceil, isfinite


@dataclass(frozen=True)
class Work:
    units: int
    rate: float
    slow_rate: float

    def seconds(self, slow=False):
        if type(self.units) is not int or self.units < 0:
            raise ValueError("nonnegative integral units required")
        if not (isfinite(self.rate) and 0 < self.slow_rate <= self.rate):
            raise ValueError("invalid throughput bounds")
        return self.units / (self.slow_rate if slow else self.rate)


def plan(*stages, overhead_s, available_s):
    """Use whole-job sequential time, including setup, retries and handoff.

    For parallel work supply observed aggregate throughput, not the sum of
    isolated worker rates. Never multiply the budget by the number of shards.
    """
    if not stages or any(
        type(x) is not int or x < 0 for x in (available_s, overhead_s)
    ):
        raise ValueError("missing stage or invalid time")
    typical, slow = [
        ceil(overhead_s + sum(stage.seconds(tail) for stage in stages))
        for tail in (False, True)
    ]
    return dict(
        expected_s=typical,
        conservative_s=slow,
        discuss_first=slow >= 86400,
        fits_window=slow <= available_s,
    )


def frontier(seconds, overhead_s, dense_rate, supervised_rate, labels_per_dense):
    """Maximum complete-pass predictions under an explicitly assumed mixture."""
    if not all(
        isfinite(x)
        for x in (seconds, overhead_s, dense_rate, supervised_rate, labels_per_dense)
    ) or not (
        seconds >= overhead_s >= 0
        and dense_rate > 0
        and supervised_rate > 0
        and labels_per_dense >= 0
    ):
        raise ValueError("invalid assumptions")
    dense = int(
        (seconds - overhead_s) / (1 / dense_rate + labels_per_dense / supervised_rate)
    )
    return dense, int(dense * labels_per_dense)
