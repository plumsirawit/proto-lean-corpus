from lean_corpus.track_e.replay_schedule import order_modules


def test_module_order_is_deterministic_with_stable_ties():
    rows = [
        {"path": "C", "prefix_bytes": 30},
        {"path": "A", "prefix_bytes": 10},
        {"path": "B", "prefix_bytes": 30},
    ]
    assert [r["path"] for r in order_modules(rows)] == ["A", "B", "C"]
    assert [r["path"] for r in order_modules(rows, complexity_first=True)] == ["B", "C", "A"]
