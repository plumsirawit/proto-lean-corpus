"""Quarantine diagnostics only. Text similarity is not semantic equivalence."""

from collections import Counter
import re

from .formal_index import LABEL
from .survey import key

DECL = re.compile(r"\b(?:theorem|lemma)\s+([\w'.?!]+)(?=\s|[:(\[{])")
ADMISSION = re.compile(r"\b(?:sorry|sorryAx|admit)\b")
IMPORT = re.compile(r"(?m)^\s*import\s")
OFFLINE = re.compile(r'--|/-|["`«»#]')


def shape(statement):
    """Replace one simple declaration name, squeeze whitespace. No use for admission."""
    matches = list(DECL.finditer(statement))
    if len(matches) != 1:
        return None
    a, b = matches[0].span(1)
    return " ".join((statement[:a] + "_" + statement[b:]).split())


def profile(pairs, stream):
    totals = Counter()
    for statement, proof in pairs:
        totals["rows"] += 1
        if not statement or not proof or LABEL.search(statement) or LABEL.search(proof):
            totals["held"] += 1
            continue
        surface = shape(statement)
        if surface is None:
            totals["unparsed"] += 1
        else:
            stream.write(key(surface).hex().encode("ascii") + b"\n")
        totals["statement_import"] += bool(IMPORT.search(statement))
        totals["proof_hole_marker"] += bool(ADMISSION.search(proof))
        totals["statement_offline_marker"] += bool(OFFLINE.search(statement))
        totals["proof_offline_marker"] += bool(OFFLINE.search(proof))
        totals["by_prefix"] += proof.lstrip().startswith("by")
    return totals
