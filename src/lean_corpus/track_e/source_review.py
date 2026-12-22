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
AXEL_RESEARCH_ORIGIN = "AxelHu/math-research"
AXEL_RESEARCH_REVISION = "9a368c2e113188b54c3838c9bd1d046d67a0ca92"
AXEL_OVERLAPS_ORIGIN = "AxelHu/exact-overlaps"
AXEL_OVERLAPS_REVISION = "1585e00d322f1ed7742d7a585b2e1c9f6f0dcb9f"
AXEL_GRANT = "9826cc7b61d70e0bad7e938c5d1b049c29ece942368c325abe2d1def1afbdc0a"
# The pinned catalogues pair manuscripts with independently licensed formal code.
# Only the formal library code is within this source review.
AXEL_SCOPE = re.compile(
    r"formal/(?!.*(?i:mini.?f2f|putnambench|proofnet))"
    r"(?!(?:.*/)?(?i:benchmarks?|tests?|eval(?:uation)?|fixtures?|challenges?)(?:/|\.lean$))"
    r"(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean"
)
DIFFERENTIAL_ORIGIN = "qinz1yang/differential-geometry"
DIFFERENTIAL_REVISION = "260d78bde1734eea2c25ed8b015c254d680f481f"
DIFFERENTIAL_GRANT = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
DIFFERENTIAL_NOTICE = "2966ba1f8cdec6fb2cf08e2dfbb581320c3588ef70f958ecd416361b4b1e16e3"
DIFFERENTIAL_SCOPE = re.compile(
    r"DifferentialGeometry/(?:Analysis|Geometry|Topology)(?:/[A-Za-z0-9_]+)*\.lean"
)
INFINITARY_ORIGIN = "EgoFakeFantasy/InfinitaryCombinatorics"
INFINITARY_REVISION = "fc2c313e9355eb4aeb876129e1c1f827664c6bab"
INFINITARY_GRANT = "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"
INFINITARY_NOTICE = "bed85b5e9df506ef7d69bbcb79b94d9d3c743ee3f3093943911a34a6f353f0fe"
INFINITARY_SCOPE = re.compile(r"InfinitaryCombinatorics(?:/[A-Za-z0-9_]+)*\.lean")
YESMETA_ORIGIN = "lanxinge/YesMetaZFC"
YESMETA_REVISION = "fdf328e5e071457225cbe981b98f7091b7e341b5"
YESMETA_GRANT = "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"
YESMETA_NOTICE = "5cdc11ac0fb5c12d91a44343c1895e2939af29ab9669c0066ab167946adb1266"
# Resolve the separately attributed arithmetic material before broadening this
# native-source scope.
YESMETA_SCOPE = re.compile(
    r"YesMetaZFC/(?:"
    r"SetTheory/(?:Ord|Card)/Arithmetic(?:/[A-Za-z0-9_]+)*\.lean"
    r"|(?!.*(?i:arithmetic))(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean)"
)
FOUNDATION_ORIGIN = "FormalizedFormalLogic/Foundation"
FOUNDATION_REVISION = "9167f2d0e383d5ab6bd2ff4af6d00a4eca893de5"
FOUNDATION_GRANT = "37823cdb626011c7f658442954b53cfca18c34c589c5326d4fe307f1158b1145"
FOUNDATION_METADATA = "8e373e93db1ce823929f5542b5c7d95f28fb27ce9016e8c44d763201b60c5b45"
FOUNDATION_CONTRIBUTION_REVIEW = "eda0ee3cf8ffce433da67f941e4556e4b010a6a4e135590a29d53185e8011bdb"
FOUNDATION_CITATION = "7f3eba1aba0eb922833285c7ae6315507a9d777d97eddb15fc5b1d0b250b1584"
FOUNDATION_REFERENCES = "67b482365fe8a822bc8d81a237a31726f4a96c1ac5f44043dab7b43d177a0bfc"
FOUNDATION_SIGNAL_REVIEW = "3c9446e00aeb3c9737cfb3b0f44a59b4cc36f57af25ade8cbb90cb5ce35dd3cd"
FOUNDATION_METAMATH_RECEIPT = "3e0f5b2a1c83f5966a946c03502de0103a867c719bad6e5bf4f7d5cc6980390c"
FOUNDATION_METAMATH_PATH = "Foundation/FirstOrder/SetTheory/FunctionSet.lean"
FOUNDATION_REVIEWED_SIGNALS = {
    "Foundation/FirstOrder/Syntax/Classical/BoundingHierarchy.lean":
        "518c0b37bbe8896aa4e7f864bfa8b972d29daa6791d02d7052e4fcbc52786644",
    "Foundation/Logic/Semantics.lean":
        "a9557c4f3531d17cb5ea104ee02b3caa53ca731db86c9e7dbbcaaee9a19c5264",
    "Foundation/Propositional/Entailment/Minimal.lean":
        "1385a1fc4bc40ddecc40375e2a2770a3a8591a9e9b3e3969d1c1b8dba03cf88e",
    "Foundation/FirstOrder/Syntax/Classical/BinderNotation.lean":
        "3d4b6b36076d9679765474c48ebf8dcae1fe123732ee7232a562c48b8314db5f",
    FOUNDATION_METAMATH_PATH:
        "be9bf746a559a158c194235b3f330d377d00a6230052cf074306a3e9c5ec9770",
}
# The contribution guide identifies the arithmetic library as a port from
# AlphaCentauri. Leave that source scope held pending its separate rights review.
FOUNDATION_SCOPE = re.compile(
    r"Foundation/(?!.*(?i:mini.?f2f|putnambench|proofnet|benchmark))"
    r"(?!(?:.*/)?(?i:arithmetic|tests?|eval(?:uation)?)(?:/|\.lean$))"
    r"(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean"
)
ALPHACENTAURI_ORIGIN = "FormalizedFormalLogic/AlphaCentauri"
ALPHACENTAURI_REVISION = "639affd056abde0ec92b786abed50df1fcb1c377"
ALPHACENTAURI_GRANT = FOUNDATION_GRANT
ALPHACENTAURI_METADATA = "d6672b4829ab6912e68cbb247b6a0c1bc9ee11357ea97434dd0f1de959967a33"
ALPHACENTAURI_CONTRIBUTION = "ccab1f53bb4d50a5cdebfb0ca51b51f978bad66e143eef8ba501c55d0dc5ddf4"
ALPHACENTAURI_REFERENCES = "528e2c96828d2de8d5c4e5ee3c0c25c47efc190ec9f44a2dbcc6a752f0c6afd9"
ALPHACENTAURI_INVENTORY = "9f34b1c9721088124d6f2137f11136f5e4a60a95b66b617c0b6900f0be34abad"
ALPHACENTAURI_MANIFEST = "ce5ae7da3cef0aabbd80b2554a94912c2420398fd50ec61a081f87aece85ef9d"
ALPHACENTAURI_SCOPE = re.compile(
    r"AlphaCentauri/(?!.*(?i:mini.?f2f|putnambench|proofnet|benchmark|open.?problem))"
    r"(?!(?:.*/)?(?i:zoo|tests?|eval(?:uation)?)(?:/|\.lean$))"
    r"(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean"
)
ROOT_APACHE_SCOPES = {
    DIFFERENTIAL_ORIGIN: (
        DIFFERENTIAL_REVISION, DIFFERENTIAL_GRANT, DIFFERENTIAL_NOTICE, DIFFERENTIAL_SCOPE,
    ),
    INFINITARY_ORIGIN: (
        INFINITARY_REVISION, INFINITARY_GRANT, INFINITARY_NOTICE, INFINITARY_SCOPE,
    ),
    YESMETA_ORIGIN: (
        YESMETA_REVISION, YESMETA_GRANT, YESMETA_NOTICE, YESMETA_SCOPE,
    ),
}
MIT_SCOPES = {
    JAMES_ORIGIN: (JAMES_REVISION, JAMES_GRANT, JAMES_SCOPE),
    TAUTOLOGY_ORIGIN: (TAUTOLOGY_REVISION, TAUTOLOGY_GRANT, TAUTOLOGY_SCOPE),
    AXEL_RESEARCH_ORIGIN: (AXEL_RESEARCH_REVISION, AXEL_GRANT, AXEL_SCOPE),
    AXEL_OVERLAPS_ORIGIN: (AXEL_OVERLAPS_REVISION, AXEL_GRANT, AXEL_SCOPE),
}
EXTRA_RIGHTS = re.compile(
    r"copyright|all rights reserved|licen[sc]e:|adapted from|copied from|"
    r"derived from|based on|\bported from\b|\bport of\b|permission from|"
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
    if source["origin"] == FOUNDATION_ORIGIN:
        text = raw.decode()
        reviewed_signal = path in FOUNDATION_REVIEWED_SIGNALS
        if reviewed_signal:
            require(
                file["sha256"] == FOUNDATION_REVIEWED_SIGNALS[path]
                and source.get("source_signal_review") == FOUNDATION_SIGNAL_REVIEW,
                "unbound Foundation source-specific review",
            )
            if path == FOUNDATION_METAMATH_PATH:
                require(
                    source.get("metamath_fv3_receipt") == FOUNDATION_METAMATH_RECEIPT,
                    "unbound Metamath adaptation grant",
                )
        require(
            source["revision"] == FOUNDATION_REVISION
            and source["license"] == FOUNDATION_GRANT
            and source["source_metadata"] == FOUNDATION_METADATA
            and source["contribution_review"] == FOUNDATION_CONTRIBUTION_REVIEW
            and source["citation"] == FOUNDATION_CITATION
            and source["references"] == FOUNDATION_REFERENCES
            and FOUNDATION_SCOPE.fullmatch(path)
            and file["upstream_path"] == path
            and file["license"] == "Apache-2.0"
            and file["review"] == "candidate"
            and not file["notice"]
            and (reviewed_signal or (not EXTRA_RIGHTS.search(text) and not library.SIGNALS.search(text)))
            and not re.search(r"Alpha.?Centauri", text, re.I)
            and not re.search(r"(?m)^\s*(?:#eval|run_cmd|axiom |unsafe |initialize )", text),
            "unreviewed Foundation source or dependency provenance",
        )
        return
    if source["origin"] == ALPHACENTAURI_ORIGIN:
        text = raw.decode()
        require(
            source["revision"] == ALPHACENTAURI_REVISION
            and source["license"] == ALPHACENTAURI_GRANT
            and source["source_metadata"] == ALPHACENTAURI_METADATA
            and source["contribution_review"] == ALPHACENTAURI_CONTRIBUTION
            and source["references"] == ALPHACENTAURI_REFERENCES
            and source["source_inventory"] == ALPHACENTAURI_INVENTORY
            and source["source_manifest"] == ALPHACENTAURI_MANIFEST
            and ALPHACENTAURI_SCOPE.fullmatch(path)
            and file["upstream_path"] == path
            and file["license"] == "Apache-2.0"
            and file["review"] == "candidate"
            and not file["notice"]
            and not EXTRA_RIGHTS.search(text)
            and not library.SIGNALS.search(text)
            and not re.search(
                r"(?m)^\s*(?:(?:public|private)\s+)*(?:#eval|run_cmd|axiom |unsafe |initialize )"
                r"|\b(?:sorry|admit|sorryAx|native_decide|open_problem)\b", text
            ),
            "unreviewed AlphaCentauri source or dependency provenance",
        )
        return
    root_scope = ROOT_APACHE_SCOPES.get(source["origin"])
    if root_scope is not None:
        revision, grant, notice, scope = root_scope
        text = raw.decode()
        explicit = library.screen(text) == "permissive_candidate"
        inherited = (
            not file["notice"]
            and not EXTRA_RIGHTS.search(text)
            and not library.SIGNALS.search(text)
            and not re.search(r"(?m)^\s*(?:#eval|run_cmd|axiom |unsafe |initialize )", text)
        )
        require(
            source["revision"] == revision
            and source["license"] == grant
            and source["notice_sha256"] == notice
            and scope.fullmatch(path)
            and file["upstream_path"] == path
            and file["license"] == "Apache-2.0"
            and file["review"] == "candidate"
            and (explicit or inherited),
            "unreviewed native root grant or provenance",
        )
        if source["origin"] == YESMETA_ORIGIN:
            require(
                not re.search(r"BMS-Well-Ordering|BMS[- ]specific", text, re.I),
                "unreviewed arithmetic adaptation",
            )
        return
    if file["license"] == "Apache-2.0":
        require(library.screen(raw.decode()) == "permissive_candidate", "source drift")
        return
    scope = MIT_SCOPES.get(source["origin"])
    scope_path = path
    if source["origin"] in (AXEL_RESEARCH_ORIGIN, AXEL_OVERLAPS_ORIGIN):
        # Lake's srcDir is formal. Receipts may use a module-relative path,
        # but the source grant remains bound to its exact upstream path.
        scope_path = file.get("upstream_path", "")
        require(
            scope_path in (path, "formal/" + path),
            "unbound formal source anchor",
        )
    require(
        file["license"] == "MIT"
        and scope is not None
        and source["revision"] == scope[0]
        and source["license"] == scope[1]
        and scope[2].fullmatch(scope_path)
        and file["notice"] == ""
        and file["review"] == "candidate"
        and not EXTRA_RIGHTS.search(raw.decode()),
        "unreviewed external grant or source-specific rights signal",
    )
