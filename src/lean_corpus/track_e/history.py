"""Assess upstream changes to exact historical declarations without author inference."""

from collections import Counter
import hashlib
import re

from ..common import digest
from .attribution import assess
from .library import require, sha

EXTRA = re.compile(
    r"\b(?:AI|LLM|gpt[0-9.]+|GPT|generated with|assisted by|machine.generated|autoformaliz\w*|codex|copilot|claude|anthropic|chatgpt|OpenAI|Gemini|Mistral|DeepSeek|kimi|Qwen|Aristotle|Harmonic|Grok|sonnet|opus|language model|model.generated|AI.generated|machine learning|no.ai|training|noncommercial)\b",
    re.I,
)


def signal(text):
    return bool(assess(text)["signals"] or EXTRA.search(text))


def credit(commit, pr):
    bound = (
        pr is not None
        and type(commit["pr"]) is int
        and pr["number"] == commit["pr"]
        and pr["merged"] is True
        and pr["merge_commit_sha"] == commit["rev"]
    )
    description = (pr["title"] or "") + "\n" + (pr["body"] or "") if bound else ""
    return dict(
        message=signal(commit["body"] + "\n" + commit["author"]),
        coauthor=any(signal(x) for x in commit["coauthors"]),
        description=signal(description),
        unbound=not bound,
        evidence=digest(pr) if bound else None,
        uses=[],
    )


def validate_blob(blob, raw):
    if blob == "0" * 40:
        require(raw == b"", "nonempty absent blob")
    else:
        require(
            hashlib.sha1(b"blob %d\0" % len(raw) + raw).hexdigest() == blob,
            "blob mismatch",
        )


def locate(raw, declaration):
    """Return a unique full-line byte offset. Decline ambiguous substring matches."""
    require(declaration and b"\r" not in declaration, "invalid span")
    pos = raw.find(declaration)
    if pos < 0 or raw.count(declaration) != 1:
        return None
    if pos and raw[pos - 1 : pos] != b"\n":
        return None
    end = pos + len(declaration)
    return pos if end == len(raw) or raw[end : end + 1] == b"\n" else None


def classify(before, after, declaration):
    i, j = locate(before, declaration), locate(after, declaration)
    if i is None:
        return "absent_both" if j is None else "after_only"
    if j is None:
        return "before_only"
    return "prefix_changed" if before[:i] != after[:j] else "same_through_span"


def changes(before, after, spans):
    result = {}
    for key, value in spans.items():
        require(sha(value.decode()) == key, "wrong declaration")
        result[key] = classify(before, after, value)
    return dict(uses=[], decisions=result, counts=dict(Counter(result.values())))
