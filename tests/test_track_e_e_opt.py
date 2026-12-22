from copy import deepcopy
import time

import pytest

from lean_corpus.common import read_json, write_json
from lean_corpus.track_e import e_opt


def test_budget_reservation_and_charge(tmp_path):
    p = tmp_path / 'budget.json'
    write_json(p, dict(schema='track-e/e-opt-budget-1', gpu_seconds=0, deadline_utc=int(time.time())+3600,
                       ceiling_core_seconds=1000, concurrent_core_ceiling=4,
                       charges=[], reservations=[]))
    e_opt.reserve(p, 'a', 2, 100)
    assert e_opt.totals(read_json(p)) == (0, 200, 2)
    with pytest.raises(ValueError, match='resource ceiling'):
        e_opt.reserve(p, 'b', 3, 100)
    with pytest.raises(ValueError, match='resource ceiling'):
        e_opt.reserve(p, 'b', 2, 500)
    e_opt.finish(p, 'a', 45, 'a'*64)
    assert e_opt.totals(read_json(p)) == (45, 0, 0)
    with pytest.raises(ValueError, match='already reconciled'):
        e_opt.finish(p, 'a', 45, 'a'*64)


def test_replay_comparison_checks_semantic_fields():
    a = {k: 'value' for k in e_opt.SEMANTIC_FIELDS}
    b = deepcopy(a); b['cost'] = {'wall_s': 1}
    assert e_opt.same_replay(a, b) == 'match'
    b['proof_refs'] = ['different']
    assert e_opt.same_replay(a, b) == 'disagree'
    b['error'] = 'held'
    assert e_opt.same_replay(a, b) == 'unresolved'


def test_unavailable_metrics_remain_visible():
    result = e_opt.measured_call_costs([{'cpu_s': 1.2, 'peak_rss_kib': 17}, None,
                                       {'cpu_s': None, 'peak_rss_kib': None}])
    assert result == {'cpu': 1.2, 'rss': 17, 'unpriced_calls': 2}
