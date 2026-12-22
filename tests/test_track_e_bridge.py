import json

import pytest

from lean_corpus.common import digest
from lean_corpus.track_e import bridge

MODULE = "Init.Data.Nat.Basic"
TRUE = [0, ["const", [None, "True"], []]]
OBSERVED = dict(
    owner=MODULE,
    name="sample",
    repr="synthetic",
    tagged=TRUE,
    axioms=[],
    type_constants=["True"],
    proof_constants=["True.intro"],
)
ROW = dict(
    name="sample",
    key="a",
    stable=True,
    compiled=True,
    uses=[],
    axioms=[],
    refs=["True"],
    proof=["True.intro"],
    normalized=digest([0, "synthetic"]),
)


def dual(**changes):
    text = "DUAL " + json.dumps(dict(OBSERVED, **changes)) + "\n"
    return bridge.join(MODULE, [ROW], text)[0]


def test_type_stamp():
    # Public synthetic control, independently emitted by Lean 4.37.0-rc2.
    assert (
        dual()["tagged"]
        == "3b715ac1f9c94757785a4a071a4e132f39020a804c09fe82d1e61651b0ee8bbb"
    )
    assert dual()["uses"] == []
    assert "import all Init.Data.Nat.Basic\n" in bridge.query(MODULE, ["sample"])
    assert bridge.pins()["tools"]["lean"] == "leanprover/lean4:v4.37.0-rc2"


def test_only_allowlisted_module_syntax():
    for module, names in [
        (MODULE + "\nopen Lean", ["t"]),
        ("Other", ["t"]),
        (MODULE, ["a", "a"]),
        (MODULE, ['x"']),
        (MODULE, ["x\n"]),
    ]:
        with pytest.raises(ValueError):
            bridge.query(module, names)


def test_compiler_drift():
    for changes in [
        dict(repr="x"),
        dict(tagged=[1, TRUE[1]]),
        dict(owner="Foreign"),
        dict(name="x"),
        dict(proof_constants=[]),
        dict(axioms=["sorryAx"]),
    ]:
        with pytest.raises(ValueError):
            dual(**changes)
    with pytest.raises(ValueError):
        bridge.join(MODULE, [ROW], "")


def test_equivalence_classes_must_match_in_both_directions():
    x = dual()
    y = dict(x, key="b")
    z = dict(x, key="c", local="other", tagged="different")
    summary = bridge.compare([x, y, z])
    assert summary == bridge.compare([z, y, x]) and summary["types"] == 2
    for changed in [dict(y, tagged="different"), dict(y, local="other"), x]:
        with pytest.raises(ValueError):
            bridge.compare([x, changed, z])


def test_mathlib_compiled_support_is_separate_from_local_pair():
    m = "Mathlib.Algebra.Field.Basic"
    x = dict(
        ROW,
        path=m.replace(".", "/") + ".lean",
        evidence="a",
        paired=True,
        compiled=False,
    )
    y = dict(OBSERVED, owner=m)
    second = dict(x, key="b", name="sample2")
    lines = [y, dict(y, name="sample2", proof_constants=["different"])]

    def compare(items):
        return bridge.corroborate(
            m, [x, second], "".join("DUAL " + json.dumps(item) + "\n" for item in items)
        )

    a, b = compare(lines)
    assert a["local_receipt"]["compiled"] and not x["compiled"]
    assert a["compiled_keys"]["local"] == x["normalized"]
    assert a["local_receipt"]["evidence"] != x["evidence"]
    assert b["status"] == "support_disagreement" and "local_receipt" not in b
    for bad in [lines[::-1], lines[:1], [dict(y, repr="different"), lines[1]]]:
        with pytest.raises(ValueError):
            compare(bad)
    with pytest.raises(ValueError):
        bridge.query(m + ".Unreviewed", ["sample"])
    with pytest.raises(ValueError):
        bridge.corroborate(m, [dict(x, path="other")], "DUAL " + json.dumps(y))


