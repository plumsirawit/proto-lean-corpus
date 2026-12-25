"""Resume an immutable, ordered public index range after a bounded selection.

The caller validates the prior plan, frozen revision and index bytes, and
excludes all earlier selections by source, submission and content.
"""
from hashlib import sha256
import re


def continuation(start, stop, visited, selected, cap):
    """Return the next index, number of committed lines and last-line pin."""
    if not (type(start) is type(stop) is type(cap) is int and
            0 <= start < stop and cap > 0 and len(selected) <= cap):
        raise ValueError("invalid range")
    if (not visited or any(type(i) is not int for i in visited)
            or sorted(visited) != list(range(start, start + len(visited)))
            or max(visited) >= stop):
        raise ValueError("incomplete index prefix")
    prior = (start, 0)
    for index, number, digest in selected:
        if (type(index) is not int or type(number) is not int or number <= 0
                or index not in visited or (index, number) <= prior
                or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest)):
            raise ValueError("invalid selection order")
        prior = (index, number)
    if len(selected) == cap:
        if prior[0] != max(visited):
            raise ValueError("cap cursor outside last index")
        return tuple(selected[-1])
    if max(visited) != stop - 1:
        raise ValueError("premature exhaustion")
    return stop, 0, None


def remaining(raw, number, digest):
    """Yield original one-based offsets without redrawing a committed line."""
    lines = raw.splitlines(keepends=True)
    if type(number) is not int or not 0 <= number <= len(lines):
        raise ValueError("cursor outside index")
    if (sha256(lines[number - 1]).hexdigest() if number else None) != digest:
        raise ValueError("changed cursor line")
    for i in range(number, len(lines)):
        yield i + 1, lines[i]
