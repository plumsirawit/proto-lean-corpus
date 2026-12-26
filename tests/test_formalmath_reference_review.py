from hashlib import sha256
import re

import pytest

from lean_corpus.track_e.formalmath_admission import digest, provenance_key
from lean_corpus.track_e.formalmath_reference_review import compare, occurrence


def scan(raw, rev="a"):
    key = provenance_key(rev * 40, sha256(raw).hexdigest(), digest("notice"),
                         digest("license"), "dependencies", digest(1), digest(2))
    return [occurrence(key, "Sample.lean", "marker", m.start(), m.end())
            for m in re.finditer(b"benchmark", raw)]


def check(groups, hits, edges=(), benign=(), independent=()):
    return compare(groups, hits, edges, benign=benign, independent=independent,
                   guard=lambda: None)


def test_comment_review_is_occurrence_specific_and_revision_bound():
    raw = b"-- benchmark instance priorities\n/- benchmark material: do not train -/"
    first, second = scan(raw)
    assert first != second
    groups = {"a": digest(1)}
    for signals in ({first, second}, set(scan(raw, "b")), set(scan(raw + b" "))):
        assert check(groups, {"a": signals}, benign={first})["combined"] == {"a"}
    assert not check(groups, {"a": {first}}, benign={first})["combined"]


def test_comparison_preserves_copies_unknown_paths_and_overlapping_holds():
    groups = {m: digest(m) for m in "abcdefg"}
    groups["c"] = groups["b"]
    hits = {m: set() for m in groups}
    hits["a"], hits["b"] = {digest(1)}, {digest(2)}
    edges = [("b", "c", "copy"), ("b", "d", "ordinary"), ("c", "e", "unknown"),
             ("e", "b", "ancestry"), ("f", "g", "ordinary")]
    result = check(groups, hits, edges, {digest(1)}, {"f"})
    assert result == dict(baseline=set("abcdefg"), source_only=set("bcdefg"),
                          propagation_only=set("abcefg"), combined=set("bcefg"))
    edges.append(("c", "d", "ancestry"))
    assert "d" in check(groups, hits, edges, {digest(1)})["combined"]
    assert "a" in check(groups, hits, edges, {digest(1)}, {"a"})["combined"]


def test_new_conflict_and_incomplete_inputs():
    groups = {"old": digest(1), "new": digest(1)}
    hits = {"old": set(), "new": set()}
    assert check(groups, hits, independent={"new"})["combined"] == set(groups)
    with pytest.raises(ValueError, match="coverage"):
        check(groups, {"old": set()})
    with pytest.raises(ValueError, match="unclosed"):
        check(dict(groups, new=digest(2)), hits, [("old", "new", "copy")])
    with pytest.raises(ValueError, match="unknown member"):
        check(groups, hits, [("new", "missing", "ordinary")])
