"""Read candidate projections inside custody, before any reference access.

The trusted launcher pins the envelope independently from verified producer
receipts. Only opaque bindings enter this reader, never the action crosswalk.
A draft may exercise projection validation alone. Neither path grants use.
"""
from hashlib import sha256
import json

from .formalmath_admission import digest, frame, pin, require
from .formalmath_screen_request import LISTS, SCALARS
from .formalmath_withdrawals import RANK, SCHEMA, epoch

FIELDS = SCALARS | LISTS | {"handle", "family", "role", "binding"}
STATUS = set("schema policy request staging generation registry issued expires statuses epoch".split())
ENVELOPE = set("request selection staging policy generation epoch environment raw bindings".split())


def projection(stream, bindings, *, raw_pin, bindings_pin, environment, guard):
    """Read canonical decompressed lines against handle -> [binding, family]."""
    guard()
    require(pin(raw_pin) and pin(environment) and bindings and digest(bindings) == bindings_pin,
            "projection pins")
    checksum = sha256()
    features = {}
    for i, h in enumerate(sorted(bindings)):
        if i % 128 == 0:
            guard()
        raw = stream.readline(16 * 1024**2 + 1)
        require(type(raw) is bytes and 0 < len(raw) <= 16 * 1024**2, "candidate frame")
        row = json.loads(raw)
        require(type(row) is dict and row.keys() == FIELDS and frame(row) == raw,
                "candidate encoding")
        require(pin(h) and row["handle"] == h and row["role"] == "proof_supervision"
                and pin(row["binding"]) and pin(row["family"])
                and [row["binding"], row["family"]] == bindings[h], "candidate membership")
        require(row["environment"] == environment and all(pin(row[k]) for k in SCALARS)
                and all(type(row[k]) is list and all(map(pin, row[k])) for k in LISTS)
                and len(row["origins"]) == 2, "feature schema")
        for k in ("windows", "subtrees", "dependencies"):
            require(len(row[k]) == len(set(row[k])), "duplicate feature")
        checksum.update(raw)
        features[h] = {k: row[k] for k in SCALARS | LISTS}
    guard()
    require(stream.read(1) == b"" and checksum.hexdigest() == raw_pin
            and digest(bindings) == bindings_pin, "projection drift")
    return features


def intake(stream, bindings, envelope, status, *, envelope_pin, clock, guard):
    """Reject stale, partial or mismatched status, retaining every hold."""
    def current():
        guard()
        now = clock()
        require(envelope.keys() == ENVELOPE and digest(envelope) == envelope_pin
                and all(pin(envelope[k]) for k in ENVELOPE - {"generation"})
                and type(envelope["generation"]) is int and envelope["generation"] >= 2,
                "unbound envelope")
        require(status.keys() == STATUS and status["schema"] == SCHEMA
                and type(status["generation"]) is int and pin(status["registry"])
                and all(status[k] == envelope[k] for k in ("request", "staging", "policy",
                                                          "generation", "epoch"))
                and epoch(status) == envelope["epoch"], "unbound status")
        require(all(type(t) is int for t in (status["issued"], now, status["expires"]))
                and status["issued"] <= now < status["expires"], "inactive epoch")
        states = status["statuses"]
        require(type(states) is dict and states.keys() == bindings.keys()
                and all(s in RANK for s in states.values()), "status coverage")

    current()
    features = projection(stream, bindings, raw_pin=envelope["raw"],
                          bindings_pin=envelope["bindings"], environment=envelope["environment"],
                          guard=guard)
    current()
    return features, dict(status["statuses"])
