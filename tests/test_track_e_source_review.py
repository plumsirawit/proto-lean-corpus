import pytest

from lean_corpus.track_e import library, source_review


def test_port_signal_requires_a_separate_word():
    for text in ("support of a measure", "transport of joint statistics", "report of an estimate", "transported from a smaller carrier"):
        assert not library.SIGNALS.search(text)
        assert not source_review.EXTRA_RIGHTS.search(text)
    assert library.SIGNALS.search("a port of another library")
    assert source_review.EXTRA_RIGHTS.search("a port of another library")
    assert library.SIGNALS.search("ported from another library")
    assert source_review.EXTRA_RIGHTS.search("ported from another library")


@pytest.mark.parametrize(
    "origin,revision,grant,path",
    [
        (source_review.JAMES_ORIGIN, source_review.JAMES_REVISION,
         source_review.JAMES_GRANT, "Pivot/Fixture.lean"),
        (source_review.TAUTOLOGY_ORIGIN, source_review.TAUTOLOGY_REVISION,
         source_review.TAUTOLOGY_GRANT, "Tautology/Fixture.lean"),
        (source_review.AXEL_RESEARCH_ORIGIN, source_review.AXEL_RESEARCH_REVISION,
         source_review.AXEL_GRANT, "formal/Example/Construction.lean"),
        (source_review.AXEL_OVERLAPS_ORIGIN, source_review.AXEL_OVERLAPS_REVISION,
         source_review.AXEL_GRANT, "formal/Example/Construction.lean"),
    ],
)
def test_exact_external_mit_candidate_scope(origin, revision, grant, path):
    raw = b"theorem fixture : True := by trivial"
    source = {
        "origin": origin,
        "revision": revision,
        "license": grant,
    }
    file = {
        "sha256": library.sha(raw.decode()),
        "license": "MIT",
        "review": "candidate",
        "notice": "",
        "upstream_path": path,
        "uses": [],
    }
    source_review.validate(source, file, raw, path)
    with pytest.raises(ValueError):
        source_review.validate(source, file, raw, "Unreviewed/Fixture.lean")
    with pytest.raises(ValueError):
        source_review.validate(dict(source, revision="wrong"), file, raw, path)
    restricted = b"/- Do not use for training. -/\n" + raw
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, sha256=library.sha(restricted.decode())),
                               restricted, path)


def test_axel_formal_scope_excludes_manuscripts_and_protected_paths():
    assert source_review.AXEL_SCOPE.fullmatch("formal/Example/Lemma.lean")
    for path in ("papers/Example.lean", "formal/Example/Benchmark/Hidden.lean",
                 "formal/Tests.lean", "formal/Example/miniF2F.lean"):
        assert not source_review.AXEL_SCOPE.fullmatch(path)


def test_axel_module_relative_anchor_is_bound_to_formal_srcdir():
    raw = b"theorem fixture : True := by trivial"
    source = dict(origin=source_review.AXEL_RESEARCH_ORIGIN,
                  revision=source_review.AXEL_RESEARCH_REVISION,
                  license=source_review.AXEL_GRANT)
    file = dict(sha256=library.sha(raw.decode()), license="MIT", review="candidate",
                notice="", upstream_path="formal/Example/Construction.lean", uses=[])
    source_review.validate(source, file, raw, "Example/Construction.lean")
    with pytest.raises(ValueError):
        source_review.validate(source, file, raw, "Other/Construction.lean")


def test_inherited_native_apache_grant_is_scoped_to_verified_root_notice():
    path = "DifferentialGeometry/Geometry/Fixture.lean"
    raw = b"theorem fixture : True := by trivial"
    source = dict(
        origin=source_review.DIFFERENTIAL_ORIGIN,
        revision=source_review.DIFFERENTIAL_REVISION,
        license=source_review.DIFFERENTIAL_GRANT,
        notice_sha256=source_review.DIFFERENTIAL_NOTICE,
    )
    file = dict(
        sha256=library.sha(raw.decode()), license="Apache-2.0", review="candidate",
        upstream_path=path, notice="", uses=[],
    )
    source_review.validate(source, file, raw, path)
    with pytest.raises(ValueError):
        source_review.validate(dict(source, notice_sha256="wrong"), file, raw, path)
    with pytest.raises(ValueError):
        external = "DifferentialGeometry/External/Fixture.lean"
        source_review.validate(source, dict(file, upstream_path=external), raw, external)
    adapted = b"/- adapted from a third party -/\n" + raw
    with pytest.raises(ValueError):
        source_review.validate(
            source, dict(file, sha256=library.sha(adapted.decode())), adapted, path
        )


