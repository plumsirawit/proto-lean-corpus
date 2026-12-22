"""Source-specific candidate checks for an independently acquired MIT project."""

import re

from . import library
from .logic import require


JAMES_ORIGIN = "jamesyc/proofs"
JAMES_REVISION = "1d20ff7a90d31ef26fd354b6e46fea8178de0ed0"
JAMES_GRANT = "66b58a09e7e68c8b9b1299be0dcb63f49be3a29066e2b94b7df6083fbf1a57c0"
JAMES_SCOPE = re.compile(r"(?:BHPT|Pivot|ErdosPosa)(?:/[A-Za-z0-9_]+)*\.lean")
EXTRA_RIGHTS = re.compile(
    r"copyright|all rights reserved|licen[sc]e:|adapted from|copied from|"
    r"derived from|based on|ported from|port of|permission from|"
    r"no[-_ ]?(?:ai|ml|training)|do not use[^\n]{0,40}(?:AI|ML|training)|"
    r"not (?:for|permitted|authorized|allowed)[^\n]{0,40}(?:AI|ML|training)|"
    r"non[- ]?commercial|no derivatives|"
    r"CC[- ]BY[- ](?:NC|ND|SA)|miniF2F|PutnamBench|proofnet|benchmark",
    re.I,
)


def validate(source, file, raw, path):
    """Confirm the source-specific candidate grant and exact reviewed bytes."""
    require(
        file["sha256"] == library.sha(raw.decode())
        and raw.startswith(file["notice"].encode())
        and file["uses"] == [],
        "source drift",
    )
    if file["license"] == "Apache-2.0":
        require(library.screen(raw.decode()) == "permissive_candidate", "source drift")
        return
    require(
        file["license"] == "MIT"
        and source["origin"] == JAMES_ORIGIN
        and source["revision"] == JAMES_REVISION
        and source["license"] == JAMES_GRANT
        and JAMES_SCOPE.fullmatch(path)
        and file["notice"] == ""
        and file["review"] == "candidate"
        and not EXTRA_RIGHTS.search(raw.decode()),
        "unreviewed external grant or source-specific rights signal",
    )