def test_std_uses_repository_paths_and_scoped_modules():
    m = "Std.Data.TreeSet.Lemmas"
    x = dict(
        ROW,
        path="src/Std/Data/TreeSet/Lemmas.lean",
        evidence="a",
        paired=True,
        compiled=False,
    )
    line = "DUAL " + json.dumps(dict(OBSERVED, owner=m))
    assert "import all Std.Data.TreeSet.Lemmas\n" in bridge.query(m, ["sample"])
    assert bridge.corroborate(m, [x], line)[0]["status"] == "matched"
    with pytest.raises(ValueError):
        bridge.corroborate(m, [dict(x, path=x["path"][4:])], line)
    with pytest.raises(ValueError):
        bridge.query("Std.Data.Other.Lemmas", ["sample"])


def test_long_proof_modules_are_explicit():
    module = "Std.Data.Internal.List.Associative"
    assert module in bridge.STD_LONG
    assert f"import all {module}\n" in bridge.query(module, ["exampleThm"])
    with pytest.raises(ValueError):
        bridge.query(module + ".Other", ["exampleThm"])


def test_distribution_scope_binds_original_path():
    name = "Init.Grind.Ring.Field"
    line = "DUAL " + json.dumps(dict(OBSERVED, owner=name)) + "\n"
    row = dict(
        ROW,
        compiled=False,
        paired=True,
        path="src/Init/Grind/Ring/Field.lean",
        evidence="sample",
    )
    assert bridge.corroborate(name, [row], line)[0]["status"] == "matched"
    with pytest.raises(ValueError):
        bridge.corroborate(name, [dict(row, path="other.lean")], line)
    with pytest.raises(ValueError):
        bridge.query(name + "Extra", ["sample"])


def test_mathlib_domain_sample_is_finite_and_explicit():
    assert len(bridge.MATHLIB_DOMAINS) == 90
    assert not bridge.MATHLIB_DOMAINS.intersection(bridge.MATHLIB_SAMPLE)
    assert digest(sorted(bridge.MATHLIB_DOMAINS)) == (
        "5d60532962d3edc40d164b6b90b471c66530c5181d13ea0a91efcbbb64849100"
    )
    for module in bridge.MATHLIB_DOMAINS:
        assert f"import all {module}\n" in bridge.query(module, ["probe"])
    with pytest.raises(ValueError):
        bridge.query("Mathlib.LinearAlgebra.Span.Basic.Unreviewed", ["probe"])


def test_mathlib_breadth_is_disjoint_and_exact():
    assert len(bridge.MATHLIB_BREADTH) == 145
    assert bridge.MATHLIB_BREADTH.isdisjoint(
        bridge.MATHLIB_DOMAINS | bridge.MATHLIB_SAMPLE
    )
    assert digest(sorted(bridge.MATHLIB_BREADTH)) == (
        "0b5fe4e12269f1cc441e2122e711de3bfaae1dc9945be3ce2c1063e35675be1a"
    )
    for module in bridge.MATHLIB_BREADTH:
        assert f"import all {module}\n" in bridge.query(module, ["probe"])
        with pytest.raises(ValueError):
            bridge.query(module + ".Unreviewed", ["probe"])


def test_mathlib_extension_is_disjoint_and_exact():
    assert len(bridge.MATHLIB_EXTENSION) == 89
    assert bridge.MATHLIB_EXTENSION.isdisjoint(
        bridge.MATHLIB_BREADTH | bridge.MATHLIB_DOMAINS | bridge.MATHLIB_SAMPLE
    )
    assert digest(sorted(bridge.MATHLIB_EXTENSION)) == (
        "2db6c2791a81bde4fcb8ea558a7d4135a6b77f05cce356fb9fd29ed31520a77f"
    )
    for module in bridge.MATHLIB_EXTENSION:
        assert f"import all {module}\n" in bridge.query(module, ["probe"])
        with pytest.raises(ValueError):
            bridge.query(module + ".Unreviewed", ["probe"])


