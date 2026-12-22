import pytest

from lean_corpus.common import digest
from lean_corpus.track_e import original


def test_offer_requires_pinned_receipt_and_crosswalk(monkeypatch):
    batch = "e-screen-demo"
    record = dict(
        offer=dict(batch_id=batch, roles=dict(proof_supervision=5)),
        uses=[],
        subset="a" * 64,
        retained=3,
    )
    with pytest.raises(ValueError):
        original.scope(record, "b" * 64)
    monkeypatch.setitem(original._SCOPES, batch, (digest(record), "b" * 64, 5, 4, 0, 3))
    assert original.scope(record, "b" * 64) == dict(
        strict=5, types=4, context_only=0, uses=[]
    )
    with pytest.raises(ValueError):
        original.scope(record, "c" * 64)
    with pytest.raises(ValueError):
        original.scope(dict(record, subset="f" * 64), "b" * 64)


def test_parser_recipe_binds_original_module():
    from lean_corpus.track_e import fixture

    path = "Nyll/Fixture.lean"
    raw = b"theorem demo : True := True.intro"
    span = dict(proof=[22, len(raw)])
    row = dict(local_receipt=dict(path=path), syntax=span)
    report = dict(
        path=path, held=[], spans=[span], prefix_end=len(raw),
        prefix=fixture.sha(raw.decode()), driver="driver", output="output",
        semantic_module="Nyll.Fixture",
    )
    assert original.parser_map([row], {path: raw}, [report])[path]["semantic_module"] == "Nyll.Fixture"
    with pytest.raises(ValueError, match="parser main module drift"):
        original.parser_map([row], {path: raw}, [dict(report, semantic_module="Task")])


def test_source_only_is_exact_and_auditable():
    from lean_corpus.track_e import dense, fixture

    x = dict(
        example_id="x",
        family_id="family",
        environment_id="env",
        problem_id="problem",
        proof_id="proof",
        kind="proof",
        input_lean="theorem demo (P : Prop) : P → P :=",
        target_lean=" fun p => p",
    )
    rec = dict(example_id="x", handle="handle")
    a = dict(
        example_id="x",
        result="valid",
        teacher="none",
        receipt_sha256=digest(rec),
        context_sha256="c" * 64,
        original_sha256=fixture.sha(x["input_lean"] + x["target_lean"]),
    )
    (y,), (audit,), (receipt,) = dense.project([x], [a], [rec])
    assert y["kind"] == "source" and y["target_lean"] is None
    assert y["input_lean"] == x["input_lean"] + x["target_lean"]
    assert receipt["original"] == "x" and y["example_id"] != receipt["original"]
    assert (
        audit["permitted_use"] == "source_lm"
        and digest(receipt) == audit["receipt_sha256"]
    )
    with pytest.raises(ValueError):
        dense.project([dict(x, target_lean=" by sorry")], [a], [rec])
    with pytest.raises(ValueError):
        dense.project([x, x], [a], [rec])


def test_domain_receipts_limit_mathlib_grants_to_selected_subsets():
    domain = {
        batch: original._SCOPES[batch]
        for batch in original._MATHLIB_BATCHES
        if batch.startswith("e-screen-domain")
    }
    assert len(domain) == 5
    assert sum(scope[2] for scope in domain.values()) == 2135
    assert sum(scope[5] for scope in domain.values()) == 92
    assert len({scope[0] for scope in domain.values()}) == 5
    assert len({scope[1] for scope in domain.values()}) == 2
    assert all(scope[4] == 0 and 0 < scope[5] < scope[2] for scope in domain.values())
    assert "e-screen-domaingroups-20261221-01" not in original._MATHLIB_BATCHES
    with pytest.raises(ValueError):
        original.scope(
            {"offer": {"batch_id": "e-screen-domaingroups-20261221-01"}}, "0" * 64
        )


def test_followup_mathlib_grants_exclude_empty_nested_selection():
    scopes = [
        original._SCOPES[name]
        for name in original._MATHLIB_BATCHES
        if name.startswith(("e-screen-wide", "e-screen-ext", "e-screen-nest"))
    ]
    assert len(scopes) == 13
    assert len({s[0] for s in scopes}) == 13
    assert len({s[1] for s in scopes}) == 4
    assert sum(s[2] for s in scopes) == 3108
    assert sum(s[5] for s in scopes) == 144
    assert all(s[4] == 0 and 0 < s[5] < s[2] for s in scopes)
    assert "e-screen-nesta-20261221-01" not in original._MATHLIB_BATCHES
    assert "e-screen-nesta-20261221-01" not in original._SCOPES


