from io import BytesIO

import pytest

from lean_corpus.track_e import formal_index, incidence, oai, production, teacher


def test_graph_symmetries_and_dependencies():
    seen = set()
    for rows in incidence.graphs(4, 5, 10, 19):
        assert incidence.canonical(rows[::-1], 5) == rows
        shuffled = tuple((n >> 1) | ((n & 1) << 4) for n in rows)
        assert incidence.canonical(shuffled, 5) == rows
        assert incidence.transpose(incidence.transpose(rows, 5), 4) == rows
        assert rows not in seen
        seen.add(rows)
        header, proof = incidence.routing(rows)
        assert "↔" in header and "Or.elim" in proof
        assert proof.count("And.intro") == 2 * sum(n.bit_count() for n in rows)
        header, proof = incidence.budgets(rows)
        assert proof.count("Nat.add_le_add") == 7
        assert header.count("≤") == 10
    assert len(seen) == 10
    m = next(incidence.graphs(5, 5, 1, 7))
    assert incidence.canonical(incidence.transpose(m, 5), 5) == m


def test_projection_preserves_variant_pairs_and_excludes_labels():
    f = BytesIO()
    assert formal_index.index(
        [("h", "p"), ("h", "q"), ("PutnamBench", "p"), (None, "q")], f
    ) == dict(rows=4, missing=1, masked=1)
    a, b = f.getvalue().splitlines()
    assert len(a) == 128 and a[:64] == b[:64] and a[64:] != b[64:]


def test_offline_prompts_do_not_cross_roles():
    x = dict(
        i=4,
        context="theorem target4",
        statement="FORMAL",
        exercise="INFORMAL",
        baseline="HIDDEN",
    )
    text, prefix = teacher.request("Formalizer", x, "")
    assert "HIDDEN" not in text + prefix and "FORMAL" not in text.replace(
        "INFORMAL", ""
    )
    text, prefix = teacher.request("Prover", x, "")
    assert "HIDDEN" not in text + prefix and "INFORMAL" not in text + prefix


def test_oai_metadata_is_never_admission():
    xml = b"""<OAI-PMH xmlns="http://www.openarchives.org/OAI/2.0/"><ListRecords>
    <record><header><identifier>oai:arXiv.org:demo</identifier><datestamp>2025-02-03</datestamp></header>
    <metadata><arXivRaw xmlns="http://arxiv.org/OAI/arXivRaw/"><id>demo</id>
    <version version="v1"><date>1 Jan</date></version><authors>Example</authors>
    <license>http://creativecommons.org/licenses/by/4.0/</license></arXivRaw></metadata></record>
    <record><header status="deleted"><identifier>prior</identifier><datestamp>2025-02-03</datestamp></header></record>
    <resumptionToken>opaque</resumptionToken></ListRecords></OAI-PMH>"""
    (live, deleted), token = oai.parse(xml)
    assert (
        token == "opaque" and live["band"] == "GREEN-candidate" and deleted["deleted"]
    )
    assert live["uses"] == deleted["uses"] == []
    assert oai.band("https://creativecommons.org/licenses/by-nc/4.0/") == "RED"
    assert oai.band("https://creativecommons.org/licenses/by-sa/4.0/") == "YELLOW"
    assert oai.band("") == "RED"
    with pytest.raises(ValueError):
        oai.parse(xml.replace(b"<id>demo", b"<id>wrong"))
    with pytest.raises(ValueError):
        oai.parse(b"<!DOCTYPE malicious>" + xml)


def test_candidate_rejects_shifted_lean_boundaries(monkeypatch):
    monkeypatch.setattr(
        production.cold, "run", lambda *a, **kw: ("BOUNDARIES []\n", {})
    )
    with pytest.raises(ValueError, match="wrong target spans"):
        production.candidate(
            None, None, (), "", "theorem t (p : Prop) : p → p", "t", "fun h => h"
        )


def test_diagnostics_and_unsafe_holds():
    from lean_corpus.track_e.surface import profile, shape

    s = "theorem local1 (p : Prop) : p → p"
    assert shape(s) == shape(s.replace("local1", "other  "))
    assert shape(s) != shape(s.replace("→", "∧"))
    assert shape(s + "\n" + s) is None
    f = BytesIO()
    counts = profile([(s, "by sorry"), (s, "by -- note\n exact id")], f)
    assert counts["proof_hole_marker"] == counts["proof_offline_marker"] == 1
    assert len(f.getvalue()) == 130
    with pytest.raises(ValueError, match="bad target"):
        production.candidate(None, None, (), "", s, "local1", "by sorry")
