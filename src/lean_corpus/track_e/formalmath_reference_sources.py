"""Private source coverage check for the nine answer-free reference streams.

A file with zero original signatures has no row in the signature stream.
Require the full source index and link every such file to supplemental
coverage before accepting any normalized output. All identities stay inside
the isolated worker. This check alone never grants screening authority.
"""
from hashlib import sha256

from .formalmath_admission import require, pin
from .formalmath_reference_ingress import GROUPS, _line, _surface


# Files, files with diagnostics, unresolved files, emitted signatures.
POPULATIONS = {"mini": (488, 12, 7, 481), "putnam": (672, 32, 32, 640)}


class SourceCoverage:
    def __init__(self, raw, *, expected, guard):
        guard()
        require(len(raw) <= 256 * 1024 and sha256(raw).hexdigest() == expected,
                "source index pin")
        index = _line(raw)
        require(type(index) is dict and index.keys() == POPULATIONS.keys(), "source scope")
        self.original = {}
        self.positions = {}
        self.missing = set()
        self.all_groups = set()
        self.recovered = set()
        self.seen = {name: set() for name in GROUPS}
        self.guard = guard
        for pop, counts in POPULATIONS.items():
            rows = index[pop]
            require(type(rows) is list and len(rows) == counts[0], "source population")
            diag = empty = signatures = 0
            stream = pop + "_surface"
            self.original[stream] = []
            self.positions[stream] = 0
            for i, item in enumerate(rows):
                if i % 64 == 0:
                    guard()
                require(type(item) is list and len(item) == 3, "source entry")
                group, errors, n = item
                require(pin(group) and group not in self.all_groups and type(errors) is int
                        and errors >= 0 and type(n) is int and n in (0, 1), "source binding")
                self.all_groups.add(group)
                diag += int(errors > 0)
                empty += int(n == 0)
                signatures += n
                if n:
                    self.original[stream].append((group, errors))
                else:
                    self.missing.add(group)
            require((len(rows), diag, empty, signatures) == counts, "source counts")
        guard()

    def observe(self, stream, row):
        require(stream in GROUPS, "source stream")
        group = _surface(row)
        _, errors, signatures = row
        require(group in self.all_groups and group not in self.seen[stream]
                and len(signatures) == 1, "source lineage")
        if stream in self.original:
            pos = self.positions[stream]
            require(pos < len(self.original[stream])
                    and self.original[stream][pos] == (group, errors), "source order")
            self.positions[stream] += 1
        else:
            require(errors == 0, "supplement diagnostic")
            if stream in ("scoped_native", "fallback") and group in self.missing:
                self.recovered.add(group)
        self.seen[stream].add(group)

    def finish(self):
        self.guard()
        require(all(len(self.seen[n]) == count for n, count in GROUPS.items())
                and self.recovered == self.missing, "unresolved source coverage")
        return dict(files=len(self.all_groups), recovered=len(self.recovered))