def test_long_distribution_scopes_exclude_timed_out_group():
    pilot = original._SCOPES["e-screen-distlongpilot-20261221-01"]
    final = original._SCOPES["e-screen-distlongb-20261221-01"]
    assert pilot[0] != final[0] and pilot[1] == final[1]
    assert pilot[2:] == (12, 12, 0, 10)
    assert final[2:] == (49, 49, 0, 43)
    assert "e-screen-distlonga-20261221-01" not in original._SCOPES


def test_middle_mathlib_grants_match_only_nonempty_selections():
    scopes = [
        original._SCOPES[f"e-screen-mid{lane}-20261221-01"] for lane in ("a", "b")
    ]
    assert scopes[0][0] != scopes[1][0] and scopes[0][1] == scopes[1][1]
    assert [s[2:] for s in scopes] == [(62, 62, 0, 4), (63, 63, 0, 2)]
    for registry in (original._MATHLIB_BATCHES, original._SCOPES):
        assert {b for b in registry if b.startswith("e-screen-mid")} == {
            "e-screen-mida-20261221-01",
            "e-screen-midb-20261221-01",
        }


def test_order_and_distribution_grants_bind_distinct_screenings():
    math = "e-screen-frontorder0-20261221-01"
    distribution = "e-screen-extralane5-20261221-01"
    assert original._SCOPES[math][2:] == (133, 133, 0, 4)
    assert original._SCOPES[distribution][2:] == (23, 23, 0, 19)
    assert original._SCOPES[math][1] != original._SCOPES[distribution][1]
    assert math in original._MATHLIB_BATCHES
    assert distribution not in original._MATHLIB_BATCHES
    assert "e-screen-frontorder1-20261221-01" not in original._SCOPES


def test_horizontal_grant_excludes_all_empty_selections():
    batch = "e-screen-horizlane1-20261221-01"
    assert original._SCOPES[batch][2:] == (111, 111, 0, 1)
    for registry in (original._MATHLIB_BATCHES, original._SCOPES):
        assert {b for b in registry if b.startswith("e-screen-horizlane")} == {batch}


def test_parallel_grants_only_consumer_positive_scopes():
    retained = {"parnumbers0": 10, "parrings1": 3, "parlinear0": 36, "parlinear1": 2}
    batches = {f"e-screen-{tag}-20261221-01" for tag in retained}
    for registry in (original._MATHLIB_BATCHES, original._SCOPES):
        assert {b for b in registry if b.startswith("e-screen-par")} == batches
    for tag, count in retained.items():
        assert original._SCOPES[f"e-screen-{tag}-20261221-01"][5] == count


def test_external_lineage_preserves_mit_grant_and_exact_scope():
    from lean_corpus.track_e import intake, source_review

    batch = "e-screen-jamesbhpt-20261222-01"
    pin = dict(
        origin=source_review.JAMES_ORIGIN,
        revision=source_review.JAMES_REVISION,
        grant=source_review.JAMES_GRANT,
        module="BHPT/Fixture.lean",
        teacher=None,
        review=dict(license="MIT", sha256="a" * 64, upstream_path="BHPT/BHPT/Fixture.lean"),
    )
    manifest = dict(
        render_policy_id=intake.RENDER, producer_commit="b" * 40,
        batch_id="e-original-fixture", exclusion_digest="c" * 64,
        files=[dict(path="examples.parquet", sha256="d" * 64)],
    )
    cohort = dict(
        batch=batch, licenses={source_review.JAMES_GRANT: "synthetic test grant"},
        draft="e" * 64, rights="f" * 64, projection="1" * 64, staging="2" * 64,
    )
    result = original.lineage(manifest, "3" * 64, cohort, dict(sources={"s": pin}), "4" * 64)
    assert {node["license"] for node in result["nodes"].values()} == {"MIT"}
    root_pin = dict(pin, module="BHPT.lean",
                    review=dict(pin["review"], upstream_path="BHPT/BHPT.lean"))
    result = original.lineage(manifest, "3" * 64, cohort, dict(sources={"s": root_pin}), "4" * 64)
    assert {node["license"] for node in result["nodes"].values()} == {"MIT"}
    tautology_pin = dict(
        pin, origin=source_review.TAUTOLOGY_ORIGIN,
        revision=source_review.TAUTOLOGY_REVISION, grant=source_review.TAUTOLOGY_GRANT,
        module="Tautology/Fixture.lean",
        review=dict(pin["review"], upstream_path="Tautology/Fixture.lean"),
    )
    tautology_cohort = dict(
        cohort, batch=original._TAUTOLOGY_BATCH,
        licenses={source_review.TAUTOLOGY_GRANT: "synthetic test grant"}
    )
    result = original.lineage(manifest, "3" * 64, tautology_cohort,
                              dict(sources={"s": tautology_pin}), "4" * 64)
    assert {node["license"] for node in result["nodes"].values()} == {"MIT"}
    with pytest.raises(ValueError):
        original.lineage(manifest, "3" * 64, cohort,
                         dict(sources={"s": tautology_pin}), "4" * 64)
    with pytest.raises(ValueError):
        original.lineage(manifest, "3" * 64, dict(cohort, batch="unreviewed"),
                         dict(sources={"s": pin}), "4" * 64)


