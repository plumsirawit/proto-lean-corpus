"""Source-specific candidate checks for an independently acquired MIT project."""

import re

from . import library
from .logic import require


JAMES_ORIGIN = "jamesyc/proofs"
JAMES_REVISION = "1d20ff7a90d31ef26fd354b6e46fea8178de0ed0"
JAMES_GRANT = "66b58a09e7e68c8b9b1299be0dcb63f49be3a29066e2b94b7df6083fbf1a57c0"
JAMES_SCOPE = re.compile(r"(?:BHPT|Pivot|ErdosPosa)(?:/[A-Za-z0-9_]+)*\.lean")
TAUTOLOGY_ORIGIN = "siqiliu-tsinghua/tautology"
TAUTOLOGY_REVISION = "261012c7540673d59a4015371b7618b7573d43da"
TAUTOLOGY_GRANT = "03f22eab8d0a57c38d5072228f15101ca36cd57c62975e426771d576c5795b2f"
TAUTOLOGY_SCOPE = re.compile(r"Tautology(?:/[A-Za-z0-9_]+)*\.lean")
DIFFERENTIAL_ORIGIN = "qinz1yang/differential-geometry"
DIFFERENTIAL_REVISION = "260d78bde1734eea2c25ed8b015c254d680f481f"
DIFFERENTIAL_GRANT = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
DIFFERENTIAL_NOTICE = "2966ba1f8cdec6fb2cf08e2dfbb581320c3588ef70f958ecd416361b4b1e16e3"
DIFFERENTIAL_SCOPE = re.compile(
    r"DifferentialGeometry/(?:Analysis|Geometry|Topology)(?:/[A-Za-z0-9_]+)*\.lean"
)
MIT_SCOPES = {
    JAMES_ORIGIN: (JAMES_REVISION, JAMES_GRANT, JAMES_SCOPE),
    TAUTOLOGY_ORIGIN: (TAUTOLOGY_REVISION, TAUTOLOGY_GRANT, TAUTOLOGY_SCOPE),
}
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
    if source["origin"] == DIFFERENTIAL_ORIGIN:
        text = raw.decode()
        explicit = library.screen(text) == "permissive_candidate"
        inherited = (
            not file["notice"]
            and not EXTRA_RIGHTS.search(text)
            and not library.SIGNALS.search(text)
            and not re.search(r"(?m)^\s*(?:#eval|run_cmd|axiom |unsafe |initialize )", text)
        )
        require(
            source["revision"] == DIFFERENTIAL_REVISION
            and source["license"] == DIFFERENTIAL_GRANT
            and source["notice_sha256"] == DIFFERENTIAL_NOTICE
            and DIFFERENTIAL_SCOPE.fullmatch(path)
            and file["upstream_path"] == path
            and file["license"] == "Apache-2.0"
            and file["review"] == "candidate"
            and (explicit or inherited),
            "unreviewed native differential-geometry grant or provenance",
        )
        return
    if file["license"] == "Apache-2.0":
        require(library.screen(raw.decode()) == "permissive_candidate", "source drift")
        return
    scope = MIT_SCOPES.get(source["origin"])
    require(
        file["license"] == "MIT"
        and scope is not None
        and source["revision"] == scope[0]
        and source["license"] == scope[1]
        and scope[2].fullmatch(path)
        and file["notice"] == ""
        and file["review"] == "candidate"
        and not EXTRA_RIGHTS.search(raw.decode()),
        "unreviewed external grant or source-specific rights signal",
    )
