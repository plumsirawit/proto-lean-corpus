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
INFOGEOMETRY_EXPANSION_INVENTORY = "2949b985d8943f961c72e23c31c55fae6b04bb27a1a4665dab30fead6ef86bc9"
INFOGEOMETRY_EXPANSION_BUILD_PLAN = "d3174e4022727f1f31725841da8643ab58342b9725f8e3fd85da96ca2d02e98f"
INFOGEOMETRY_EXPANSION_SOURCES = {
    'InfoGeometry/Algebra/CentralPowerLocalization.lean': '6e8d313405718777ce152e6c4ef85a5b58b6366f25cca27ce67bcdd7fd16d1ac',
    'InfoGeometry/Algebra/ChakravalaGA.lean': '3acd190dca16c449352fc21e98c0d620ea66bfafa7eeee1a86c689e197e40e94',
    'InfoGeometry/Algebra/ChiralZornBasisSoldering.lean': '48c98a8f8624f060de1aca1b896327dc563d41fe87a5170fab53cb3725846410',
    'InfoGeometry/Algebra/CubicJordanOs.lean': '8e21952b2d6c1ebcaeafb9fc2223b9bdba66bbc3f102a841b06d423bfdedc9b6',
    'InfoGeometry/Algebra/CubicJordanOsExtensions.lean': '5cc4c23c8e04608b1949b867da50c435441dcc9aca1414a0b584237e5d59f572',
    'InfoGeometry/Algebra/CuntzSuperalgebra.lean': '048eac14ec3755ada95953fae76168c3f0ae87c2bae61930126ab3f73b35d0a3',
    'InfoGeometry/Algebra/CuntzTensorQuotient.lean': 'ff995d930b589161e2dcbc9f2885f494ddf9febf5cc5b9aabf65c0ab8de2003d',
    'InfoGeometry/Algebra/ElementaryMatrixOperators.lean': '71c041a3bcc3ef6be614ada7e31f9f8e67deee1e5bd4229e675bb145d83abdca',
    'InfoGeometry/Algebra/EulerLaurentDerivation.lean': 'cffbfcf3063c2941d68b22269c33de9615cb0af13f410eae236d09ab90baa9bb',
    'InfoGeometry/Algebra/FibonacciGrothendieckRing.lean': '73e866bd4052b496875ab2ce95998cd016393d3e4bd6b8e8789e42612806a66a',
    'InfoGeometry/Algebra/Grothendieck.lean': '5ad7f7c1394e43664a53cbca338ed975663192a70d4eb526e16da8cd678628be',
    'InfoGeometry/Algebra/HypercomplexTriad.lean': '25a7792f3ba6ef1e179f0a0da3f196c3c093d50ba085df5a6da2d15b9ff239ad',
    'InfoGeometry/Algebra/KingdonAlgebra.lean': '8cecf2f006c9452ca13f673019d25df30308ec9def4e583317db20fa9b9ca555',
    'InfoGeometry/Algebra/KleinSpinorOrbit.lean': '0067e342e1bfd3b20f42b344f9947ffff7c1b1a91c7f909c075fd61a0dee8796',
    'InfoGeometry/Algebra/MatrixNoncommutativity.lean': '3e743d3b84a0b0c0a228f57fd4c0d580eb99c7dbd759e89a5eb91cecc832f6f8',
    'InfoGeometry/Algebra/NilpotentNonAssocDerivationExp.lean': '9112e0a31f58cd41c62808d7975575924de674a966a35b7a24b06029c6cd4f2b',
    'InfoGeometry/Algebra/NonAssocIteratedLeibniz.lean': '8281d88e0bb65d068a217085fac9e55c8efc169195d5bbcf59cd1579dd9b5a0a',
    'InfoGeometry/Algebra/NoncommutativeZornNambuAssociator.lean': '2f15c020c446a4f92ce4a74d0e9072a759e70cc2f6b260f41bcbd7e7fccf5e9d',
    'InfoGeometry/Algebra/SplitCayleyF2.lean': '19b73ad94ed9d70e88a863939c8c2a19499453a00606cdecb32d0c7c464c32e6',
    'InfoGeometry/Algebra/SplitCayleyF2NormStructural.lean': '26c8297e942ad690a2ab5a20c88d1fb157df49067c88d10d2cb2ed934aea64d1',
    'InfoGeometry/Algebra/SplitOctonionZornAlgebra.lean': 'ac95758a2c8870b1ced73cea82707bc13ef63f81bc04a82c92f9b8b9e9bf42f4',
    'InfoGeometry/Algebra/UnitizationNonAssoc.lean': 'f0ab8757b80a8feaa1a02a25dd2211f55bcbb7884e8573bb66f78686a515883f',
    'InfoGeometry/Algebra/UnitriangularBCH3.lean': 'e0591fcb6259254c6a9181ba8558b8b664f6415b89d640f5b285935d66985e94',
    'InfoGeometry/Algebra/Zorn/G2TwoExplicitGenerators.lean': '2dea7e77aa12d2d4f1081687091f52e5cb811d849c4482ab3d5819df47cf402f',
    'InfoGeometry/Algebra/Zorn/G2UnipotentRootSubgroup.lean': '47c0d554445fbffb177bce784bca8e1df0c612969d05da7c33de14c12697c52d',
    'InfoGeometry/Algebra/ZornGaugeEmergence.lean': '1c21604065e2dc6464e48d1bdcf0270ff5d9f2a9479ea76bf8512716a1f4df52',
    'InfoGeometry/Algebra/ZornMatrix.lean': '933d49f91d6be0c6077328b21279effda2241d5908eceda90476ded0bad340a1',
    'InfoGeometry/Algebra/ZornPinorReconstruction.lean': '0418a3d7d0d8ead22337d7408dfde060e4c8733968b04aec428fc50ffa8b79a6',
    'InfoGeometry/Analysis/FiniteDirichletShiftOperatorBridge.lean': '92f11532075934eddc431d4c83bc3604bf4d7e4cbcee40c67b22cd7610e38229',
    'InfoGeometry/Arithmetic/Arxiv230901382RiemannZerosSymmetry.lean': '8713f048a36b23e5e8e68a3b804a5f25ec1871885a98c6682cdb7bd9a51885a6',
    'InfoGeometry/Arithmetic/PrimeMajoranaLocalMode.lean': 'c5bfc22402a0e91609bf7c7aa58de286993dfc206c0e64ef6f71aacb323ea08d',
    'InfoGeometry/Canonical/A2InsideD5RootSubsystem.lean': 'f01e398858426489ede6905d37df3902d6a4c0e2640294bcad398e2d0b43ab77',
    'InfoGeometry/Canonical/A2QutritCartanDecomposition.lean': '41aca252dfd1ae1ff27de8989a81482c9ddeb8fbccefbc88b210735a54ae86fd',
    'InfoGeometry/Canonical/A2QutritTransitionRootBridge.lean': '270451be389f50c71a4eac40fbbbb5fce933a2986b8009ae1605f5d74c5782ad',
    'InfoGeometry/Canonical/Arxiv251107015ModelBundleSeibergWittenPoset.lean': 'c2e6dac1d3259bb6507fa38d17700065ea40ec9aa298a0663bc871c8309e4f37',
    'InfoGeometry/Canonical/CanonicalZornCompositionTriality.lean': '067cdfc45ec5211b443edc11d17580bb16904815f638ef23a97f2c483b4d991c',
    'InfoGeometry/Canonical/CantorCartanTorusLaplaceMellin.lean': '83601a5c41a0f8a64d437d62512fd350ba9ae8ae8967071ef0941545b52a2857',
    'InfoGeometry/Canonical/CantorLocalCl11HopParity.lean': '08923f6ff89c00aaebb4cffb7deb28003c0c4b509a283a7aa05ce3f77a55a960',
    'InfoGeometry/Canonical/ChiralConeOperatorAlgebra.lean': 'f791a9cdbd3a69987b30ff200d0ced3ca13ed5b2c1a3a158a2f7c38456a014c6',
    'InfoGeometry/Canonical/ChiralConeZornCarrier.lean': 'ecd605f764f5cd3b12c3816e56e05826e9a3df011bc936c35b36fed6a163a5db',
    'InfoGeometry/Canonical/ChiralConeZornCarrierTopological.lean': 'b25dada90b9a786037b7b8b15053d9f6b2ce510d295c64fc068d9e067f966fee',
    'InfoGeometry/Canonical/ChiralHodgeZornArchitectureBridge.lean': '93b42474e16eb1a94f62ccb60040caea1f63a3e6f1e46411bf8a99fd89a05f7e',
    'InfoGeometry/Canonical/ChiralLorentzianPlane.lean': '06f8e1d861fee7e642042688c7ab47d5bb4b7532c2714dfc67ccf79917d5faac',
    'InfoGeometry/Canonical/ChiralZornCasimirChannels.lean': 'ecfdb057058c2ba0e0e1a9c2f5f075279cd6e34dd9af908ad539bc34b728f598',
    'InfoGeometry/Canonical/Cl55ProjectiveBoundary.lean': '7ec7c216475d6b84f877bf94cb1594f4f2cc4ad73ff75cbf2f06d42b7a01e6d5',
    'InfoGeometry/Canonical/ClusterMutationIndexBridge.lean': 'b89d3977ca47b07531c344c5d2edb59f24440f0f1bb8feab632789c04e70ecf7',
    'InfoGeometry/Canonical/CubicJordanOsTopCatReadout.lean': '3e25ebdf4b63feacf5fc6b1f19b17972bb77e5d560c0d6633bcf442e0e2d3978',
    'InfoGeometry/Canonical/CubicJordanOsTopologicalReadout.lean': '7ab005c76a341fe728518a91a3ba6f3a1c07c78f362fe24981296fc1310ac6e5',
    'InfoGeometry/Canonical/CuntzCantorBoundaryShift.lean': '649b10846d73b627b8aa881265516aa0855542d551838d916794296e51f8ee46',
    'InfoGeometry/Canonical/DiracKreinMaurerCartanBridge.lean': '4884627b967e98a65e50c4331f91846d305e0dd0705eb82b4b0fc8413f1829e4',
    'InfoGeometry/Canonical/FibonacciParafermionAtoms.lean': '929f68282b6dee0738bbc9adee890e789a57f0339456e4c755109caa0e74ad35',
    'InfoGeometry/Canonical/FilteredTopologicalDirectInverseColimit.lean': '7f023674a0f03fd0dffc507f38237fbcdf0c68791520cbe09b9ee4d9d40725e6',
    'InfoGeometry/Canonical/FiniteFibonacciAnyonBraiding.lean': '61569d9fc009b162a22d73256ae91d3c3455cf980aaaffc2b5d1c18a79dcf6cc',
    'InfoGeometry/Canonical/FiniteFibonacciAnyonRegister.lean': '7468a3ceda4de241d36f73ed81ad1a2b5c64357ed03dbf1a0b33fe57b1fc7211',
    'InfoGeometry/Canonical/FiniteMajoranaBraiding.lean': '82678912f983eb0a89f463a064bcdd7fa02ab4a5b4b90175b462bebeff12ccc4',
    'InfoGeometry/Canonical/FiniteMajoranaProjectiveBraiding.lean': '97e0bb02bef7f1254ccccd8d44b06913686c6d4bc8aad7ac11c1206d08e198f0',
    'InfoGeometry/Canonical/GunaydinGurseyQuarkBasisBridge.lean': '8c25acb812620880be84c2709250f83b7b7425683f211661790197517a99ed7b',
    'InfoGeometry/Canonical/HodgeKreinTriFacet.lean': '9f3e937e0ecf42563646dc45b4977522faf5f0d93e7c2085f167bbcf2afab2c8',
    'InfoGeometry/Canonical/HodgeKreinTriFacetProjectors.lean': '3c11b82e706e72725966bcdc8cbffee612f9e1d15a8e7e0a850937990334926f',
    'InfoGeometry/Canonical/IntegralChiralCliffordOrder.lean': 'bb9d5469788dbb4f00b04225f5e2898910670e623a7a15cd2c7c9a7a19be7b39',
    'InfoGeometry/Canonical/IwasawaKANTriad.lean': 'f02e54119cf4d90b3c4417d575c0e46572a47ce785339624e1372739864f45be',
    'InfoGeometry/Canonical/IwasawaMaurerCartanBdGBridge.lean': '6890be8a137c77d1368d47ea1c9a608a02fffa486041f5a2ba9560a1498bee02',
    'InfoGeometry/Canonical/KANDiracKahlerTriadArchitecture.lean': 'a5c0cbf4c3e32573e40cd72c5d1f24f1e35e46a0bb94c955936cb0a19aa32074',
    'InfoGeometry/Canonical/KANIwasawaSplitPeirceDiracBridge.lean': '9d8405e67a71cdcb435ae84f7c0725fe57e1ed240bb05fc01a915969f4e459d1',
    'InfoGeometry/Canonical/MajoranaEightByEightJW.lean': 'd2c864e7a38a0dc4b94127d96fd7d097f78ce9973c80541c1c9ada5c431659fa',
    'InfoGeometry/Canonical/NonAbelianFusionFRBridge.lean': 'e44f41c90adc90e255b3f9b2e4f3d15bb52d6804fab18d4d2dbf5dff46f410d8',
    'InfoGeometry/Canonical/PACSplit55Cl55CoordinateBridge.lean': '105b5b8b66c4a183dce0fd238ccf4d75aab2ee3cc81dcce269419fa1f4014bdd',
    'InfoGeometry/Canonical/ParaComplexConnectionBridge.lean': 'bbb096fd74efe8f0c340967affbfdeab4c8ba265fe127ee6d7e75a29b73ac2a6',
    'InfoGeometry/Canonical/ParaHyperkahlerHodgeDecompositionBridge.lean': 'd095aa09aabf8ac2210a4718afbc399df64c74f8a06da44b1fa866a035a694ff',
    'InfoGeometry/Canonical/PauliWeylTwistorQuarkColorBridge.lean': '13fd9399df83d7d06cd1fee75348f8bca67a0543cc086a85d729c1b91dda3913',
    'InfoGeometry/Canonical/PhysicalBdGPairingBridge.lean': 'ad127e121e9e724c3e3f35b20692f66e3472649ad2c7dbdfe5ec9cddd3431ae9',
    'InfoGeometry/Canonical/PinModularPeirceBostConnesBridge.lean': 'acfb0b90eb5250d76150e1c0305133af68f0fb6813ddf2686eaec65922e9e9af',
    'InfoGeometry/Canonical/ProjectiveAffineConformalClosure55.lean': '716324f71ecf8846b4d7557ddf602498e6379ac7b2181eb7887d1ce2235bfae6',
    'InfoGeometry/Canonical/Sp4ParaHyperkahlerPresymplecticBridge.lean': '3ab33d1c056ff002ed7ec53893f1869fdf18d5682170a487e5da56ffe35a5f32',
    'InfoGeometry/Canonical/SplitCartanChiralNilpotentBlock.lean': '3bcf578d53364a3a8539624814c786ecf91213545a675fa914fb25f3bf5290a7',
    'InfoGeometry/Canonical/SplitCliffordCantorFock.lean': 'ff5467a4ddfc46f006cc2b01370d6a4566ac6f30ee4f72911b51daa6b787ea07',
    'InfoGeometry/Canonical/SplitOctonionCanonicalThreeForm.lean': '0641c9e0457906f634211aafdc23d4aca028b7db4b3a1615e62f78bc9af69ce5',
    'InfoGeometry/Canonical/SplitOctonionChiralPhaseSpace.lean': '15617c890929b58b7661ba8d9171b442b702b3688f3dd5917947f1595803bfc5',
    'InfoGeometry/Canonical/SplitOctonionCircularChiralClosure.lean': '648a517f5640a488b3192a975ac9d8803ff72ea805cad9046ff88e40bf4540ca',
    'InfoGeometry/Canonical/SplitOctonionClifford33Soldering.lean': '94cf5fb80552aa39c2f982d8caee31fbff627989ced54dc87812b43acf22bc5e',
    'InfoGeometry/Canonical/SplitOctonionColorCycleMultiplicativity.lean': 'c47279883abd9ab23fdec25912be4ff777d1e65f8b8936ccc7e7a93e6790a570',
    'InfoGeometry/Canonical/SplitOctonionColorS3Automorphisms.lean': 'c97028f05ed66a8ef77c1004800b14f4be87155e3b3702bcc4c93e1e8357e396',
    'InfoGeometry/Canonical/SplitOctonionFourPlaneConfiguration.lean': 'b7074a7631e0e0e3d9fa5e2fa82e32f61e3b08f8f44d1dac1e05c964f3002f7e',
    'InfoGeometry/Canonical/SplitOctonionGogberashviliNormBridge.lean': '98a3a6ffb76bc30cbd8e06588a87c02f4aa639f33c1ea93e48840b2068b82fd2',
    'InfoGeometry/Canonical/SplitOctonionParaKahlerNullCone.lean': '9a3dd5d824f96e0e99a756f2b1a6916a22926a005097a8d3f902bddf37394ff7',
    'InfoGeometry/Canonical/SplitOctonionSignalMultiplication.lean': 'aa468753491d030f4be7bedd9464b656fb26fdbe6d87b81eef206b949890bace',
    'InfoGeometry/Canonical/SplitOctonionThreeColorChiralRelations.lean': 'c7dd0311bae34886aac2211541c5eee840e94176fa71e4ee9dc40bb8aeb9a166',
    'InfoGeometry/Canonical/SplitOctonionThreeColorModularCl11.lean': 'a4194b861f34ef0db69225b0a78035984e654360ff4a0cd5ab0474c888c14911',
    'InfoGeometry/Canonical/StandardIntegralSplitOctonionMultiplication.lean': '5d268007133b1a19388263d8a55b66486a66e5ef7b08a6a14e6052fa3b9820df',
    'InfoGeometry/Canonical/TKKJordanPairData.lean': 'b09e8b03910f8e95afa6a3bf6db7c2fc23b646bf70079ae1e64d081a4b312944',
    'InfoGeometry/Canonical/ThreeColorIntegralCliffordEmbedding.lean': 'ddd44bb334889bdab836125846e49410ce94f2d579a0d8a0dd3460f64636dfa4',
    'InfoGeometry/Canonical/ThreeColorIntegralMultiplicationTable.lean': 'c8963a3dc117499718aa3c939cd163c1e3c358ede83f9667f9178fbd1071984a',
    'InfoGeometry/Canonical/ThreeColorOperatorCrossCommutator.lean': '76976ce60e0f810153e35b9211116786995d391b9ff48bebb8dcf3cb064843c0',
    'InfoGeometry/Canonical/ThreeColorOperatorSuperBracketClosure.lean': '4d2ae20a7eafc5994a1e48e2d87a3766b5d1922aa7cd09c92d976cc1846871ad',
    'InfoGeometry/Canonical/ThreeColorOperatorZ3Grading.lean': 'e86f69ffb5d49fdbc8a73991cbb97ce225fe61c1926f0150e4d388aad8ffda6c',
    'InfoGeometry/Canonical/TwistedHeckeKleinBostConnesBridge.lean': '7706f8c641ca5235d8af17bfd4fc03662e3a815b178fcd018bcb72bf3825020e',
    'InfoGeometry/Canonical/TwoSheetThreeColorWeyl.lean': 'fa52f2148d07bfdf1666550f22c5460571e5573dd585d2466e1e6bb42ef14808',
    'InfoGeometry/Canonical/UHFBoundaryExactSequence.lean': '13fd6e5a3c6a374c79cfe7129aac84a9de401d5f82d5ef3c4f7ba005542c6fa0',
    'InfoGeometry/Canonical/UHFInductiveColimitBoundary.lean': '58f4197543ae6410a338123256d1eed456811da127ec557593c530e2e7bd1d6d',
    'InfoGeometry/Canonical/UHFInductiveColimitBoundaryInverseLimit.lean': '851efb0b76a6b4625fd842cacc8d401f234da1853c9ec763f274a11587552727',
    'InfoGeometry/Canonical/UHFInductiveColimitBoundaryTopology.lean': '20fef71d41e862a046f2f7605b5b238836ebf5be22909a4689773b0c283b6146',
    'InfoGeometry/Canonical/UnifiedMatrixQuantumGeometryFinite.lean': '6f6855b76ecb5ca9ca7d1e9cc8788d5361d49aa74809db04c7a499603569fecd',
    'InfoGeometry/Canonical/ZornAssociatorKreinBridge.lean': '97cdda3953447b0aa2d6798fdb50aaccea9af9ca28b0c7af38c9be42fc7d756f',
    'InfoGeometry/Canonical/ZornBdGDerivationBridge.lean': '9cfe4df5b5e39480aa00a9d87831c9b6ef0075241b03dd874bb5fc5408d53b56',
    'InfoGeometry/Canonical/ZornDiracKahlerSU3Bridge.lean': '33fcfab953752cddc6996d7ce9037d3b1cf77806af96c2f845ad7299059da7ec',
    'InfoGeometry/Canonical/ZornQuaternionPeirceCAR.lean': '8d0ce077727087d2a5d28f8bd2e585fd477350e05dd43d52bf83429f32d904df',
    'InfoGeometry/Canonical/ZornRealRegularMultiplicationSpectralBridge.lean': '8a5f7fda56ab21dd32eaf306d4c37a146aeab30e75ef94dee27571222bf73d36',
    'InfoGeometry/Canonical/ZornSplitOctonionFin8Bridge.lean': '48c782005287c11cdb4653896477ed95d09c4b01630783f8ac63f84cc9b5f64e',
    'InfoGeometry/Canonical/ZornVectorMatrixExplicit.lean': 'f5dd3c0246b8975de76f676cb8b257f93af236a873916e2e1cf14ce96c21905d',
    'InfoGeometry/Canonical/ZornVectorMatrixIsomorphism.lean': '93da1b5cc4089b8b0a49425ba6177cbd052ec4a603fba31e9f64fa33c4c2e542',
    'InfoGeometry/Canonical/ZornVectorMatrixRationalEquiv.lean': '25289f0e39c885bc87212a52dbf996d29e656c6d71d28ac3a3483b296c96eed4',
    'InfoGeometry/Canonical/ZornVectorMatrixWeylBasisBridge.lean': '7acd11b06f813b9eefae503039a6b0991128a0d06fac59011890201cefc6854e',
    'InfoGeometry/Canonical/ZornWeylOperatorFockBridge.lean': '80013d17f6a2e8b721b6974577fdecfb686d5dc8603e37e8691721683bad29e2',
    'InfoGeometry/Causal/FiniteDependencySchedule.lean': '99f53bb0b3799116bb1e20e96787a561bb33f32d8c695eda0434945e32e25908',
    'InfoGeometry/Clifford/Arxiv160309063SplitAlgebra.lean': '5ec436cf1bec00622d1efa588c330750b63a42e8dfa5df01d09293bbd2972e96',
    'InfoGeometry/Clifford/ChiralGrandCanonicalLoxodromicRotor.lean': 'c9dd28b54ef633b92e1c2c73702861c6f78d9a58e542589d1111ed2384820feb',
    'InfoGeometry/Clifford/ChiralLightconeProjectorAlgebra.lean': '9d575f25d9aa433dc7d942281bd2e67798039eec1b4d011fa83db85bf4c963d0',
    'InfoGeometry/Clifford/Cl11CoordinateAlgebra.lean': '4652f85551fb671e5d380e5178acd66266aaf57f779280e6525f0b6d2bf59ba5',
    'InfoGeometry/Clifford/Cl11KleinTwist.lean': 'a4a862c2d40da071054845b7932c647bf3401286a5330db7a30c0262ca47e5a5',
    'InfoGeometry/Clifford/Cl11ProjectiveMobiusBridge.lean': '518d7b6c0e425de1fe1a31fc3c28bcbc0d2df172103e95d23b7503981ccddad9',
    'InfoGeometry/Clifford/Cl4ComplexMatrixPeriodicity.lean': 'b8035cd1bd941485da393c3771e8196da529db0b709bb3aeda761e9ec2c76d07',
    'InfoGeometry/Clifford/Cl55WittOrthogonalReflections.lean': '479f967be466d21d77a047754d801fccc20f3546f5dc7776aaac4bfc51d8ccae',
    'InfoGeometry/Clifford/Cl55WittPinAction.lean': '89a818dfab92a3ad6d800a193f377a9d41b842a7088f167df4ca2770d25aaf96',
    'InfoGeometry/Clifford/Cl55WittPinAlgebraLemmas.lean': '08ab257814808da4c2b62dec25a8288ceec53e6a1a5b1335b535ff639fb937b9',
    'InfoGeometry/Clifford/Cl55WittPinReflections.lean': 'f2ef150de75ec95e707947a16c23b7448fe4a08f7450d69e0339cc73314d0c12',
    'InfoGeometry/Clifford/Clifford55.lean': '5b48356bb6ec82699c15865b40fdb4a00b36e43bcd8dcc941cf966c202444aa2',
    'InfoGeometry/Clifford/CrawfordDiracBispinorDensities.lean': '08ec93b4da3144a427c559266c2ce8cd23d1fce97d782f396fa5ef5fefc7410d',
    'InfoGeometry/Clifford/FreedCliffordSuspension.lean': '9a9c76a649ce9b8b7b2ae36a4f5acb67100d3b5906c5937e5f5f1f67164701bc',
    'InfoGeometry/Clifford/GradedGraceContraction.lean': '59dbeb57e99b30f04b483a8649646271999c5c85fb06f7ffd3579c0d4169fcf1',
    'InfoGeometry/Clifford/KoszulFoundation.lean': '7972e7d38994fc208a34f8335b9f1a7396806c408d4d3ea28d400d2a85a17086',
    'InfoGeometry/Clifford/LoxodromicRotorWeylDecomposition.lean': '2909c21f9011a0ae749276a312793e6c38ec2f0fbb3830c94a3907415cddc1cb',
    'InfoGeometry/Clifford/QuaternionPauliRealForm.lean': '895766be383bbc920a9bec1772d790ef1962d7629d3c34bdfc37825af80a03ab',
    'InfoGeometry/Clifford/STAOperators.lean': '6311329de1f680de235236a881b5faa4561fad3b8b326ee808dfc22bd1dc6c50',
    'InfoGeometry/Clifford/SplitAtomDoubling/Basic.lean': 'd6ca30c2f417f824d5804ca75aa096f2ab9dbf018aa9de9ca032e2082ae68cb8',
    'InfoGeometry/Clifford/SplitBiquaternion.lean': '7e72954fbe028c82c4da4f15c1f96d362cbb7c58fd54510779f02b9bc83dd83c',
    'InfoGeometry/Clifford/SplitBiquaternionExponential.lean': '97895761b7c64e40dcdc9ee1483bc9b9027f18df6340a5b6602bf5d9e17819be',
    'InfoGeometry/Clifford/SplitOctonionChiralMatrixProduct.lean': 'a60fb5bc25ee8a4095c40d0b339954668f28ce25d3f4bcce84f90c7217b321e2',
    'InfoGeometry/Clifford/SplitOctonionChiralMatrixReadout.lean': 'aab0311220e6a5da9c68ed2891475c10e8f22a2bfe0b3b8a2bbe89ad8ba5377a',
    'InfoGeometry/Clifford/SplitOctonionChiralOperatorMatrix.lean': '5e9d9334cb9263a1e0b8b32e85407e746d28826013e00672c512c1aef2c2ea17',
    'InfoGeometry/Clifford/SplitQuaternion.lean': '937aae3b05e1696f7a5b8240372a3bcb51a3fb5aa25648951065446a87f16b8f',
    'InfoGeometry/Clifford/SplitRealNullTetrad.lean': '78928ad42bcf734d08b7d9efbc13430c1b94605a413812a896743c4e954de43d',
    'InfoGeometry/Clifford/WeylMoyalSuperGrassmannian.lean': '5096a1acf96e0e9fb582aeae60e9a4128b92e6fbbe697134ecb1ece63f97340a',
    'InfoGeometry/Core/JordanMultiplicationClosure.lean': 'd729b20c14e16a6c3aea3d35428bdd2d1a4c172a667e5038803ed36ad41cf797',
    'InfoGeometry/Core/OperatorCliffordDouble.lean': 'c3e3701098771926b96b863e293c879ae7dd10b8c846acf9b5895726ca0f5cd4',
    'InfoGeometry/Dynamics/EntropicTokenDynamics.lean': 'a64939a19588f336314c1a58c6b11818eea28c1e1d746a97daae6109be946792',
    'InfoGeometry/Exceptional/CompositionTriality.lean': '22dc48a3472502699e40628eb153c68514609bc1813d44c34c3ce812005c6b36',
    'InfoGeometry/Exceptional/FiniteJ3ZornCarrier.lean': 'd7af91e1b7a7aa7bab622b995256af7a2e5cfa4d4ddc40507133a412013df208',
    'InfoGeometry/Exceptional/Freudenthal.lean': '9fc7ce8686574f04829706082e41baca06a51d35c10177ad61dbd933851ef0a9',
    'InfoGeometry/Exceptional/FreudenthalChargeLinear.lean': '6d33dd793cea3270449bba8724d68d93d0680627e5bf340a8403666001169e7d',
    'InfoGeometry/Exceptional/GenericGradedJacobiClosure.lean': '375c96f6219b998b6c6ce4876f1f5855de7cd73fb3178b3519c7d41a15489fc7',
    'InfoGeometry/Exceptional/SplitOctonionZornReal.lean': '5a129290ad581e4034e16e69f841ba5b9efefbe6430d83b0f3c6f946afa44f33',
    'InfoGeometry/Exceptional/ZornMatrixRealCanonicalBridge.lean': '3cba339ed1cc68529dd4a263009326992983d4a177d0371a9ca53992317ef101',
    'InfoGeometry/Foundations/AxiomaticDependencyGraph.lean': 'f0ed3cbb243320768bc3fc0332c2212ac79289cc8aff50aac1d5e8fe53e6d6d8',
    'InfoGeometry/Geometry/EntanglementGeometry.lean': 'e5b2708eeea681451ad72091724002a0c4fbfdf4b55b5b6501d6527cee3f4423',
    'InfoGeometry/Geometry/NewmanPenroseNullTetrad.lean': '299207102fc219200491596ba1b207582c99037c66785bff4b6d9aacbfba5e1a',
    'InfoGeometry/Graph/CategoricalCharacterDistance.lean': 'cb622956522c2ab788602934671741ceaec18b8e163e0472ce1199e20e78e880',
    'InfoGeometry/Graph/DarwinCommitTaxonomy.lean': '10b691f3c793016e19e1fc5ed5e222f7fbc20757e88e588ddcdf7b559709787a',
    'InfoGeometry/HiggsFrameDraggingCyclotomicSupercolorPoset.lean': 'bdbd6315a96458da340c49174e61ba437b2f19cf4b0a8af63b47f760dc01b09d',
    'InfoGeometry/HodgeCohomology/KreinHodgeDirac.lean': '49954f34b3508898eb1cba417c2c72d33e7d7a72e99e2bf5fbc30918a6e47899',
    'InfoGeometry/Incidence/BinaryProjectiveGeometry.lean': 'c652a8b2a2c1d455d1e96f53a8e5d3d21bc2e80b97233767314e14fbfea54bed',
    'InfoGeometry/Krein/DoubledKreinCPTCommutant.lean': 'c06dd1aba4f02bdb86c3338bbfbbccda73f130a96ff5b265bdc855f54b66a094',
    'InfoGeometry/Krein/LaggedCoincidenceDiracOperator.lean': 'e3ccfc0264691c09afa9a6bc71416bc03824521813174ddef82733a786c99cef',
    'InfoGeometry/Krein/LaggedCoincidencePolarModularBridge.lean': '350ff9dd97e9550bff643ff3090023aa38a086b44d87f0d1202249ba3d888ac3',
    'InfoGeometry/Krein/TomitaMatrixAtom.lean': 'd3c5244603717fc3f5293f9842526f478af7f7fb3766201234c01717b050aa33',
    'InfoGeometry/LLM/SphericalVMFExponentialFamily.lean': '8c40d2dd3f7fdc2df716fab228129d3402bea64f6f8a19d3f372940b076fc0a2',
    'InfoGeometry/LatticeGauge/FinitePlaquette.lean': '5873941779ae049c0718a56cb120801fdd29b50dd8448248825195b7d0ee4141',
    'InfoGeometry/Lie/Pin55NondegenerateKreinBridge.lean': 'c01ac0e4c89bef5ba278251f3f919b727ee992943411d873a4f39982a5d698e6',
    'InfoGeometry/Modular/ModularSurprisalDerivationBridge.lean': '4c04642c2b70b00581f15c3d94edaf810c31aa816fbc6ba89e5be71e3e3ccfd6',
    'InfoGeometry/Modular/NoncommutativeRadonNikodymDLog.lean': 'cb9be306108a4aeb391392da536cf904a9da966aab6ce8bfe51956d06f8ea7ff',
    'InfoGeometry/MultiChannelChiralBlockAnomalyGapPoset.lean': 'cba5a40162c86ffb20ac8c722e420768d4022b5a5db65e78534c27159ede33c8',
    'InfoGeometry/NilpotentPairingAnomalyToChiralBlockGapPoset.lean': '9bd826aca07ca9fb84cc5b3797e59d7a024cbe1aa538d5201cdc3b0a5a636122',
    'InfoGeometry/Nuclear/GradedBathCommutant.lean': '10e32d39f413e765cc8b945a5d79412ba7e314a906d8893c2c3fc755805ba8e6',
    'InfoGeometry/OperatorAlgebra/ClosureInvolution.lean': 'cd8ad73b9dc149d206ff107ccdc2c94420d291080db741bbad9fc31a7b7c56ed',
    'InfoGeometry/OperatorAlgebra/FiniteParitySupertrace.lean': '977f298e4c64f938229639c030482d2e72547fff0f0af2419ef2d667a26dff66',
    'InfoGeometry/OperatorAlgebra/FiveGradeClosureSymmetry.lean': '523967044ca76650fddcd3cb82a2741790e153908379e9723338e95d3e349180',
    'InfoGeometry/OperatorAlgebra/G2TwoAutomorphismTheorem.lean': '0b2ad611a5cae5a84714c62d74fc1f5f8b1e2beff07ecb31f40759cb7321c6b7',
    'InfoGeometry/OperatorAlgebra/IntrinsicGradedAdjoint.lean': 'aba714056c64ea3db35f8b37b90a48f5141d4589777db3f75f7976a9a8f6a82a',
    'InfoGeometry/OperatorAlgebra/PeirceSpine/RealBdGKreinChiralIdealTwoSheetBridge.lean': 'c94e29d6406cca9c6a5f108f589b98a315af99f5502874ca5132749f668b00b6',
    'InfoGeometry/OperatorAlgebra/PeirceSuperoperators/MixedActions.lean': 'fb7eef446b27ff4b1370b8ae49d9a8a31c85f2b7484366dde567d26c43977eea',
    'InfoGeometry/OperatorAlgebra/PeirceSuperoperators/SquareZeroPair.lean': '5468bc4fef31692d19b4316f55afa1b7b22f981b846766b2b8a1899fdea61b7d',
    'InfoGeometry/OperatorAlgebra/SplitOctonionMultiplication.lean': '1175596c64ea944725c0a4f5db31175534edbd3ed8dc352eb3c90c65cb62adc6',
    'InfoGeometry/OperatorAlgebra/SquareZeroModeActions.lean': '0e49b042a78d4829c44dce6c44a9325a899a18c43e4b9a24048f1fa18cd04061',
    'InfoGeometry/OperatorAlgebra/WeightedPermutationHolonomy.lean': '52bbf73db89ebeba4209133e57471f85cb603b68b2f3f5f222028a6f0bb4614e',
    'InfoGeometry/Physics/BdGChiralBlockMatrix.lean': '96de48ae400318477ee9d5acc88ff3416a06c20410fe93655b5b554ac326ab1a',
    'InfoGeometry/Physics/CPTAtom.lean': '400aeee865aad49098f3a482cf2e6771cf8ce8a10b27d4ab6c2db737960d5e94',
    'InfoGeometry/Physics/ChevalleyDyadIsomorphism.lean': '568b213da581ced51ae647f2e831165ebe5592f413163b9d1377823157a6b3ed',
    'InfoGeometry/Physics/ChevalleySpinorIdeal.lean': '427575c2ac410947939d8ff06055fd4e7a6c7e903a401dbbe29007a288f5d043',
    'InfoGeometry/Physics/ChiralCausalCone.lean': 'acda1cd32e079a7283955ca25bb06c622aff254b05a270ba91a027c37c58e986',
    'InfoGeometry/Physics/ChiralSUSYBlockFactorization.lean': '3a10907913a0e91c2a176042b208137d5a231fb584bbb3f888ecd225300e9ffc',
    'InfoGeometry/Physics/CuntzTomitaCARPristineCapstone.lean': '2a668c8ba65caa99b3789a909d5514a92a733ad5ca23645e77d748ce4e9be485',
    'InfoGeometry/Physics/CuntzTransitionGramBridge.lean': '28a7fb2d90ebce4817814551c7bb8d822f0c44bd28336e9ec96415e536409bbc',
    'InfoGeometry/Physics/MD014TriSpinZ3Projectors.lean': 'bfb40bd2ed22580d48762b77b283e8c257206ed53ec9c48effa0bceb044896a2',
    'InfoGeometry/Physics/NCG/NoncommutativeChiralZornAlgebra.lean': 'c06eb8a3a1567bdf44d852632649707c5b21f7bd59befb370c20ebc037ae7801',
    'InfoGeometry/Physics/NoncommutativeZornBdGDerivations.lean': '11c84fc2a7faeb1867460c7f45f026e3839f8fce0685c92f2d69a300afb7cb91',
    'InfoGeometry/Physics/NuclearTwoModeCARFiveGrade.lean': 'e12b62b6b83e42e7ca52a5a0c1ad5ccad3809898144721f9a10affca9d0c6db3',
    'InfoGeometry/Physics/SolderingSpinConnectionBogoliubov.lean': 'c8daae0bed8c27b35ac33b0b10ff31e397e1975432640eb29b740cb80f1edcd4',
    'InfoGeometry/Physics/SplitCliffordAlgebras.lean': '5538006af3b0be7c17b144558b67778cf3f6381e1ea1624fe77cb1a38d918c0a',
    'InfoGeometry/Physics/SplitOctonionBraidSU3.lean': '4e0bf1e5b7c729a70d285e973b983ae56432bb47244ec303a810c5c281f56dea',
    'InfoGeometry/Physics/Thermodynamics/ChiralChemicalPotentialDeformation.lean': '3ced6022cbd4dd7cd72fddb901e7c019162bd632eb5658066a593f19656f0527',
    'InfoGeometry/Physics/ZornMatrixSU3/Vector3.lean': '37d6bfdf9dabafa9856ec0d1373dc4b2c0a3073c54805b2c53e985bbe7fa61e3',
    'InfoGeometry/Physics/ZornMatrixSU3/ZornMatrixCore.lean': '8501102473ee9bdf33d9aab9d5454716577839d3363706565b272d007f753cb3',
    'InfoGeometry/Physics/ZornScalingFlow.lean': 'af17cf211169649b1da9f9bcd5236d5ff73d8a322912e0f37bedf7ef9ef26351',
    'InfoGeometry/Projective/PuncturedAffineLogDifferential.lean': 'ffd3d876f44c84758903dbd56e485f61fec8da8c02f44e1b2f3335c107617e37',
    'InfoGeometry/Projective/SplitQuaternionMatrix.lean': 'fc6f8954ec061f9b8df24e012933202a4d4c06a0ad7a92126be6a8fc492e80dc',
    'InfoGeometry/Projective/SplitQuaternionRankOneKreinProjective.lean': '99137c453ab207f1d8d7c0d630f285c81a4ad5f307d627ee12fa540a5d846c74',
    'InfoGeometry/Quantum/EvenTranslationOperators.lean': 'c9c4be7ce8a77a5656667c27a1c830b6c593b2813995886302795b1f598df4b0',
    'InfoGeometry/Quantum/MajoranaPfaffianNaturalClosure.lean': '515dcd388b4d1264084cb91fe0b858a092dc5114532db6b529c8b31034acb4fa',
    'InfoGeometry/Quantum/NeutralKreinMajoranaFrame.lean': 'd9fec90bd334a14a8171bef6534ae0137722dc1fe8ae78990eaa843317361873',
    'InfoGeometry/Quantum/OperatorWeylHolonomy.lean': 'c1128ffc69aef80192d1bd81d2d18aef43189ad33778534bf7353525b4079b07',
    'InfoGeometry/QuantumAlgebra/ThreePlaneChiralCarrier.lean': '577309c979c57ae7e8a022393d7a60ab2a310db21a46f2fe318709da0809f8c9',
    'InfoGeometry/QuantumPhysics/ParafermionicFourVector.lean': '0381cc8b82a2af719b1ba34ef9a25c560ae1a0c593f524a24fbf7f17e765bc2f',
    'InfoGeometry/Riemannian/CartanMetric.lean': '686209ecd82bab4be3e5f7e4439bf0a3d729e17655ccc860620e9566e336fbbc',
    'InfoGeometry/RootSystem/D4DualLattice.lean': '71546fd1e1af2585c1eb193038763cca2b34bff4506e4f73006d90bee286eb9a',
    'InfoGeometry/RootSystem/D4DynkinOuterReflectionCandidate.lean': 'f01e3a3f59aac8eeb57bf94808c3ed9a5664f6b3b0627b509d6b043b25274819',
    'InfoGeometry/RootSystem/D4RootLattice.lean': 'c5a9e34b4e112bb7c13c3fffda1c574b25c45ecbc0a1ebc69f38f5acd5a10d3b',
    'InfoGeometry/RootSystem/D4WeylGroup.lean': '51d107329f0493445de333d377c5df36ad2a43eaf47a82ea686cd00c6b487a42',
    'InfoGeometry/RootSystem/G2CoxeterPlaneProjection.lean': 'bfebf048c31460870c0af9bc97885cd68e2b0f08bd2f4de266b6718840a4644d',
    'InfoGeometry/SuperGrassmannian/CartanTrialityZornProduct.lean': '6a5a0fe6b8db4e718a132cdbe2f7c6ff37295c4927cc512d4491c8ac23b5d371',
    'InfoGeometry/SuperGrassmannian/RealSuperGrassmannianModule.lean': 'dc2504631098bb111ce89f37e971e71783fddaa96bf6d87f9cd6b09341e8d671',
    'InfoGeometry/Superalgebra/KahlerDiracWeitzenbockSynthesis.lean': '9b10859ab6f820126098efa55b216c5ca3be4a6712e24355d9426bbafa400c0a',
    'InfoGeometry/Superalgebra/MaurerCartanAssociatorAnomalySuperGrassmannian.lean': '900856de818d743dcb66a885c15dd5040b682965834e9a291692e88a734be231',
    'InfoGeometry/Superalgebra/PeirceDeWittZornQuantization.lean': '9c0116a0a6edfee97c207b727937df1c463359af89dfe434231e9afe24ec84e9',
    'InfoGeometry/Synthesis/SixArchitecturalCorrectionsSynthesis.lean': 'be88ac5386e91871dda8ad84e2af5a13682b5a243667ff9259a58d3256a5628a',
    'InfoGeometry/Topology/ChiralDirectedGraphHomotopy.lean': '37425ea754eec57f8434344cea25e2c1b893a2903516f53b0ab06dfeae0637fa',
    'InfoGeometry/Topology/ChiralLorentzianPlaneTopological.lean': '0f0a224cdbff9c4dcdb2b082bdf129426a2f4f6922f14608c346994bbfdc67cb',
    'InfoGeometry/Topology/SymbolicLatentSpace.lean': '183a85447135eb7064d4dbeb5f5704665695a83fff9fa28b6c938c58b74cb299',
    'InfoGeometry/Topology/WittenJonesChernSimonsKnots.lean': '162e94795f77f833c66f6ae5569ef8ce94e57dee29d7607fc82fa6c626579f87',
    'InfoGeometry/Volume/OrientedPfaffian.lean': 'a2c477b9bfe74745b97e5d83844c2c5b86b0ac5ca7517bf7d9198dea7ab08486',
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
        if source["derived_build_plan"] == INFOGEOMETRY_BUILD_PLAN:
            expected_inventory = INFOGEOMETRY_INVENTORY
            expected_sources = INFOGEOMETRY_PILOT_SOURCES
        else:
            require(source["derived_build_plan"] == INFOGEOMETRY_EXPANSION_BUILD_PLAN, "unknown InfoGeometry build plan")
            expected_inventory = INFOGEOMETRY_EXPANSION_INVENTORY
            expected_sources = INFOGEOMETRY_EXPANSION_SOURCES
        require(
            source["revision"] == INFOGEOMETRY_REVISION
            and source["license"] == INFOGEOMETRY_GRANT
            and source["notice_sha256"] == INFOGEOMETRY_NOTICE
            and source["source_manifest"] == INFOGEOMETRY_SOURCE_MANIFEST
            and source["source_inventory"] == expected_inventory
            and source["citation"] == INFOGEOMETRY_CITATION
            and source["original_configuration"] == INFOGEOMETRY_ORIGINAL_CONFIG
            and file["upstream_path"] == "lean/" + path
            and INFOGEOMETRY_SCOPE.fullmatch(file["upstream_path"])
            and expected_sources.get(path) == file["sha256"]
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