def test_economics_lineage_binds_compiler_dependency_notices(monkeypatch):
    from lean_corpus.track_e import intake

    grant = "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"
    name = "MathEconLib/Fixture.lean"
    file = dict(license="Apache-2.0", sha256="a" * 64, upstream_path=name)
    pin = dict(
        origin="matheconlib/matheconlib",
        revision="d8863a6e174d5c6d210595c9367280f187fda8bf",
        grant=grant, module=name, teacher=None, review=file,
    )
    dependencies = {"fixture": dict(license="MIT", revision="1" * 40, notice="2" * 64, uses=[])}
    review = dict(files={name: file}, dependency_notices=dependencies, environment=["fixture"])
    monkeypatch.setattr(original, "_ECON_DEPENDENCIES", digest(dependencies))
    monkeypatch.setattr(original, "_ECON_ENVIRONMENT", digest(review["environment"]))
    cohort = dict(
        batch=original._ECON_BATCH, licenses={grant: "synthetic test grant"},
        source_reviews={"fixture": review}, draft="e" * 64, rights="f" * 64,
        projection="1" * 64, staging="2" * 64,
    )
    manifest = dict(
        render_policy_id=intake.RENDER, producer_commit="b" * 40,
        batch_id="e-original-fixture", exclusion_digest="c" * 64,
        files=[dict(path="examples.parquet", sha256="d" * 64)],
    )
    lineage = original.lineage(manifest, "3" * 64, cohort, dict(sources={"s": pin}), "4" * 64)
    source, = [node for node in lineage["nodes"].values() if node["role"] == "source"]
    assert source["evidence"]["compiler_dependencies"] == dependencies
    with pytest.raises(ValueError):
        original.lineage(
            manifest, "3" * 64,
            dict(cohort, source_reviews={"fixture": dict(review, dependency_notices={})}),
            dict(sources={"s": pin}), "4" * 64,
        )


def test_screen19_pinned_positive_scope():
    expected = {
        "e-screen-nested2taut-20261222-01": (792, 792, 0, 723),
        "e-screen-nested2jamesbhpt-20261222-01": (94, 94, 0, 90),
        "e-screen-nested2jameserdosposa-20261222-01": (4, 4, 0, 3),
        "e-screen-nested2jamespivotgray-20261222-01": (102, 102, 0, 49),
        "e-screen-nested2mathecon-20261222-01": (1, 1, 0, 1),
    }
    assert {name for name in original._SCOPES if name.startswith("e-screen-nested2")} == set(expected)
    for name, counts in expected.items():
        assert original._SCOPES[name][2:] == counts
        registry = (
            original._JAMES_BATCHES if name.startswith("e-screen-nested2james")
            else original._TAUTOLOGY_BATCHES if name.startswith("e-screen-nested2taut")
            else original._ECON_BATCHES
        )
        assert name in registry