def test_infinitary_main_library_scope_keeps_third_party_material_held():
    raw = b"theorem fixture : True := by trivial"
    source = dict(
        origin=source_review.INFINITARY_ORIGIN,
        revision=source_review.INFINITARY_REVISION,
        license=source_review.INFINITARY_GRANT,
        notice_sha256=source_review.INFINITARY_NOTICE,
    )
    path = "InfinitaryCombinatorics/PCF/Fixture.lean"
    file = dict(
        sha256=library.sha(raw.decode()), license="Apache-2.0", review="candidate",
        upstream_path=path, notice="", uses=[],
    )
    source_review.validate(source, file, raw, path)
    for other in ("Principles/Suslin/Fixture.lean", "Formalizations/Fixture.lean"):
        with pytest.raises(ValueError):
            source_review.validate(source, dict(file, upstream_path=other), raw, other)
    adapted = b"/- copied from a third-party work -/\n" + raw
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, sha256=library.sha(adapted.decode())), adapted, path)


def test_yesmetazfc_scope_holds_arithmetic_adaptation():
    raw = b"def fixture : Prop := True"
    source = dict(
        origin=source_review.YESMETA_ORIGIN,
        revision=source_review.YESMETA_REVISION,
        license=source_review.YESMETA_GRANT,
        notice_sha256=source_review.YESMETA_NOTICE,
    )
    path = "YesMetaZFC/SetTheory/Fixture.lean"
    file = dict(
        sha256=library.sha(raw.decode()), license="Apache-2.0", review="candidate",
        upstream_path=path, notice="", uses=[],
    )
    source_review.validate(source, file, raw, path)
    ordinal = "YesMetaZFC/SetTheory/Ord/Arithmetic/Fixture.lean"
    source_review.validate(source, dict(file, upstream_path=ordinal), raw, ordinal)
    for other in (
        "YesMetaZFC/Logic/Arithmetic/Fixture.lean",
        "YesMetaZFC/Model/Arithmetic.lean",
        "temp/Fixture.lean",
    ):
        with pytest.raises(ValueError):
            source_review.validate(source, dict(file, upstream_path=other), raw, other)
    adapted = b"/- Material from BMS-Well-Ordering-Lean. -/\n" + raw
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, sha256=library.sha(adapted.decode())), adapted, path)


def test_foundation_non_arithmetic_scope_requires_exact_porting_and_citation_evidence():
    path = "Foundation/Logic/Fixture.lean"
    raw = b"theorem fixture : True := by trivial"
    source = dict(
        origin=source_review.FOUNDATION_ORIGIN,
        revision=source_review.FOUNDATION_REVISION,
        license=source_review.FOUNDATION_GRANT,
        source_metadata=source_review.FOUNDATION_METADATA,
        contribution_review=source_review.FOUNDATION_CONTRIBUTION_REVIEW,
        citation=source_review.FOUNDATION_CITATION,
        references=source_review.FOUNDATION_REFERENCES,
    )
    file = dict(
        sha256=library.sha(raw.decode()), license="Apache-2.0", review="candidate",
        upstream_path=path, notice="", uses=[],
    )
    source_review.validate(source, file, raw, path)
    for other in ("Foundation/FirstOrder/Arithmetic/Fixture.lean",
                  "Foundation/Vorspiel/Arithmetic.lean", "Foundation/Benchmark/Fixture.lean"):
        with pytest.raises(ValueError):
            source_review.validate(source, dict(file, upstream_path=other), raw, other)
    with pytest.raises(ValueError):
        source_review.validate(dict(source, contribution_review="wrong"), file, raw, path)
    adapted = b"/- Ported from AlphaCentauri. -/\n" + raw
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, sha256=library.sha(adapted.decode())), adapted, path)