def test_new_owner_probes_require_explicit_intake_modules():
    dist = bridge.DISTRIBUTION_EXPANSION
    math = bridge.MATHLIB_FRONTIER
    assert len(dist) == 108 and len(math) == 242
    assert dist.isdisjoint(
        bridge.STD_LONG | bridge.STD_SAMPLE | bridge.DISTRIBUTION_SAMPLE
    )
    assert math.isdisjoint(
        bridge.MATHLIB_SAMPLE
        | bridge.MATHLIB_DOMAINS
        | bridge.MATHLIB_BREADTH
        | bridge.MATHLIB_EXTENSION
    )
    assert (
        digest(sorted(dist))
        == "e2bc715027d2e2ec3396ee1ba79cee6c59297f677c2ac495495731859a31a109"
    )
    assert (
        digest(sorted(math))
        == "f07fd30c33602e2ec03a54d61562b979508b3f2471b74b60f4f0c9ab5240411a"
    )
    for module in dist | math:
        assert f"import all {module}\n" in bridge.query(module, ["probe"])
        with pytest.raises(ValueError, match="outside sample"):
            bridge.corroborate(module + ".Unreviewed", [{}], "")



def test_horizontal_modules_are_disjoint_from_prior_production():
    modules = bridge.MATHLIB_HORIZONTAL
    assert len(modules) == 68
    assert digest(sorted(modules)) == "6317e6e1da2b0f1f3b243bc0e03c50435c6552310d05371af0557d9deb40d7b0"
    assert modules.isdisjoint(
        bridge.MATHLIB_SAMPLE
        | bridge.MATHLIB_DOMAINS
        | bridge.MATHLIB_BREADTH
        | bridge.MATHLIB_EXTENSION
        | bridge.MATHLIB_FRONTIER
    )
    assert modules <= bridge.COMPILED_MODULES



def test_parallel_build_modules_are_disjoint_from_prior_production():
    modules = bridge.MATHLIB_PARALLEL_BUILD
    assert len(modules) == 57
    assert digest(sorted(modules)) == "bbae501d987e7657957866843ab3211d5480c3b8620e40f82f5fc7e44d5d6d31"
    assert modules.isdisjoint(
        bridge.MATHLIB_SAMPLE
        | bridge.MATHLIB_DOMAINS
        | bridge.MATHLIB_BREADTH
        | bridge.MATHLIB_EXTENSION
        | bridge.MATHLIB_FRONTIER
        | bridge.MATHLIB_HORIZONTAL
    )
    assert modules <= bridge.COMPILED_MODULES


def test_james_external_module_scope():
    modules = bridge.JAMES_PILOT_MODULES
    assert len(modules) == 36
    assert digest(sorted(modules)) == "8ecf8144f59e4dca1a2c7b5d9592ae5ea3376c4bb4e621a97e060ac6be869da5"
    assert all(m.startswith(("Pivot.", "BHPT.", "ErdosPosa.")) for m in modules)
    assert modules <= bridge.COMPILED_MODULES


def test_james_expansion_is_disjoint_from_the_pilot():
    modules = bridge.JAMES_EXPANSION_MODULES
    assert len(modules) == 86
    assert digest(sorted(modules)) == "4357d9eba609ac1169b4d5c1ff07a26f982ebe5956cf3e698c1773d1110bb889"
    assert modules.isdisjoint(bridge.JAMES_PILOT_MODULES)
    assert modules <= bridge.COMPILED_MODULES


def test_tautology_pilot_exact_modules():
    modules = bridge.TAUTOLOGY_PILOT_MODULES
    assert len(modules) == 16
    assert digest(sorted(modules)) == "965c2db40677d80f032115677c1c8dc2145e2182dbb7fb7cbbd0bf9eedfe8ba5"
    assert all(m.startswith("Tautology.") for m in modules)
    assert modules <= bridge.COMPILED_MODULES


def test_tautology_non_module_compiled_query():
    module = sorted(bridge.TAUTOLOGY_PILOT_MODULES)[0]
    query = bridge.query(module, ["fixture"])
    assert query.startswith(f"import {module}\nimport Lean\n")
    assert "private meta def" not in query
    assert "private meta partial def" not in query
    modern = bridge.query(sorted(bridge.JAMES_PILOT_MODULES)[0], ["fixture"])
    assert modern.startswith("module\nimport all ")
    assert "private meta def" in modern