def test_external_apache_lineage_requires_exact_review_and_file(monkeypatch):
    from lean_corpus.track_e import intake, source_review

    batch = "e-screen-differentialnative-20261222-01"
    assert {name: original._SCOPES[name][5] for name in original._EXTERNAL_APACHE_REVIEWS} == {
        "e-screen-mathfinvolume-20261222-01": 144,
        batch: 122,
        "e-screen-classfieldclean-20261222-01": 632,
        "e-screen-differentialscale-20261222-01": 236,
        "e-screen-classfieldpartial-20261222-01": 273,
        "e-screen-privaterecoverclassfieldpartial-20261222-01": 13,
        "e-screen-differentialvolume-20261222-01": 417,
        "e-screen-privaterecovergeometrynative-20261222-01": 138,
        "e-screen-privaterecovergeometryscale-20261222-01": 31,
        "e-screen-privaterecovergeometryvolume-20261222-01": 36,
        "e-screen-classfieldvolume-20261222-01": 140,
        "e-screen-infinitarynative-20261222-01": 30,
        "e-screen-yesmetapilot-20261222-01": 189,
        "e-screen-differentialbreadth-20261222-01": 470,
        "e-screen-infinitaryyesmeta-20261222-01": 13,
        "e-screen-yesmetavolume-20261222-01": 3,
        "e-screen-foundationpilot-20261222-01": 67,
        "e-screen-foundationexpansion-20261222-01": 534,
        "e-screen-alphacentauripilot-20261222-01": 48,
        "e-screen-differentialfinalbreadth0-20261222-01": 161,
        "e-screen-differentialfinalbreadth1-20261222-01": 197,
        "e-screen-differentialfinalbreadth2-20261222-01": 176,
        "e-screen-classfieldrecovery-20261222-01": 194,
        "e-screen-classfieldmemoryrecovery-20261222-01": 108,
        "e-screen-geometrymemoryrecovery-20261222-01": 65,
        "e-screen-differentialadditional-20261222-01": 106,
        "e-screen-infogeometrypilot-20261222-01": 42,
        "e-screen-infogeometryexpansion0-20261222-01": 1216,
        "e-screen-infogeometryexpansion1-20261222-01": 1206,
        "e-screen-infogeometryexpansion2-20261222-01": 1204,
        "e-screen-infogeometryexpansion3-20261222-01": 1200,
    }
    path = "DifferentialGeometry/Analysis/Fixture.lean"
    file = dict(license="Apache-2.0", sha256="a" * 64, upstream_path=path)
    dependencies = {"fixture": dict(license="MIT", revision="1" * 40, notice="2" * 64)}
    review = dict(
        origin=source_review.DIFFERENTIAL_ORIGIN,
        revision=source_review.DIFFERENTIAL_REVISION,
        license=source_review.DIFFERENTIAL_GRANT,
        files={path: file}, teacher=None, uses=[],
        modification="exact", permission="root grant",
        dependency_notices=dependencies, cache_provenance={"fixture": "3" * 64},
    )
    checksum = digest(review)
    monkeypatch.setitem(original._EXTERNAL_APACHE_REVIEWS, batch, (
        checksum, review["origin"], review["revision"], review["license"],
        source_review.DIFFERENTIAL_SCOPE,
    ))
    pin = dict(
        origin=review["origin"], revision=review["revision"], grant=review["license"],
        module=path, review=file, teacher=None, modification="exact", permission="root grant",
    )
    cohort = dict(
        batch=batch, licenses={review["license"]: "synthetic grant"},
        source_reviews={checksum: review}, draft="e" * 64, rights="f" * 64,
        projection="1" * 64, staging="2" * 64,
    )
    manifest = dict(
        render_policy_id=intake.RENDER, producer_commit="b" * 40,
        batch_id="e-original-fixture", exclusion_digest="c" * 64,
        files=[dict(path="examples.parquet", sha256="d" * 64)],
    )
    result = original.lineage(manifest, "3" * 64, cohort, dict(sources={"s": pin}), "4" * 64)
    source, = [node for node in result["nodes"].values() if node["role"] == "source"]
    assert source["evidence"]["compiler_dependencies"] == dependencies
    assert source["evidence"]["source_review_sha256"] == checksum
    with pytest.raises(ValueError):
        original.lineage(manifest, "3" * 64, dict(
            cohort, source_reviews={checksum: dict(review, cache_provenance={})}
        ), dict(sources={"s": pin}), "4" * 64)
    with pytest.raises(ValueError):
        original.lineage(manifest, "3" * 64, cohort, dict(sources={
            "s": dict(pin, module="DifferentialGeometry/External/Fixture.lean")
        }), "4" * 64)


