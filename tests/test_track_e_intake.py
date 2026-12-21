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


def test_reconcile_offline_evidence():
    from lean_corpus.track_e import evidence, projection, sidecar

    stage, _, src, t = fixture()
    row = stage["rows"][0]
    local = row["local_receipt"]
    local.update(refs=[], proof=["True.intro"])
    tagged = [0, ["const", [None, "True"], []]]
    row["compiled_keys"]["tagged"] = digest(tagged)
    source = stage["source_reviews"]["p"]
    source["license"] = sha("grant")
    a, end = local["offsets"]
    obs = dict(
        type=tagged,
        name="simple",
        nameEnd=a + 14,
        assignment=a + 22,
        stop=end,
        ranges=[[a + 15, a + 16], [a + 17, a + 21]],
    )
    h = digest(0)
    stage_hash = sha(canonical(stage) + "\n")
    c, members, views, private = projection.assemble(
        stage, stage_hash, {"k": h}, {"k": obs}, src
    )
    original = sidecar.digest_record(row, members[0], views[0], private[h], source)
    _, _, audit, _ = intake.prepare(stage, private, src, t)
    item = dict(
        evidence=private[h]["evidence"],
        row=row,
        type=tagged,
        example_id=audit[0]["example_id"],
        source_id=audit[0]["source_id"],
        receipt_sha256=audit[0]["receipt_sha256"],
    )
    cohort = dict(
        strict=[item],
        context_only=[],
        uses=[],
        source_reviews=stage["source_reviews"],
        licenses={sha("grant"): "grant"},
        modules={"test": {}},
        software=c["software"],
        staging=stage_hash,
        projection=digest(c),
        batch="synthetic",
    )

    def check(cohort):
        return evidence.reconcile(
            cohort,
            [original],
            batch="synthetic",
            staging=stage_hash,
            commitment=digest(c),
        )

    assert check(cohort) == dict(strict=1, types=1, context_only=0, uses=[])
    for rows in (
        [],
        [item, item],
        [dict(item, type=[])],
        [dict(item, receipt_sha256="wrong")],
    ):
        with pytest.raises(ValueError):
            check(dict(cohort, strict=rows))
    # A proof-bearing member cannot silently become context-only.
    with pytest.raises(ValueError):
        check(dict(cohort, strict=[], context_only=members))
    with pytest.raises(ValueError):
        check(dict(cohort, licenses={sha("grant"): "altered"}))


def test_reconstruction_uses_original_module_prefix():
    from lean_corpus.track_e import original

    stage, _, src, _ = fixture()
    row = stage["rows"][0]
    r = dict(
        path="test",
        spans=[row["syntax"]],
        held=[],
        prefix_end=len(src["test"]),
        prefix=sha(src["test"].decode()),
        driver="parser",
        output="output",
    )
    assert original.parser_map([row], src, [r])["test"]["count"] == 1
    for reports in (
        [],
        [r, r],
        [dict(r, held=["k"])],
        [dict(r, prefix_end=r["prefix_end"] - 1)],
    ):
        with pytest.raises(ValueError):
            original.parser_map([row], src, reports)
    with pytest.raises(ValueError):
        original.parser_map([row], {"test": b"X" + src["test"][1:]}, [r])