def test_external_expansion_exact_module_scopes():
    assert len(bridge.TAUTOLOGY_EXPANSION_MODULES) == 40
    assert digest(sorted(bridge.TAUTOLOGY_EXPANSION_MODULES)) == "8bd5335fd55482ad319eb122fe8cfa7334d8bbf6ebfe7d2261ef9e1e5fe199c9"
    assert bridge.TAUTOLOGY_EXPANSION_MODULES <= bridge.COMPILED_MODULES
    assert len(bridge.MATHECON_PILOT_MODULES) == 5
    assert digest(sorted(bridge.MATHECON_PILOT_MODULES)) == "ffdf24f78a5bc64d3140ac48fcb0096fbe5c5aaafa652098d020fc5a7e58caf1"
    assert bridge.MATHECON_PILOT_MODULES <= bridge.COMPILED_MODULES
    assert bridge.TAUTOLOGY_PILOT_MODULES.isdisjoint(bridge.TAUTOLOGY_EXPANSION_MODULES)
    for module in bridge.TAUTOLOGY_EXPANSION_MODULES:
        assert bridge.query(module, ["fixture"]).startswith(f"import {module}\nimport Lean\n")
    for module in bridge.MATHECON_PILOT_MODULES:
        assert bridge.query(module, ["fixture"]).startswith("module\nimport all ")


def test_bhpt_scale_exact_module_scope():
    assert len(bridge.BHPT_SCALE_MODULES) == 22
    assert digest(sorted(bridge.BHPT_SCALE_MODULES)) == "053dc5342d39cfa1450b2a44e73076fc5644aa6cb5b63ce20a51ef6541da5276"
    assert bridge.BHPT_SCALE_MODULES <= bridge.COMPILED_MODULES
    assert bridge.BHPT_SCALE_MODULES.isdisjoint(bridge.JAMES_PILOT_MODULES | bridge.JAMES_EXPANSION_MODULES)


def test_tautology_volume_exact_modules():
    assert len(bridge.TAUTOLOGY_VOLUME_MODULES) == 181
    assert digest(sorted(bridge.TAUTOLOGY_VOLUME_MODULES)) == "eecfcf674835bd9f663fee72cdc6a72947a571d8680e9c5685bd0582defe3d06"
    assert bridge.TAUTOLOGY_VOLUME_MODULES <= bridge.COMPILED_MODULES
    assert bridge.TAUTOLOGY_VOLUME_MODULES.isdisjoint(bridge.TAUTOLOGY_PILOT_MODULES | bridge.TAUTOLOGY_EXPANSION_MODULES)
    for module in bridge.TAUTOLOGY_VOLUME_MODULES:
        assert bridge.query(module, ["fixture"]).startswith(f"import {module}\nimport Lean\n")


def test_mathecon_volume_exact_modules():
    assert len(bridge.MATHECON_VOLUME_MODULES) == 22
    assert digest(sorted(bridge.MATHECON_VOLUME_MODULES)) == "4d91b19ae52ea93938fd75118120e3c5f78a485f74027f81250532306afaa695"
    assert bridge.MATHECON_VOLUME_MODULES <= bridge.COMPILED_MODULES
    assert bridge.MATHECON_VOLUME_MODULES.isdisjoint(bridge.MATHECON_PILOT_MODULES)
    for module in bridge.MATHECON_VOLUME_MODULES:
        assert bridge.query(module, ["fixture"]).startswith("module\nimport all ")


def test_james_volume_exact_modules():
    assert len(bridge.JAMES_VOLUME_MODULES) == 108
    assert digest(sorted(bridge.JAMES_VOLUME_MODULES)) == "4f53698435e4976cbe40d5f110f9366db39675c95863cac6043f91d7fe949c09"
    assert bridge.JAMES_VOLUME_MODULES <= bridge.COMPILED_MODULES
    assert bridge.JAMES_VOLUME_MODULES.isdisjoint(bridge.JAMES_PILOT_MODULES | bridge.JAMES_EXPANSION_MODULES | bridge.BHPT_SCALE_MODULES)


