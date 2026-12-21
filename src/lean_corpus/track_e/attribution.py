"""Hold possible machine contributions for upstream and teacher review.

A match may be an ordinary name or mathematical term. Absence of a match
cannot establish authorship. This check only adds holds.
"""

from collections import Counter
import re

from .fixture import sha


MODEL_MARKER = re.compile(
    r"(?<![^\W_])(?:claude|anthropic|openai|gemini|opus|sonnet|haiku|chat[- ]?gpt|gpt(?:[- ]?\d+(?:\.\d+)?[a-z]?)?"
    r"|copilot|codex|llms?|aristotle|harmonic|deepseek|goedel|grok|qwen|kimi(?:na)?|leandojo|leandex|proofpilot|mistral"
    r"|(?:machine|model|ai|llm)[ -](?:generated|assisted|written)|artificial intelligence|language model)(?![^\W_])",
    re.IGNORECASE,
)


def assess(text):
    hits = []
    for line, value in enumerate(text.splitlines(), 1):
        for match in MODEL_MARKER.finditer(value):
            hits.append(
                dict(marker=match[0].casefold(), line=line, line_sha256=sha(value))
            )
    return dict(
        source_sha256=sha(text),
        signals=hits,
        counts=dict(Counter(item["marker"] for item in hits)),
        disposition="teacher_review" if hits else "no_marker_found",
        uses=[],
    )
