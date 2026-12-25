"""Recover original Lean block boundaries from two archived replay formats.

The caller checks the receipt against its frozen index. These views only
select blocks for fresh isolated replay. They confer no approval or credit.
"""
from hashlib import sha256

from .formalmath_reduction import require


def view(obj, path, raw):
    """Retain every match for ledger reconciliation, including ambiguous ones."""
    require(sha256(raw).hexdigest() == obj["source"], "source drift")
    doc = dict(path=path, digest=obj["source"], parents=[], results=[], all=[])
    for record in obj["results"]:
        if isinstance(record, list):
            _, status, steps, info = record
        else:
            status = record["status"]
            if status != "match":
                continue
            steps, info = record["steps"], record["native"]
        if status != "match":
            continue
        lo, hi = info[:2]
        require(0 <= lo < hi <= len(raw) and steps, "invalid declaration")
        doc["all"].append((lo, hi, steps))
        spans = [step[:2] for step in steps]
        previous = lo
        for start, end in spans:
            require(previous <= start < end <= hi, "invalid action order")
            require(raw[start:end].decode().strip(), "empty action")
            previous = end
        require(previous == hi, "partial proof")
        choices = [(b, seq) for b, end, seq in info[3]
                   if end == hi and lo < b and b + 2 <= spans[0][0]
                   and raw[b:b + 2] == b"by" and raw[lo:b].rstrip().endswith(b":=")
                   and [z[:2] for z in seq] == spans]
        if len(choices) != 1:
            continue
        begin, seq = choices[0]
        require(all(len(z) == 3 and type(z[2]) is bool for z in seq), "parser flags")
        doc["parents"].append([lo, hi, begin, seq])
        doc["results"].append([status, steps])
    return doc