def test_tautology_final_exact_modules():
    assert len(bridge.TAUTOLOGY_FINAL_MODULES) == 94
    assert digest(sorted(bridge.TAUTOLOGY_FINAL_MODULES)) == "c3218e783a6ffec8fb7316f36efdcf2f1c4fc5a2f227d5ff11dd1dfff688f4e7"
    assert bridge.TAUTOLOGY_FINAL_MODULES <= bridge.COMPILED_MODULES
    assert bridge.TAUTOLOGY_FINAL_MODULES.isdisjoint(bridge.TAUTOLOGY_PILOT_MODULES | bridge.TAUTOLOGY_EXPANSION_MODULES | bridge.TAUTOLOGY_VOLUME_MODULES)
    for module in bridge.TAUTOLOGY_FINAL_MODULES:
        assert bridge.query(module, ["fixture"]).startswith(f"import {module}\nimport Lean\n")


def test_tautology_nested_modules_scope():
    assert len(bridge.TAUTOLOGY_NESTED_MODULES) == 6
    assert digest(sorted(bridge.TAUTOLOGY_NESTED_MODULES)) == "d51c1d26ebc92020d04e284b0ceab82e247456d77a34236b0a7585c25d8dadc6"
    assert bridge.TAUTOLOGY_NESTED_MODULES <= bridge.COMPILED_MODULES


def test_external_nested_modules_scope():
    assert len(bridge.EXTERNAL_NESTED_MODULES) == 23
    assert digest(sorted(bridge.EXTERNAL_NESTED_MODULES)) == "b3e0df635b035f44376ca8f3c57d348be67788e16a974b04b4e3b332436d2d39"
    assert bridge.EXTERNAL_NESTED_MODULES <= bridge.COMPILED_MODULES


def test_tautology_nested2_modules_scope():
    assert len(bridge.TAUTOLOGY_NESTED2_MODULES) == 54
    assert digest(sorted(bridge.TAUTOLOGY_NESTED2_MODULES)) == "5383d0e3704beab91751b1e0469684de2fbca074660833ef3c3db3ef331355e7"
    assert bridge.TAUTOLOGY_NESTED2_MODULES <= bridge.COMPILED_MODULES


def test_external_nested2_modules_scope():
    assert len(bridge.EXTERNAL_NESTED2_MODULES) == 65
    assert digest(sorted(bridge.EXTERNAL_NESTED2_MODULES)) == "2fd35e3cbd46b08368a19cd7d3e5936dc628f8e50b7c0ddb981db9fe9eb11c23"
    assert bridge.EXTERNAL_NESTED2_MODULES <= bridge.COMPILED_MODULES


def test_classfield_exact_modules():
    assert len(bridge.CLASSFIELD_MODULES) == 121
    assert digest(sorted(bridge.CLASSFIELD_MODULES)) == "0271792fd27f33d5815eccd2f450960d2f15f15acc816bd8373ad304a61ab8a4"
    assert bridge.CLASSFIELD_MODULES <= bridge.COMPILED_MODULES
    for module in bridge.CLASSFIELD_MODULES:
        assert bridge.query(module, ["fixture"]).startswith("module\nimport all ")


def test_mathfin_exact_module_scope():
    assert len(bridge.MATHFIN_MODULES) == 287
    assert digest(sorted(bridge.MATHFIN_MODULES)) == "2b559d24fa939565f632f6a8b3c03415f1553ec5df894e31261a8073991a22d2"
    assert bridge.MATHFIN_MODULES <= bridge.COMPILED_MODULES


def test_native_differential_exact_module_scope():
    assert len(bridge.DIFFERENTIAL_NATIVE_MODULES) == 50
    assert digest(sorted(bridge.DIFFERENTIAL_NATIVE_MODULES)) == "e88c87d447917fff92c46c7cc027c1e774a0efa2e13ae026d118471f04f035ed"
    assert bridge.DIFFERENTIAL_NATIVE_MODULES <= bridge.COMPILED_MODULES
    for module in bridge.DIFFERENTIAL_NATIVE_MODULES:
        assert f"import all {module}\n" in bridge.query(module, ["sample"])


