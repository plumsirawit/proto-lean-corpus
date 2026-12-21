import pytest
from lean_corpus.track_e import controls as c


def test_closed_search_grammar():
    parts = ("namespace N\n", "theorem p : True :=", " trivial", "p", 8)
    t, n = c.source(parts, "grind", True)
    assert "trivial" not in t and "p_teReplay" == n
    with pytest.raises(ValueError):
        c.source(parts, "sorry", False)


def test_order_and_changed_support():
    log = []

    def run(method, fresh):
        log.append((method, fresh))
        return dict(
            source=str((method, fresh)),
            method=method,
            fresh=fresh,
            status="checked" if method not in c.CHEAP else "unresolved",
            evidence=dict(
                qualified="T.p" + ("_teReplay" if fresh else ""),
                signature="s",
                axioms=[],
                refs=["first" if method in (None, c.SEARCH[0]) else "second"],
            ),
        )

    r = c.search(("", "", " trivial", "", 0), run)
    assert [a for a, b in log if not b] == [None, *c.CHEAP, *c.SEARCH[:2]]
    assert (
        r["status"] == "changed_support"
        and r["added"] == ["second"]
        and r["uses"] == []
    )


def test_unresolved_does_not_receive_credit():
    assert (
        c.search(None, lambda *_: dict(status="ambiguous"))["status"]
        == "unresolved_original"
    )
    text = (
        "'T.p' does not depend on any axioms\nT.p : True\nDIRECT [\"T.p._proof_1\"]\n"
    )
    assert c.inspect(text, "p") is None
    assert c.inspect(text.replace("T.p._proof_1", "True.intro"), "p")["refs"] == [
        "True.intro"
    ]
    with pytest.raises(ValueError):
        c.inspect(text.replace("T.p._proof_1", "T.p"), "p")
