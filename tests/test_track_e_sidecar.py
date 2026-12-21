import gzip

import pytest

from lean_corpus.track_e import sidecar


def view(s):
    sentence = (s + " := by trivial").encode()
    b = len(s.encode()) + 1
    row = {
        "syntax": {"statement": [0, b], "assignment": [b, b + 2]},
        "local_receipt": {"name": "Foo.test"},
    }
    return sidecar.header(sentence, row)


def test_only_header():
    assert (
        view("@[simp] theorem test (α : Type) : True")
        == "theorem test (α : Type) : True"
    )
    assert view("theorem test : (let x := 1; x = x)") is None
    assert view("theorem test : P (by trivial)") is None
    assert view("theorem test /- example -/ : True") is None
    with pytest.raises(ValueError):
        view("theorem other : True")


def test_stable_transport():
    rows = [{"handle": "b"}, {"handle": "a"}]
    raw, data = sidecar.encode(rows)
    assert gzip.decompress(data) == raw == b'{"handle":"a"}\n{"handle":"b"}\n'
    assert (raw, data) == sidecar.encode(rows[::-1])
    with pytest.raises(ValueError):
        sidecar.encode(rows + rows)


def test_digest_only_never_forwards_private_fields():
    from lean_corpus.common import digest

    source = {"origin": "owner/project"}
    local = {
        "name": "Private.name",
        "key": "internal",
        "revision": "rev",
        "path": "file",
        "offsets": [1, 2],
        "refs": ["a"],
        "proof": ["b"],
        "axioms": [],
    }
    row = {"role": "strict", "local_receipt": local}
    view = dict(
        statement=digest(1), structural=digest(2), windows=[digest(3)], subtrees=[]
    )
    evidence = dict(
        handle=digest(4),
        family=digest(5),
        type_key=digest(6),
        role="proof_supervision",
        member=digest(row),
        features=digest(view),
        source=digest(source),
        dependencies=digest([["a"], ["b"], []]),
        rights=digest(7),
        environment=digest(8),
    )
    member = {k: evidence[k] for k in ("handle", "family", "type_key", "role")}
    member["binding"] = digest(evidence)
    private = dict(key="internal", evidence=evidence)
    feature = dict(view, handle=evidence["handle"])
    result = sidecar.digest_record(row, member, feature, private, source)
    assert result["dependencies"] == sorted([digest("a"), digest("b")])
    assert "Private" not in str(result) and "file" not in str(result)
    with pytest.raises(ValueError):
        sidecar.digest_record(row, member, dict(feature, windows=[]), private, source)