def test_differential_scale_exact_modules():
    assert len(bridge.DIFFERENTIAL_SCALE_MODULES) == 227
    assert digest(sorted(bridge.DIFFERENTIAL_SCALE_MODULES)) == "9238804cb9f9078b1e592492fbde62aa996f1e58245e6df25d5b24b05add72d3"
    assert bridge.DIFFERENTIAL_SCALE_MODULES <= bridge.COMPILED_MODULES
    assert not bridge.DIFFERENTIAL_SCALE_MODULES & bridge.DIFFERENTIAL_NATIVE_MODULES
    for module in bridge.DIFFERENTIAL_SCALE_MODULES:
        assert f"import all {module}\n" in bridge.query(module, ["sample"])


def test_classfield_partial_exact_modules():
    assert len(bridge.CLASSFIELD_PARTIAL_MODULES) == 278
    assert digest(sorted(bridge.CLASSFIELD_PARTIAL_MODULES)) == "72af6dde45a6c9ee787280647cbf662abd82ed5e119593eae223b92684d7a8b6"
    assert bridge.CLASSFIELD_PARTIAL_MODULES <= bridge.COMPILED_MODULES
    assert not bridge.CLASSFIELD_PARTIAL_MODULES & bridge.CLASSFIELD_MODULES
    for module in bridge.CLASSFIELD_PARTIAL_MODULES:
        assert f"import all {module}\n" in bridge.query(module, ["sample"])


def test_differential_volume_exact_modules():
    assert len(bridge.DIFFERENTIAL_VOLUME_MODULES) == 426
    assert digest(sorted(bridge.DIFFERENTIAL_VOLUME_MODULES)) == "78c2a5f3d3f0f9d6686abc54be35bbce4679505f5a66a26c12853219359c92bd"
    assert bridge.DIFFERENTIAL_VOLUME_MODULES <= bridge.COMPILED_MODULES
    assert not bridge.DIFFERENTIAL_VOLUME_MODULES & (bridge.DIFFERENTIAL_NATIVE_MODULES | bridge.DIFFERENTIAL_SCALE_MODULES)
    for module in bridge.DIFFERENTIAL_VOLUME_MODULES:
        assert f"import all {module}\n" in bridge.query(module, ["sample"])


def test_audited_classfield_volume_exact_modules():
    assert len(bridge.CLASSFIELD_VOLUME_MODULES) == 275
    assert digest(sorted(bridge.CLASSFIELD_VOLUME_MODULES)) == "7ddbb4b9591cb3471ac66f0ff9c14c713a26291b10eedee9d319f0e3416a7d4d"
    assert bridge.CLASSFIELD_VOLUME_MODULES <= bridge.COMPILED_MODULES
    assert not bridge.CLASSFIELD_VOLUME_MODULES & (bridge.CLASSFIELD_MODULES | bridge.CLASSFIELD_PARTIAL_MODULES)
    for module in bridge.CLASSFIELD_VOLUME_MODULES:
        assert f"import all {module}\n" in bridge.query(module, ["sample"])


def test_infinitary_native_exact_modules():
    assert len(bridge.INFINITARY_NATIVE_MODULES) == 21
    assert digest(sorted(bridge.INFINITARY_NATIVE_MODULES)) == "177ff09a3a51d6dd5c389034a522aeea4797e78f87d7700b5ddbcc1e5eb6adc8"
    assert bridge.INFINITARY_NATIVE_MODULES <= bridge.COMPILED_MODULES
    for module in bridge.INFINITARY_NATIVE_MODULES:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_differential_breadth_exact_modules():
    modules = bridge.DIFFERENTIAL_BREADTH_MODULES
    assert len(modules) == 704
    assert digest(sorted(modules)) == "11a3dcdb8ca16e2ab488b6d0d22b4d97918b16b6c7cf2bb691819ec066e274d3"
    assert modules <= bridge.COMPILED_MODULES
    assert modules.isdisjoint(bridge.DIFFERENTIAL_NATIVE_MODULES | bridge.DIFFERENTIAL_SCALE_MODULES | bridge.DIFFERENTIAL_VOLUME_MODULES)
    for module in modules:
        assert f"import all {module}\n" in bridge.query(module, ["sample"])


