from copy import deepcopy

from lean_corpus.track_e.e_opt import SEMANTIC_FIELDS
from lean_corpus.track_e.replay_cache import replay_key, same_stable_pair


def test_replay_identity_requires_same_environment_prefix_and_checker():
    plan = dict(batch_frontend="a", boundary="b", bridge="c", driver="d",
                environment={"library": "one"}, internal={"runner": "e"},
                selection="first", uses=[])
    row = {"prefix": "p", "declaration": "d", "module": "Test"}
    key = replay_key(plan, "fixture", row)
    changed = deepcopy(plan)
    changed["selection"] = "second"
    assert replay_key(changed, "fixture", row) == key
    changed["environment"]["library"] = "other"
    assert replay_key(changed, "fixture", row) != key
    assert replay_key(plan, "fixture", dict(row, prefix="other")) != key


def test_cache_census_never_credits_failed_or_disagreeing_replays():
    call = {key: "same" for key in SEMANTIC_FIELDS}
    record = dict(item=dict(stable=True, paired=True, uses=[], normalized="type"),
                  calls=[call.copy(), call.copy()], uses=[])
    assert same_stable_pair(record, record)
    changed = deepcopy(record)
    changed["calls"][1]["proof_refs"] = ["changed"]
    assert not same_stable_pair(record, changed)
    changed["item"] = None
    assert not same_stable_pair(record, changed)
