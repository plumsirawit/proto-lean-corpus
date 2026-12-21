from lean_corpus.track_e.capacity import Work, plan, frontier
import pytest


def test_aggregate_threshold_and_tail():
    p = plan(Work(30000, 2, 1), Work(60000, 2, 1), overhead_s=500, available_s=80000)
    assert p == dict(
        expected_s=45500, conservative_s=90500, discuss_first=True, fits_window=False
    )
    assert plan(Work(86399, 1, 1), overhead_s=1, available_s=86400)["discuss_first"]


def test_mixed_positions_and_overhead():
    assert frontier(110, 10, 100, 25, 0.25) == (5000, 1250)
    with pytest.raises(ValueError):
        frontier(10, 20, 1, 1, 0)
    for args in ((-1, 2, 1), (1, 0, 0), (1, 1, 2), (1, float("inf"), 1)):
        with pytest.raises(ValueError):
            Work(*args).seconds()