def test_yesmeta_native_exact_modules():
    modules = bridge.YESMETA_NATIVE_MODULES
    assert len(modules) == 39
    assert digest(sorted(modules)) == "1be726e3eda8670a0d69fd22698d40db40522fbdeefc9c900fda090c8b0c6d1d"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_infinitary_yesmeta_modules_exact_scope():
    modules = bridge.INFINITARY_YESMETA_MODULES
    assert len(modules) == 11
    assert digest(sorted(modules)) == "8fb8bcaf1451014826a5b82b9232656fa47c42f69069416d91e2821dd3cd362f"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_yesmeta_volume_modules_exact_scope():
    modules = bridge.YESMETA_VOLUME_MODULES
    assert len(modules) == 1
    assert digest(sorted(modules)) == "6bb415d9c30a8df07fdeacbf9698762df912d70ddf21cde4909dbf4572738e3a"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_axel_research_modules_exact_scope():
    modules = bridge.AXEL_RESEARCH_MODULES
    assert len(modules) == 64
    assert digest(sorted(modules)) == "39d69c297ec9a344eaefe33ed0a44ee7b6250d5227300a9de6d1eb913b56a3fa"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_axel_overlaps_modules_exact_scope():
    modules = bridge.AXEL_OVERLAPS_MODULES
    assert len(modules) == 33
    assert digest(sorted(modules)) == "b6b09a3f0b92a0d6abecff1d589cdff7ba60b711e712cd3dce7a6d321b42cdc2"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")

def test_axel_research_expansion_modules_exact_scope():
    modules = bridge.AXEL_RESEARCH_EXPANSION_MODULES
    assert len(modules) == 273
    assert digest(sorted(modules)) == "701829670c31e9397ed87ab11ffea914652c2e299e71d211bd87b099b78c7684"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_axel_overlaps_expansion_modules_exact_scope():
    modules = bridge.AXEL_OVERLAPS_EXPANSION_MODULES
    assert len(modules) == 141
    assert digest(sorted(modules)) == "f652c0df4de4f981f670e82e3b557d0b52c38d3b56837d0e12e4bed7114e6047"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")

def test_axel_research_next_modules_exact_scope():
    modules = bridge.AXEL_RESEARCH_NEXT_MODULES
    assert len(modules) == 663
    assert digest(sorted(modules)) == "586f8599cf6d5d723d1e0f6c97b54b332b8cdbe12ca45bd345aaab343468d8b9"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_axel_overlaps_next_modules_exact_scope():
    modules = bridge.AXEL_OVERLAPS_NEXT_MODULES
    assert len(modules) == 171
    assert digest(sorted(modules)) == "9d2aecfab88cf455d093f658188ca1ad4fafe216fecf4bba60cc6bb6f9240645"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")

def test_axel_research_volume_modules_exact_scope():
    modules = bridge.AXEL_RESEARCH_VOLUME_MODULES
    assert len(modules) == 1294
    assert digest(sorted(modules)) == "4963696da12063035878f2884461b0246c881a3d369f7107e5cf9d8283fcbadc"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_axel_overlaps_volume_modules_exact_scope():
    modules = bridge.AXEL_OVERLAPS_VOLUME_MODULES
    assert len(modules) == 36
    assert digest(sorted(modules)) == "9992c77c976d86bb8f22915e7ed1f01ae2b98bb96e0ce0589b3de1f0c7f8869a"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_foundation_pilot_native_module_scope():
    modules = bridge.FOUNDATION_PILOT_MODULES
    assert len(modules) == 45
    assert digest(sorted(modules)) == "23738aa6933b5a7a16f0fbad33ce6d4c88660bd1f137aa86ffe9f5b1f4e99255"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"module\nimport all {module}\n")


