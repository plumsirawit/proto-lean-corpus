from lean_corpus.track_e.library import report, proposals, source_for, screen
import pytest


def test_spans_and_replay():
    src = "namespace Foo\n@[simp] theorem demo (α : Prop) (h : α) : α := by\n  exact h\n\nend Foo\n"
    (row,) = proposals(src, "sample")
    original, name = source_for(src.encode(), row, False)
    fresh, new = source_for(src.encode(), row, True)
    assert name == "demo" and new != name
    assert original.startswith(src.split("end Foo")[0])
    assert original == fresh.replace(new, name)
    with pytest.raises(ValueError, match="changed span"):
        source_for(src.replace("α", "β").encode(), row, False)


@pytest.mark.parametrize(
    "body",
    [
        "by sorry",
        "by admit",
        "by exact test",
        "by rfl -- prose",
        'by exact "x"',
        "by native_decide",
    ],
)
def test_no_unreviewed_bodies(body):
    assert not list(proposals("theorem test : True := " + body, "sample"))


def test_screen():
    assert screen("theorem demo : True := trivial") == "missing_or_ambiguous_notice"
    text = "/- Copyright\nApache 2.0 license as described in the file LICENSE\nAuthors: Test -/\n"
    assert screen(text) == "permissive_candidate"
    assert screen(text + "-- port of another file") == "origin_review"
    assert screen(text + "#eval true") == "active_command"


def test_unambiguous_checker_outcome():
    output = "'Demo.x' depends on axioms: [propext]\n@Demo.x : ∀ x : Nat,\n  x = x\n"
    a = report(output, "x")
    b = report(output.replace("Demo.x", "Demo.y").replace(",\n  ", ", "), "y")
    assert a["type_sha256"] == b["type_sha256"]
    assert report(output + "warning\n", "x") is None
    with pytest.raises(ValueError, match="axiom"):
        report(output.replace("propext", "sorryAx"), "x")
    with pytest.raises(ValueError, match="target"):
        report(output, "z")


def test_name_dependent_auxiliary_remains_unresolved():
    text = "'Demo.x' does not depend on any axioms\n@Demo.x : @D Demo.x._proof_1\n"
    assert report(text, "x") is None


def test_explicit_arguments_omit_display_marker():
    s = "'Demo.x' does not depend on any axioms\nDemo.x : ∀ p : Prop, p → p\n"
    assert report(s, "x") == report(s.replace("\nDemo.", "\n@Demo."), "x")
    assert report(s.replace("\nDemo.x", "\nDemo.xy"), "x") is None