def test_foundation_signal_review_requires_exact_bytes_and_receipt(monkeypatch):
    path = source_review.FOUNDATION_METAMATH_PATH
    raw = b"/- adapted from a separately reviewed formal source -/\ntheorem fixture : True := by trivial"
    checksum = library.sha(raw.decode())
    monkeypatch.setitem(source_review.FOUNDATION_REVIEWED_SIGNALS, path, checksum)
    source = dict(
        origin=source_review.FOUNDATION_ORIGIN,
        revision=source_review.FOUNDATION_REVISION,
        license=source_review.FOUNDATION_GRANT,
        source_metadata=source_review.FOUNDATION_METADATA,
        contribution_review=source_review.FOUNDATION_CONTRIBUTION_REVIEW,
        citation=source_review.FOUNDATION_CITATION,
        references=source_review.FOUNDATION_REFERENCES,
        source_signal_review=source_review.FOUNDATION_SIGNAL_REVIEW,
        metamath_fv3_receipt=source_review.FOUNDATION_METAMATH_RECEIPT,
    )
    file = dict(sha256=checksum, license="Apache-2.0", review="candidate",
                upstream_path=path, notice="", uses=[])
    source_review.validate(source, file, raw, path)
    with pytest.raises(ValueError):
        source_review.validate(dict(source, metamath_fv3_receipt="unbound"), file, raw, path)
    changed = raw + b"\n"
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, sha256=library.sha(changed.decode())), changed, path)


def test_alphacentauri_requires_pinned_provenance_and_excludes_open_problem_material():
    path = "AlphaCentauri/Logic/Fixture.lean"
    raw = b"theorem fixture : True := by trivial"
    source = dict(
        origin=source_review.ALPHACENTAURI_ORIGIN,
        revision=source_review.ALPHACENTAURI_REVISION,
        license=source_review.ALPHACENTAURI_GRANT,
        source_metadata=source_review.ALPHACENTAURI_METADATA,
        contribution_review=source_review.ALPHACENTAURI_CONTRIBUTION,
        references=source_review.ALPHACENTAURI_REFERENCES,
        source_inventory=source_review.ALPHACENTAURI_INVENTORY,
        source_manifest=source_review.ALPHACENTAURI_MANIFEST,
    )
    file = dict(
        sha256=library.sha(raw.decode()), license="Apache-2.0", review="candidate",
        upstream_path=path, notice="", uses=[],
    )
    source_review.validate(source, file, raw, path)
    with pytest.raises(ValueError):
        source_review.validate(dict(source, source_inventory="wrong"), file, raw, path)
    for other in ("AlphaCentauri/Zoo/Fixture.lean", "AlphaCentauri/Benchmark/Fixture.lean"):
        with pytest.raises(ValueError):
            source_review.validate(source, dict(file, upstream_path=other), raw, other)
    for added in (b"open_problem fixture : True", b"/- Ported from an unknown source. -/"):
        data = raw + b"\n" + added
        with pytest.raises(ValueError):
            source_review.validate(source, dict(file, sha256=library.sha(data.decode())), data, path)



def test_infogeometry_root_grant_and_upstream_path_are_bound(monkeypatch):
    path = "InfoGeometry/Algebra/Fixture.lean"
    raw = b"theorem fixture : True := by trivial\n"
    sha = library.sha(raw.decode())
    monkeypatch.setitem(source_review.INFOGEOMETRY_PILOT_SOURCES, path, sha)
    source = dict(
        origin=source_review.INFOGEOMETRY_ORIGIN,
        revision=source_review.INFOGEOMETRY_REVISION,
        license=source_review.INFOGEOMETRY_GRANT,
        notice_sha256=source_review.INFOGEOMETRY_NOTICE,
        source_manifest=source_review.INFOGEOMETRY_SOURCE_MANIFEST,
        source_inventory=source_review.INFOGEOMETRY_INVENTORY,
        derived_build_plan=source_review.INFOGEOMETRY_BUILD_PLAN,
        citation=source_review.INFOGEOMETRY_CITATION,
        original_configuration=source_review.INFOGEOMETRY_ORIGINAL_CONFIG,
    )
    file = dict(sha256=sha, notice="", license="Apache-2.0", review="candidate",
                upstream_path="lean/" + path, uses=[])
    source_review.validate(source, file, raw, path)
    with pytest.raises(ValueError):
        source_review.validate(source, dict(file, upstream_path=path), raw, path)
    with pytest.raises(ValueError):
        source_review.validate(dict(source, source_inventory="0" * 64), file, raw, path)
    with pytest.raises(ValueError):
        source_review.validate(source, file, raw + b" ", path)