def test_foundation_expansion_native_module_scope():
    modules = bridge.FOUNDATION_EXPANSION_MODULES
    assert len(modules) == 98
    assert digest(sorted(modules)) == "f8434420d2f1d2453c13fcb4973a745ddf82d8123d04099a29820d841e50d0cd"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"module\nimport all {module}\n")


def test_axel_research_breadth_modules_exact_scope():
    modules = bridge.AXEL_RESEARCH_BREADTH_MODULES
    assert len(modules) == 1679
    assert digest(sorted(modules)) == "74417c071b07b4b5dc8a15b750c4efded95c9de0c58e7c3e68d1cc8df34138a0"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_alphacentauri_native_scope_is_pinned_and_module_mode():
    modules = bridge.ALPHACENTAURI_MODULES
    assert len(modules) == 42
    assert digest(sorted(modules)) == "f9e07c969b597719966a6020cdf83c5e0512aeb567397feb2ae651a62a8c4bcd"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"module\nimport all {module}\n")


def test_differential_finalbreadth_native_scope_is_pinned():
    modules = bridge.DIFFERENTIAL_FINALBREADTH_MODULES
    assert len(modules) == 1531
    assert digest(sorted(modules)) == "d217f881b25b7860b4a5ef2bb1ee6cfc22ad8bbeea81201b15b2cea6d7750210"
    assert modules <= bridge.COMPILED_MODULES
    assert not modules & bridge.DIFFERENTIAL_BREADTH_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"module\nimport all {module}\n")


def test_classfield_recovery_scope_is_pinned():
    modules = bridge.CLASSFIELD_RECOVERY_MODULES
    assert len(modules) == 355
    assert digest(sorted(modules)) == "17916a0b2a6532af254384f71482384ff2d4809181bc0d0ed137b9956dc46d31"
    assert modules <= bridge.COMPILED_MODULES
    assert not modules & (bridge.CLASSFIELD_MODULES | bridge.CLASSFIELD_PARTIAL_MODULES | bridge.CLASSFIELD_VOLUME_MODULES)
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"module\nimport all {module}\n")


def test_additional_native_and_memory_recovery_scopes_are_pinned():
    scopes = (
        (bridge.DIFFERENTIAL_MEMORY_RECOVERY_MODULES, 162, "489fd75a315bdd083c5a3d3381641c90253e4bc6bc4be147006e0ce241fa6961"),
        (bridge.DIFFERENTIAL_ADDITIONAL_MODULES, 995, "85ff656f4d03c792df9eed243254b5d1d4ed2c293b27ac15c1064923f4adb46f"),
        (bridge.CLASSFIELD_MEMORY_RECOVERY_MODULES, 349, "e72042e8e6f3189caa40072918129f657f71508ad3a0ffde45d473bd8d5bc623"),
    )
    previous = bridge.COMPILED_MODULES.difference(*(modules for modules, _, _ in scopes))
    for modules, count, expected in scopes:
        assert len(modules) == count
        assert digest(sorted(modules)) == expected
        assert modules <= bridge.COMPILED_MODULES
        assert not modules & previous
        previous |= modules
        for module in modules:
            assert bridge.query(module, ["sample"]).startswith(f"module\nimport all {module}\n")


def test_infogeometry_pilot_exact_legacy_scope():
    modules = bridge.INFOGEOMETRY_PILOT_MODULES
    assert len(modules) == 28
    assert digest(sorted(modules)) == "1c935b7358169e0e5e88e7b8d9f1c05e96bdbd20df5abf76a043a0189d3f5e31"
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")


def test_infogeometry_expansion_exact_legacy_scope():
    modules = bridge.INFOGEOMETRY_EXPANSION_MODULES
    assert len(modules) == 228
    assert digest(sorted(modules)) == "6fa403752a4483bdce9c86c9737812cba2325e308a4aa7322ca5f1df6710360f"
    assert not modules & bridge.INFOGEOMETRY_PILOT_MODULES
    assert modules <= bridge.COMPILED_MODULES
    for module in modules:
        assert bridge.query(module, ["sample"]).startswith(f"import {module}\n")
