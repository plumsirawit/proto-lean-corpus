from datetime import datetime, timezone

import pytest

from lean_corpus.common import canonical, digest
from lean_corpus.track_e import intake
from lean_corpus.track_e.fixture import sha


def fixture():
    notice = "/-\nCopyright 2026\nApache 2.0 license as described in the file LICENSE\nAuthors: Test\n-/"
    prefix = notice + "\n"
    head = "theorem simple : True :="
    body = " True.intro"
    raw = prefix + head + body
    a = len(prefix)
    b = a + len(head)
    c = len(raw)
    source = dict(
        origin="synthetic",
        revision="test",
        environment={},
        license="dummy",
        permission=None,
        teacher=None,
        modification="none",
        files={
            "test": dict(uses=[], license="Apache-2.0", notice=notice, sha256=sha(raw))
        },
    )
    x = dict(
        key="k",
        path="test",
        uses=[],
        paired=True,
        stable=True,
        compiled=True,
        axioms=[],
        environment=digest({}),
        revision="test",
        offsets=[a, c],
        prefix=sha(prefix),
        declaration=sha(head + body),
        body=sha(body),
        name="simple",
        evidence=digest("test"),
    )
    x["normalized"] = "t"
    row = dict(
        role="strict",
        parent="p",
        local_receipt=x,
        syntax=dict(key="k", assignment=[b - 2, b], statement=[a, b - 2], proof=[b, c]),
        compiled_keys=dict(key="k", local="t", uses=[]),
        uses=[],
    )
    row["syntax"]["uses"] = []
    stage = dict(rows=[row], uses=[], source_reviews={"p": source})
    ev = dict(
        staging=sha(canonical(stage) + "\n"),
        member=digest(row),
        handle="h",
        source=digest(source),
        role="proof_supervision",
        family="g",
        dependencies=digest([]),
    )
    return (
        stage,
        {"h": dict(key="k", evidence=ev)},
        {"test": raw.encode()},
        datetime.now(timezone.utc),
    )


def test_intake_roundtrip(tmp_path):
    args = fixture()
    archive, examples, audit, private = intake.prepare(*args)
    assert "sorry" in archive["problems"][0]["formal_statement"]
    assert (
        examples[0]["input_lean"] + examples[0]["target_lean"]
        == "theorem simple : True := True.intro"
    )
    assert audit[0]["permitted_use"] == "none" and audit[0]["exclusion"] == "pending"
    assert not private["uses"]
    out = intake.rehearse(tmp_path / "test", *args, "f" * 40)
    assert not out["uses"] and not out["training_authorization"]
    with pytest.raises(FileExistsError):
        intake.rehearse(tmp_path / "test", *args, "f" * 40)


def test_draft_rejects_scope_or_source_drift():
    stage, lookup, src, t = fixture()
    with pytest.raises(ValueError):
        intake.prepare(stage, {}, src, t)
    with pytest.raises(ValueError):
        intake.prepare(stage, lookup, {"test": src["test"] + b"\n"}, t)
    lookup["h"]["evidence"]["role"] = "context_only"
    with pytest.raises(ValueError):
        intake.prepare(stage, lookup, src, t)
