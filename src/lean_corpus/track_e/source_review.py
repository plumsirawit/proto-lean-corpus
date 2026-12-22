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
INFOGEOMETRY_ORIGIN = "nickgou-nuke/info-geometry-lean"
INFOGEOMETRY_REVISION = "fe24e350b08fdea04f74c0748ef9fd9417c47529"
INFOGEOMETRY_GRANT = "a6cba85bc92e0cff7a450b1d873c0eaa2e9fc96bf472df0247a26bec77bf3ff9"
INFOGEOMETRY_NOTICE = "9267496f1ec467f69089194cb2000a20064306cda2f7bd0a5db7bbca86c5cf56"
INFOGEOMETRY_SOURCE_MANIFEST = "ceb11ec7ca6c59a1d7787a9bb90a46c8fed69f1b751ee1834ea6a446c92cec98"
INFOGEOMETRY_INVENTORY = "60b7cd25453c70e3f8e10be01aaf7f29e7269561e9cc38acfb9a8c3df52b9531"
INFOGEOMETRY_BUILD_PLAN = "5fb3bef38fd0e0dfd5beed3f2eade2d4de707ab2e1ac138541e07cc2d94819b2"
INFOGEOMETRY_CITATION = "8de8372235a08c18c2b11501004171717d615abd4c345065e5440b4b051eff04"
INFOGEOMETRY_ORIGINAL_CONFIG = "dadadc57bcd0385ca7f22ece948f85d0ff2ed5d11c542f66be1135f15d3070aa"
INFOGEOMETRY_PILOT_SOURCES = {
    "InfoGeometry/Algebra/FiniteSpinAlgebra.lean": "9007f5e058a9662df00bce7cc59df337754013c271ec26ac446e139442de1567",
    "InfoGeometry/Arithmetic/FinitePrimeGroverOracle.lean": "3de14e0eb4e9915c292288727a363ee87cf5abe6b1f5153b868791f9e5211461",
    "InfoGeometry/Arithmetic/FiniteRiemannPrimeState.lean": "a0254ad3ed71a7a51d20dd4bdf1e46661b86c0b3102b7594994d29c80fcba0d3",
    "InfoGeometry/Arithmetic/GenuineBounds.lean": "0142dafa7de597ef2abc4017fb32020834f2cbca1fcfdf531d89526ce16c03a3",
    "InfoGeometry/Arithmetic/MajoranaPolyaHilbert/BerryKeating.lean": "a50f1559ba6c9c190f18417577f192f9cd9f1ed95c4acf51a271a9b35a2d9f25",
    "InfoGeometry/Arithmetic/PrimeBosonFermionGas.lean": "7bf0ddb5ac0337ca691a404c81cda833f0feda8930b93a32b1fbc1b3671cc916",
    "InfoGeometry/Arithmetic/PrimeWeylDenominatorBridge.lean": "82bbec89349c8f50c0a359a1de4914615f0f4fb109412b147df0acfe45b20b79",
    "InfoGeometry/Arithmetic/PrimonFinite.lean": "8b934df3568453f21d2f1d35da7ca96d17da5e89ee07491197db9f391247a1de",
    "InfoGeometry/Arithmetic/RHQuantumStabilityBridge.lean": "f37363f0336bb3f0e47e7351219d8118504a3315ab001d5f916009fd3fc49825",
    "InfoGeometry/Core/JordanAssociatorRing.lean": "120e038c4477fb37e9cf291052a5cdd38b89ad8811bcb311fcc3ecdc7b6eeec0",
    "InfoGeometry/OperatorAlgebra/SignedBogoliubovCAR.lean": "d764d5c49240fccc4774d6d0d1a595bc9b934ea4badfb5ed59f62a6e0b6d42a8",
    "InfoGeometry/OperatorAlgebra/ThermalBogoliubovCAR.lean": "6214daf3dd3c7943566958fa6237b08f986bad330a89ed5c3b7b08a51af93dce",
    "InfoGeometry/Physics/NuclearInternalExternalParityFactorization.lean": "4f1c93c7cb35527db12e9222daf26af854a889b8642e90ca0d17aab2eda90044",
    "InfoGeometry/Physics/NuclearOperatorSuperSoloviev.lean": "05e9fb3dddde1df3658a98db67dbd7a2f0bd0ff59195d5e0ff2a4550f514478d",
    "InfoGeometry/Physics/NuclearParityGradedHamiltonian.lean": "286482ff7ae459f3170eafa1a6de2f760da0d58f9af41d95b8d833ded4bd9ede",
    "InfoGeometry/Physics/OperatorRPABlock.lean": "41b834c435b8b7763ec901ade72b5724480172014bef69aeeb1c7581cf5b9e96",
    "InfoGeometry/Projective/BinarySymplecticGeometry.lean": "c0904c4c1faa96fd9691a1f7af7f8f4f97714da2b8a6574ec285748636af9812",
    "InfoGeometry/Projective/IncidenceMatroid.lean": "ae2ffbe53f538f76bae4fc90a5ab035a2c6d8b02b2948a7ece81bb62902aef57",
    "InfoGeometry/Projective/IncidenceRank.lean": "29b30d83ddf6eb4b7006d7e7fe52868d5217aa91022b43e3f063afa0a6e28ecb",
    "InfoGeometry/Projective/ProjectionIncidence.lean": "f11cc7df8ef2dbc39098ef8c975c0e75c5118fd08642b408882d9147aedce50a",
    "InfoGeometry/Projective/ProjectionRankGeometry.lean": "0c995df8bee0ca13bd312960ff09955029a91e73f347f85ab9b4ef6f5bbd01a7",
    "InfoGeometry/Quantum/BinaryWeyl.lean": "24d93ab12bc07319b2a8763c1bc7115b2a5293630d2ffc8f10bf1a26ae63be2a",
    "InfoGeometry/Quantum/SylvesterWeylBraidBridge.lean": "68494cef00dea1dab7266a0f74337a80f53e9ee5c0a35387f069dcd46e541f6a",
    "InfoGeometry/Quantum/TwoQubitPauliGeometry.lean": "119d825ba5c3b12ab944dccbb800e42dd5e32d665f209cf614c921a9adcf6c76",
    "InfoGeometry/QuantumContext/AharonovTwoStateSphereTime.lean": "78e46f205cc5003e32ca0dec93669d07b62e514e4e15ac295665d450db02f870",
    "InfoGeometry/SuperGrassmannian/SuperGrassmannianProjectorBridge.lean": "7472b344c51324b83aca05e4e1fd1c42809ef8f67915964474646dcc2b91df14",
    "InfoGeometry/SuperGrassmannian/SuperGrassmannianProjectorTransportClosure.lean": "2c2c87bbdad187079d6b51c316a5d82db72a202e656ae6ecb19f3eed33ff0873",
    "InfoGeometry/Weyl/WeylDisplacement.lean": "06b8c475d9c2f5ae2ef7ff3ec2d8d9687ba64cefb5d965acd3893f3165579036",
}
INFOGEOMETRY_SCOPE = re.compile(r"lean/InfoGeometry/(?:[A-Za-z0-9_]+/)*[A-Za-z0-9_]+\.lean")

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
    if source["origin"] == INFOGEOMETRY_ORIGIN:
        text = raw.decode()
        explicit = library.screen(text) == "permissive_candidate"
        require(
            source["revision"] == INFOGEOMETRY_REVISION
            and source["license"] == INFOGEOMETRY_GRANT
            and source["notice_sha256"] == INFOGEOMETRY_NOTICE
            and source["source_manifest"] == INFOGEOMETRY_SOURCE_MANIFEST
            and source["source_inventory"] == INFOGEOMETRY_INVENTORY
            and source["derived_build_plan"] == INFOGEOMETRY_BUILD_PLAN
            and source["citation"] == INFOGEOMETRY_CITATION
            and source["original_configuration"] == INFOGEOMETRY_ORIGINAL_CONFIG
            and file["upstream_path"] == "lean/" + path
            and INFOGEOMETRY_SCOPE.fullmatch(file["upstream_path"])
            and INFOGEOMETRY_PILOT_SOURCES.get(path) == file["sha256"]
            and file["license"] == "Apache-2.0"
            and file["review"] == "candidate"
            and (not file["notice"] or explicit)
            and not library.SIGNALS.search(text)
            and not EXTRA_RIGHTS.search(text.removeprefix(file["notice"]))
            and not re.search(
                r"(?m)^\s*(?:(?:public|private)\s+)*(?:#eval|run_cmd|axiom |unsafe |initialize )"
                r"|\b(?:sorry|admit|sorryAx|native_decide|open_problem)\b", text
            ),
            "unreviewed InfoGeometry native pilot source or provenance",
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
