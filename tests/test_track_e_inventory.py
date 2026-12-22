import pytest

from lean_corpus.track_e import inventory, library, patterns


def test_profile_evidence_is_separate():
    raw = b"theorem ex (p : Prop) (h : p) : p := h"
    (row,) = library.proposals(raw.decode(), "file")
    calls = []
    for fresh in (False, True):
        text, name = inventory.source(raw, row, fresh)
        calls.append(
            dict(
                qualified=name,
                source=library.sha(text),
                uses=[],
                axioms=[],
                type_sha256="signature",
                type_refs=["Prop"],
                proof_refs=[],
            )
        )

    def join(compiled=None):
        return inventory.observation(
            raw, row, calls, compiled, revision="rev", path="f", environment="env"
        )

    item = join()
    assert item["stable"] and not item["compiled"] and not item["uses"]
    calls[0]["semantic_module"] = "Other.Module"
    calls[1]["semantic_module"] = "Other.Module"
    with pytest.raises(ValueError, match="main module drift"):
        join()
    calls[0].pop("semantic_module")
    calls[1].pop("semantic_module")
    assert inventory.summarize([item])["source_bytes"] == len(raw)
    with pytest.raises(ValueError, match="duplicate span"):
        inventory.summarize([item, item])
    compiled = dict(
        name="ex",
        body=row["body"],
        signature=True,
        support=True,
        refs=["Prop"],
        proof=[],
    )
    assert join(compiled)["compiled"]
    calls[1]["proof_refs"] = ["Classical.choice"]
    assert join()["paired"] and not join()["stable"]
    calls[1]["type_sha256"] = "other"
    assert not join()["paired"]
    compiled["name"] = "different"
    with pytest.raises(ValueError, match="compiled join"):
        join(compiled)
    calls[0]["source"] = "wrong"
    with pytest.raises(ValueError, match="check mismatch"):
        join()


def test_type_components_retain_duplicates_across_sources():
    rows = [dict(key=k, normalized=t, refs=["Nat"]) for k, t in zip("abcde", "xxyxz")]
    groups = inventory.type_components(rows)
    assert groups == {"x": ["a", "b", "d"], "y": ["c"], "z": ["e"]}
    assert groups == inventory.type_components(rows[::-1])
    assert inventory.overlap(rows[:3], rows[3:]) == dict(
        left=2,
        right=2,
        shared=1,
        union=3,
        repeated=1,
        repeated_members=3,
        largest=3,
        uses=[],
    )
    with pytest.raises(ValueError, match="invalid structural member"):
        inventory.overlap(rows, rows[:1])


def test_implementation_patterns_preserve_map_and_set_roles():
    rows = [
        ("a", "Std.Data.TreeSet.Lemmas", ["Std.TreeSet.empty", "=", "t"]),
        ("b", "Std.Data.HashSet.Lemmas", ["Std.HashSet.empty", "=", "t"]),
        ("c", "Std.Data.TreeMap.Lemmas", ["Std.TreeMap.empty", "=", "t"]),
        ("d", "Std.Data.ExtHashSet.Lemmas", ["Std.MyHashSet.empty", "=", "t"]),
    ]
    summary = patterns.implementation_patterns(rows)
    assert summary == patterns.implementation_patterns(rows[::-1])
    assert summary["records"] == 4 and summary["patterns"] == 3
    assert summary["cross_implementation_patterns"] == 1
    assert summary["cross_implementation_records"] == 2 and summary["uses"] == []
    with pytest.raises(ValueError):
        patterns.implementation_patterns(rows + rows)
    with pytest.raises(ValueError):
        patterns.implementation_patterns([("a", "Other", ["token"])])


def test_nested_declaration_uses_outer_byte_offsets():
    import json

    from lean_corpus.track_e import boundary

    raw = "section\ntheorem ex : (let α := True; α) := by\n  have h := True.intro\n  exact h".encode()
    start = raw.index(b"theorem")
    assign = raw.index(b":= by")
    node = [start, assign, assign + 2, assign + 3, len(raw)]
    output = "BOUNDARIES " + json.dumps([node]) + "\n"
    (row,) = boundary.nested_proposals(raw, "file", output)
    assert not list(library.proposals(raw.decode(), "file"))
    assert row["body"] == library.sha(" by\n  have h := True.intro\n  exact h")
    calls = []
    for fresh in (False, True):
        text, name = inventory.source(raw, row, fresh)
        calls.append(
            dict(
                qualified=name,
                source=library.sha(text),
                uses=[],
                axioms=[],
                type_sha256="signature",
                type_refs=[],
                proof_refs=["True.intro"],
            )
        )

    def join(proposal):
        return inventory.observation(
            raw, proposal, calls, None, revision="rev", path="file", environment="env"
        )

    item = join(row)
    assert item["stable"] and not item["uses"]
    assert (
        boundary.reconcile(raw, item, boundary.parse(raw, output))["assignment"]
        == node[1:3]
    )
    inner = raw.index(b":=")
    with pytest.raises(ValueError):
        join(dict(row, outer=[start, inner, inner + 2, inner + 3, len(raw)]))
    with pytest.raises(ValueError):
        join(dict(row, outer=[start, assign, assign + 1, assign + 3, len(raw)]))
    with pytest.raises(ValueError):
        join(dict(row, outer=None))
    assert not list(
        boundary.nested_proposals(raw.replace(b"exact h", b"-- text"), "file", output)
    )


def test_parser_proposal_preserves_exact_simple_declaration():
    import json

    from lean_corpus.track_e import boundary

    raw = b"theorem fixture : True := True.intro -- following comment\n"
    assignment = raw.index(b":=")
    stop = raw.index(b" --")
    node = [0, assignment, assignment + 2, assignment + 3, stop]
    output = "BOUNDARIES " + json.dumps([node]) + "\n"
    (row,) = boundary.outer_proposals(raw, "fixture", output)
    assert row["stop"] == stop
    assert row["body"] == library.sha(" True.intro")
    assert row["outer"] == node
    assert not list(boundary.nested_proposals(raw, "fixture", output))
