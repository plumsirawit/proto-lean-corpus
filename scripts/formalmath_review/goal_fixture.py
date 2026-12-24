#!/usr/bin/env python3
"""Invented producer vectors for Science's ordered-goals wire and GSEP checks."""

import argparse
import hashlib
import json
from pathlib import Path


# Fixture-only token IDs. Raw characters use their Unicode code points.
GSEP, SEP, EOS = range(0x110000, 0x110003)
BASE_FIELDS = {"goals", "goal_count", "goal_utf8_bytes", "tactic", "pair_id"}


def wire(value):
    return json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii")


def identity(goals, tactic):
    return hashlib.sha256(wire([goals, tactic])).hexdigest()


def utf8_length(text):
    if not isinstance(text, str) or not text or "\0" in text:
        raise ValueError("text must be nonempty and contain no NUL")
    return len(text.encode("utf-8", errors="strict"))


def frame(goals, tactic):
    if not isinstance(goals, list) or not goals:
        raise ValueError("ordered goal list required")
    lengths = [utf8_length(goal) for goal in goals]
    utf8_length(tactic)
    record = {
        "goals": list(goals),
        "goal_count": len(goals),
        "goal_utf8_bytes": lengths,
        "tactic": tactic,
        "pair_id": identity(goals, tactic),
    }
    if len(goals) == 1:
        record["v1_id"] = identity(goals[0], tactic)
    return record


def validate(record):
    goals = record.get("goals")
    if not isinstance(goals, list) or type(record.get("goal_count")) is not int:
        raise ValueError("invalid goal array or count")
    if record["goal_count"] != len(goals):
        raise ValueError("goal count mismatch")
    lengths = record.get("goal_utf8_bytes")
    if not isinstance(lengths, list) or any(type(n) is not int for n in lengths):
        raise ValueError("invalid UTF-8 length fields")
    expected = frame(goals, record.get("tactic"))
    if set(record) not in (BASE_FIELDS, BASE_FIELDS | {"v1_id"}) or record != expected:
        raise ValueError("invalid length, field or identity")
    return expected


def fixture_tokens(record):
    record = validate(record)
    result = []
    for index, goal in enumerate(record["goals"]):
        if index:
            result.append(GSEP)
        result.extend(map(ord, goal))
    result.append(SEP)
    result.extend(map(ord, record["tactic"]))
    result.append(EOS)
    return result


def examples():
    return {
        "unicode": frame(["x : ℕ\n⊢ x + 0 = x"], "simp"),
        "two-case-goals": frame(
            ["case inl\nh : p\n⊢ p ∨ q", "case inr\nh : q\n⊢ p ∨ q"],
            "first | left | right",
        ),
        "one-goal-blank-line": frame(["h : a = b\n\n⊢ b = a"], "exact h.symm"),
        "one-goal-line": frame(["h : a = b\n⊢ b = a"], "exact h.symm"),
        "two-ordered-goals": frame(["h : a = b", "⊢ b = a"], "exact h.symm"),
        "unicode-inequality": frame(
            ["f : ℝ → ℝ\n⊢ ∀ ε > 0, ∃ δ > 0, |x| < δ → |f x| < ε"], "intro ε hε"
        ),
        "composed": frame(["é : ℕ\n⊢ é = é"], "rfl"),
        "decomposed": frame(["e\u0301 : ℕ\n⊢ e\u0301 = e\u0301"], "rfl"),
        "literal-marker": frame(["⊢ GSEP = GSEP", "⊢ True"], "rfl"),
    }


def verify_fixture():
    records = examples()
    bad_base = records["unicode"]
    split = records["two-ordered-goals"]
    rejected = {
        "length-mismatch": dict(bad_base, goal_utf8_bytes=[17]),
        "boolean-length": dict(bad_base, goal_utf8_bytes=[True]),
        "count-mismatch": dict(bad_base, goal_count=2),
        "boolean-count": dict(bad_base, goal_count=True),
        "empty-array": dict(bad_base, goals=[], goal_count=0, goal_utf8_bytes=[]),
        "empty-goal": dict(bad_base, goals=[""], goal_utf8_bytes=[0]),
        "trailing-empty": dict(
            split, goals=[split["goals"][0], ""], goal_utf8_bytes=[9, 0]
        ),
        "nul": dict(bad_base, goals=["a\0b"], goal_utf8_bytes=[3]),
        "surrogate": dict(bad_base, goals=["\ud800"], goal_utf8_bytes=[3]),
        "stale-pair-id": dict(bad_base, goals=[bad_base["goals"][0].replace("x", "y")]),
        "multigoal-v1-id": dict(split, v1_id=bad_base["v1_id"]),
        "single-goal-missing-v1-id": {
            k: v for k, v in bad_base.items() if k != "v1_id"
        },
    }
    for key, row in rejected.items():
        try:
            validate(json.loads(wire(row)))
        except ValueError:
            continue
        raise AssertionError(f"negative fixture accepted: {key}")
    for name, row in records.items():
        readback = validate(json.loads(wire(row)))
        assert readback == row
        tokens = fixture_tokens(readback)
        assert tokens.count(GSEP) == row["goal_count"] - 1 and tokens[-1] == EOS
        boundary = tokens.index(SEP)
        reconstructed = [[]]
        for token in tokens[:boundary]:
            if token == GSEP:
                reconstructed.append([])
            else:
                reconstructed[-1].append(chr(token))
        assert ["".join(goal) for goal in reconstructed] == row["goals"]
        assert "".join(map(chr, tokens[boundary + 1 : -1])) == row["tactic"], name
    for text, separator in (("one-goal-blank-line", "\n\n"), ("one-goal-line", "\n")):
        merged = records[text]
        assert separator.join(merged["goals"]) == separator.join(split["goals"])
        assert merged["pair_id"] != split["pair_id"] and fixture_tokens(
            merged
        ) != fixture_tokens(split)
    assert records["composed"]["pair_id"] != records["decomposed"]["pair_id"]
    assert records["unicode"]["pair_id"] != records["unicode"]["v1_id"]
    return {
        "schema": "formalmath-invented-ordered-goals-fixture-v2",
        "science_commit": "3d2d534914ac7ebd90ca8c3158f14289ebfc913685ff611ed9fb0f7d12d1179e",
        "synthetic": True,
        "grants": 0,
        "uses": [],
        "training": False,
        "release": False,
        "fixture_token_ids": {"GSEP": GSEP, "SEP": SEP, "EOS": EOS},
        "valid": {
            k: {"row": row, "tokens": fixture_tokens(row)} for k, row in records.items()
        },
        "reject": rejected,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, help="write fixture JSON to a new local file"
    )
    args = parser.parse_args()
    fixture = verify_fixture()
    raw = wire(fixture) + b"\n"
    if args.output:
        with args.output.open("xb") as out:
            out.write(raw)
    print(
        json.dumps(
            {
                "valid": len(fixture["valid"]),
                "rejected": len(fixture["reject"]),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