def test_native_mit_lineage_binds_original_formal_directory(monkeypatch):
    from lean_corpus.track_e import intake, source_review

    batch = "e-screen-axelresearchpilot-20261222-01"
    assert {name: original._SCOPES[name][5] for name in original._EXTERNAL_MIT_REVIEWS} == {
        batch: 61,
        "e-screen-axeloverlapspilot-20261222-01": 4,
        "e-screen-axeloverlapsexpansion-20261222-01": 140,
        "e-screen-axelresearchexpansion-20261222-01": 130,
        "e-screen-axeloverlapsvolume-20261222-01": 51,
        "e-screen-axelresearchvolume-20261222-01": 367,
        "e-screen-axeloverlapswide-20261222-01": 5,
        "e-screen-axelresearchwide-20261222-01": 333,
        "e-screen-axelresearchbreadth-20261222-01": 349,
    }
    path = "SampleAlgebra/Proof.lean"
    file = dict(license="MIT", sha256="a" * 64, upstream_path="formal/" + path)
    review = dict(
        origin=source_review.AXEL_RESEARCH_ORIGIN, revision=source_review.AXEL_RESEARCH_REVISION,
        license=source_review.AXEL_GRANT, files={path: file}, teacher=None, uses=[],
        modification="exact", permission="root grant",
        dependency_notices={"fixture": dict(license="MIT", revision="1" * 40, notice="2" * 64)},
        cache_provenance={"fixture": "3" * 64},
        semantic_module_profile="approved-original-module-v1", source_dir="formal",
        library_inventory="5" * 64,
    )
    checksum = digest(review)
    monkeypatch.setitem(original._EXTERNAL_MIT_REVIEWS, batch, (
        checksum, review["origin"], review["revision"], review["license"], source_review.AXEL_SCOPE,
    ))
    pin = dict(
        origin=review["origin"], revision=review["revision"], grant=review["license"],
        module=path, review=file, teacher=None, modification="exact", permission="root grant",
    )
    cohort = dict(
        batch=batch, licenses={review["license"]: "synthetic grant"}, source_reviews={checksum: review},
        draft="e" * 64, rights="f" * 64, projection="1" * 64, staging="2" * 64,
    )
    manifest = dict(
        render_policy_id=intake.RENDER, producer_commit="b" * 40,
        batch_id="e-original-fixture", exclusion_digest="c" * 64,
        files=[dict(path="examples.parquet", sha256="d" * 64)],
    )
    result = original.lineage(manifest, "3" * 64, cohort, dict(sources={"s": pin}), "4" * 64)
    source, = [node for node in result["nodes"].values() if node["role"] == "source"]
    assert source["license"] == "MIT"
    assert source["evidence"]["original_module"] == "SampleAlgebra.Proof"
    assert source["evidence"]["library_inventory"] == "5" * 64
    with pytest.raises(ValueError):
        original.lineage(manifest, "3" * 64, cohort, dict(sources={
            "s": dict(pin, review=dict(file, upstream_path=path))
        }), "4" * 64)


def test_foundation_lineage_retains_source_and_porting_review(monkeypatch):
    from lean_corpus.track_e import intake, source_review

    batch = "e-screen-foundationpilot-20261222-01"
    path = "Foundation/Logic/Fixture.lean"
    file = dict(license="Apache-2.0", sha256="a" * 64, upstream_path=path)
    metadata = dict(
        source_metadata=source_review.FOUNDATION_METADATA,
        contribution_review=source_review.FOUNDATION_CONTRIBUTION_REVIEW,
        citation=source_review.FOUNDATION_CITATION,
        references=source_review.FOUNDATION_REFERENCES,
        compiler_options={"autoImplicit": False},
    )
    review = dict(
        metadata, origin=source_review.FOUNDATION_ORIGIN, revision=source_review.FOUNDATION_REVISION,
        license=source_review.FOUNDATION_GRANT, files={path: file}, teacher=None, uses=[],
        modification="exact", permission="root grant",
        dependency_notices={"fixture": dict(license="MIT", revision="1" * 40, notice="2" * 64)},
        cache_provenance={"fixture": "3" * 64},
        semantic_module_profile="approved-original-module-v1",
    )
    checksum = digest(review)
    monkeypatch.setitem(original._EXTERNAL_APACHE_REVIEWS, batch, (
        checksum, review["origin"], review["revision"], review["license"], source_review.FOUNDATION_SCOPE,
    ))
    pin = dict(
        origin=review["origin"], revision=review["revision"], grant=review["license"],
        module=path, review=file, teacher=None, modification="exact", permission="root grant",
    )
    cohort = dict(
        batch=batch, licenses={review["license"]: "synthetic grant"}, source_reviews={checksum: review},
        draft="e" * 64, rights="f" * 64, projection="1" * 64, staging="2" * 64,
    )
    manifest = dict(
        render_policy_id=intake.RENDER, producer_commit="b" * 40,
        batch_id="e-original-fixture", exclusion_digest="c" * 64,
        files=[dict(path="examples.parquet", sha256="d" * 64)],
    )
    result = original.lineage(manifest, "3" * 64, cohort, dict(sources={"s": pin}), "4" * 64)
    source, = [node for node in result["nodes"].values() if node["role"] == "source"]
    assert all(source["evidence"][k] == v for k, v in metadata.items())
