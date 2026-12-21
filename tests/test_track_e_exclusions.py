from datetime import datetime, timezone
import pytest
from lean_corpus.track_e.exclusions import (
    SCHEMA,
    CHANNELS,
    POPULATIONS,
    FIELDS,
    commitment,
    verify_fixture,
)
from lean_corpus.common import digest

SCOPE = dict(policy=digest("policy"), split=digest("train"), use=digest("proof"))
ROW = {field: digest(field) for field in FIELDS}
SECOND = {**ROW, "declaration": digest("second")}
GROUP = digest("synthetic")
REQ = commitment({GROUP: [ROW, SECOND]}, **SCOPE)
NOTE = dict(
    schema=SCHEMA,
    scope="fixture_only",
    request=REQ,
    authority=digest("synthetic authority"),
    decision="pass",
    channels=list(CHANNELS),
    populations=list(POPULATIONS),
    valid_from="2026-12-21T00:00:00+00:00",
    valid_until="2026-12-22T00:00:00+00:00",
)
ARGS = dict(
    request=REQ,
    pinned_receipt=digest(NOTE),
    authority=NOTE["authority"],
    withdrawals=set(),
    now=datetime(2026, 12, 21, tzinfo=timezone.utc),
)


def test_no_admission_or_replay():
    assert verify_fixture(NOTE, **ARGS)["uses"] == []
    assert commitment({GROUP: [SECOND, ROW]}, **SCOPE) == REQ
    assert commitment({GROUP: [ROW]}, **SCOPE) != REQ
    with pytest.raises(ValueError):
        commitment({GROUP: [ROW, ROW]}, **SCOPE)
    for attr in SCOPE:
        assert (
            commitment({GROUP: [ROW, SECOND]}, **{**SCOPE, attr: digest("changed")})
            != REQ
        )
    for attr in FIELDS:
        changed = commitment(
            {GROUP: [{**ROW, attr: digest("changed")}, SECOND]}, **SCOPE
        )
        with pytest.raises(ValueError):
            verify_fixture(NOTE, **{**ARGS, "request": changed})
    for item in (REQ, digest(NOTE), NOTE["authority"]):
        with pytest.raises(ValueError):
            verify_fixture(NOTE, **{**ARGS, "withdrawals": {item}})
    with pytest.raises(ValueError):
        verify_fixture(
            NOTE, **{**ARGS, "now": datetime(2026, 12, 22, tzinfo=timezone.utc)}
        )


@pytest.mark.parametrize(
    "change",
    [
        {"decision": "partial"},
        {"authority": digest("unknown")},
        {"scope": "train"},
        {"channels": ["direct"]},
        {"populations": list(POPULATIONS[:-1])},
        {"match_list": ["synthetic"]},
    ],
)
def test_untrusted_or_incomplete(change):
    note = {**NOTE, **change}
    with pytest.raises(ValueError):
        verify_fixture(note, **{**ARGS, "pinned_receipt": digest(note)})
