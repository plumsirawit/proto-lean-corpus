"""Original-proof offer reconstructed from previously committed private inputs.

The producer never learns the selected handles. Every row stays quarantined
until the consumer applies its pinned subset and independent admission checks.
"""

from pathlib import Path
import re

import pyarrow as pa
import pyarrow.parquet as pq

from ..common import digest, file_hash, write_json
from . import dense, evidence, fixture, intake, library, rights, source_review
from .logic import require

USE = "proof_supervision"
SPLIT = "zahedi-screen-2-subset-v1"


# Only nonempty consumer selections with a pinned scope and release grant.
_MATHLIB_BATCHES = frozenset(
    f"e-screen-{tag}-20261221-01"
    for tag in (
        "fields",
        "domainfinite",
        "domainlinear",
        "domainfunctions",
        "domaincollections",
        "domainorders",
        "widetopology",
        "widecardinality",
        "wideproducts",
        "wideordered",
        "widerings",
        "wideorder0",
        "wideorder1",
        "wideorder2",
        "extscalars",
        "extstructures",
        "extlattice",
        "nestpilot",
        "nestb",
        "mida",
        "midb",
        "frontorder0",
        "horizlane1",
        "parnumbers0",
        "parrings1",
        "parlinear0",
        "parlinear1",
    )
)
_JAMES_BATCHES = frozenset(
    f"e-screen-{tag}-20261222-01"
    for tag in (
        "jamesbhpt", "jameserdosposa", "jamespivotgray",
        "jamesexpbhpt", "jamesexperdosposa", "jamesexppivotgray",
        "bhptscalebhpt",
        "jamesvolumebhpt", "jamesvolumeerdosposa", "jamesvolumepivotgray",
        "nestedjamesbhpt", "nestedjameserdosposa", "nestedjamespivotgray",
        "nested2jamesbhpt", "nested2jameserdosposa", "nested2jamespivotgray",
    )
)
_TAUTOLOGY_BATCH = "e-screen-tautology-20261222-01"
_TAUTOLOGY_BATCHES = frozenset({
    _TAUTOLOGY_BATCH, "e-screen-tautexp-20261222-01",
    "e-screen-tautvolume-20261222-01",
    "e-screen-tautfinal-20261222-01", "e-screen-nestedtaut-20261222-01",
    "e-screen-nested2taut-20261222-01",
})
_ECON_BATCH = "e-screen-mathecon-20261222-01"
_ECON_VOLUME_BATCH = "e-screen-mateconvolume-20261222-01"
_ECON_NESTED_BATCH = "e-screen-nestedmathecon-20261222-01"
_ECON_BATCHES = frozenset({
    _ECON_BATCH, _ECON_VOLUME_BATCH, _ECON_NESTED_BATCH,
    "e-screen-nested2mathecon-20261222-01",
})
_ECON_DEPENDENCIES = "e9af9ad929094423ddc93fc00ab0e764ceb9cce6e95e5bacd2213ffb3587a3ff"
_ECON_ENVIRONMENT = "4ce6a6d7e4253567fa038cac86f93e9536ec4021e6619f62adc6172414b16362"
_ECON_VOLUME_ENVIRONMENT = "d9c1469511c106ae8a5e5efbeeb2cb04d27c649585e1652d1f1326082782f7bb"

# Exact reviewed corpus scopes, including source-specific notices and compiler
# dependency lineage. These are consumer-screened candidates, not an unrestricted
# grant for the repositories.
_EXTERNAL_APACHE_REVIEWS = {
    "e-screen-infogeometryexpansion0-20261222-01": (
        "e174e08230a3dcf90d5fa0265b7aee228e7d9c6b1f571d61f7745dd1f7db524c",
        source_review.INFOGEOMETRY_ORIGIN, source_review.INFOGEOMETRY_REVISION,
        source_review.INFOGEOMETRY_GRANT, source_review.INFOGEOMETRY_SCOPE,
    ),
    "e-screen-infogeometryexpansion1-20261222-01": (
        "7e741bccfbd2d265bba43bba1a2c3aff0bbd93b73062f2f4260d0b7cdc8df606",
        source_review.INFOGEOMETRY_ORIGIN, source_review.INFOGEOMETRY_REVISION,
        source_review.INFOGEOMETRY_GRANT, source_review.INFOGEOMETRY_SCOPE,
    ),
    "e-screen-infogeometryexpansion2-20261222-01": (
        "e3695aa5fbb970e14ab578bbe57cbf0c6ef94867c5ee07d279b9ce001b4a6f11",
        source_review.INFOGEOMETRY_ORIGIN, source_review.INFOGEOMETRY_REVISION,
        source_review.INFOGEOMETRY_GRANT, source_review.INFOGEOMETRY_SCOPE,
    ),
    "e-screen-infogeometryexpansion3-20261222-01": (
        "15ef2b9b61434654d33c8efe291299579b03b51569ee89b1b949d8597a6f5a6f",
        source_review.INFOGEOMETRY_ORIGIN, source_review.INFOGEOMETRY_REVISION,
        source_review.INFOGEOMETRY_GRANT, source_review.INFOGEOMETRY_SCOPE,
    ),
    "e-screen-classfieldmemoryrecovery-20261222-01": (
        "c51585c0e946bb3f08de4d633a235d8e7339ba7eb791071a074515aa47b957fc",
        "n-yamaguchi-0729/ClassFieldTheory",
        "dd6dad148c10d51f94b4d1972d89a4fcaff89314",
        "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
        r"Nyll(?:/[A-Za-z0-9_]+)*\.lean",
    ),
    "e-screen-differentialadditional-20261222-01": (
        "77fa809c5b629667d364230946243d4f498b8936fe214ab0a69de692aabbab3c",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-infogeometrypilot-20261222-01": (
        "8841090c17db04bddeb6bd5690e5c9f710e11e391605459a4be9610d99e4641e",
        source_review.INFOGEOMETRY_ORIGIN,
        source_review.INFOGEOMETRY_REVISION,
        source_review.INFOGEOMETRY_GRANT,
        source_review.INFOGEOMETRY_SCOPE,
    ),
    "e-screen-geometrymemoryrecovery-20261222-01": (
        "5c52c58c7a013ddcce51dd816f5154d1891734f37a95e3a1f6c8de702cc9e20f",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-differentialfinalbreadth0-20261222-01": (
        "7694dfbedab11ebe9820648e6aa70c165fd5b10fd0a54c59239aa9c66ca93379",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-differentialfinalbreadth1-20261222-01": (
        "c322a135ca62fd200b1ac1feedad14739d8745e1b3523583b01dca9ef1224449",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-differentialfinalbreadth2-20261222-01": (
        "2d0fa8bc7a8d0d564a1b83ee19d8b9826899f0871fd840db51a4c4d407b4cd0b",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-classfieldrecovery-20261222-01": (
        "b361b3961c7034236f18695fbe727b8763a34b641b58ce1294840e10a9c96114",
        "n-yamaguchi-0729/ClassFieldTheory",
        "dd6dad148c10d51f94b4d1972d89a4fcaff89314",
        "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
        r"Nyll(?:/[A-Za-z0-9_]+)*\.lean",
    ),
    "e-screen-alphacentauripilot-20261222-01": (
        "a4395f8076ecc82cad78ebc258ba69109d9ac0d961014c65d1e831432f42b76d",
        source_review.ALPHACENTAURI_ORIGIN,
        source_review.ALPHACENTAURI_REVISION,
        source_review.ALPHACENTAURI_GRANT,
        source_review.ALPHACENTAURI_SCOPE,
    ),
    "e-screen-foundationexpansion-20261222-01": (
        "aed18affee1842d9c4753788f80927eb856450c1916c5a19736a3ad0560ea09b",
        source_review.FOUNDATION_ORIGIN,
        source_review.FOUNDATION_REVISION,
        source_review.FOUNDATION_GRANT,
        source_review.FOUNDATION_SCOPE,
    ),
    "e-screen-foundationpilot-20261222-01": (
        "652066371bf27d712f28032462ef431bd85264464720d671a5a5597dfce770dd",
        source_review.FOUNDATION_ORIGIN,
        source_review.FOUNDATION_REVISION,
        source_review.FOUNDATION_GRANT,
        source_review.FOUNDATION_SCOPE,
    ),
    "e-screen-differentialbreadth-20261222-01": (
        "6101a30415ba27d141c62a620de874cac9ca8234ae9d0a380ce7e81fc1c2f035",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-infinitaryyesmeta-20261222-01": (
        "fef6aa2ad52b46e00d1f14501ebb85c3f9200704d61754b6fa294de80d7c9363",
        source_review.INFINITARY_ORIGIN,
        source_review.INFINITARY_REVISION,
        source_review.INFINITARY_GRANT,
        source_review.INFINITARY_SCOPE,
    ),
    "e-screen-yesmetavolume-20261222-01": (
        "8a6632ff001d61c16b8fcedb32e3da5d3e5d4f5101c8a0f50c6bad9faa9de7d1",
        source_review.YESMETA_ORIGIN,
        source_review.YESMETA_REVISION,
        source_review.YESMETA_GRANT,
        source_review.YESMETA_SCOPE,
    ),
    "e-screen-infinitarynative-20261222-01": (
        "91bb0b41aa4c2d9654895fea68e2735aed6dd0832d4c685cb2c92f44867938d0",
        source_review.INFINITARY_ORIGIN,
        source_review.INFINITARY_REVISION,
        source_review.INFINITARY_GRANT,
        source_review.INFINITARY_SCOPE,
    ),
    "e-screen-yesmetapilot-20261222-01": (
        "85242640a6283676da48f40d6a051591c04444e37f25a23c57d6ecbba8fd428a",
        source_review.YESMETA_ORIGIN,
        source_review.YESMETA_REVISION,
        source_review.YESMETA_GRANT,
        source_review.YESMETA_SCOPE,
    ),
    "e-screen-classfieldvolume-20261222-01": (
        "45cbddd550b2fee6caa802d72f6d3621eeeb1c6f684a6aa51df97968c1c62776",
        "n-yamaguchi-0729/ClassFieldTheory",
        "dd6dad148c10d51f94b4d1972d89a4fcaff89314",
        "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
        r"Nyll(?:/[A-Za-z0-9_]+)*\.lean",
    ),
    "e-screen-differentialvolume-20261222-01": (
        "706a904ddda7b6a9d93a823a2c0b8a1987b454d8f48aab6612e016bc6377e1de",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-privaterecovergeometrynative-20261222-01": (
        "57c02a5fd735d7ba624587ba2c37f955cab600d9e833125ab045d928fa3e8ec2",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-privaterecovergeometryscale-20261222-01": (
        "a1295d397f0459825fc4db316ff7ed5f001795b912505029131215ca72ae212b",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-privaterecovergeometryvolume-20261222-01": (
        "b7311b2f03de6bd42147ab6e42fe678ddf6d93120c3938ea045fa3d847f3e1d2",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-mathfinvolume-20261222-01": (
        "79533404b447cbaf116dcd30f3d9b304b0731125c67fe3a1330a97228efb7b33",
        "formal-applied-math/mathfinlib",
        "93491b7b6d0d2c5f4996d8c6b03c188d418cccfc",
        "1b0a8b5c5ffab53b86ee05ce1d3c09ae61bdc50549ceb28766c1d71abee14af8",
        r"MathFinLib(?:/[A-Za-z0-9_]+)*\.lean",
    ),
    "e-screen-differentialnative-20261222-01": (
        "fd6a1003aa9de0eee21aa8a03381e67692e313f5d34f02d5969b46bc485c0ef5",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-classfieldclean-20261222-01": (
        "b285907fd8ff22470783cb43dc62f5e5aa7fdd56b3b74cbfd64225e5707bd1a1",
        "n-yamaguchi-0729/ClassFieldTheory",
        "dd6dad148c10d51f94b4d1972d89a4fcaff89314",
        "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
        r"Nyll(?:/[A-Za-z0-9_]+)*\.lean",
    ),
    "e-screen-differentialscale-20261222-01": (
        "110833af5bc6626abc5c55fce33b895307c9234c4b1f5ee552665a63ed5211da",
        source_review.DIFFERENTIAL_ORIGIN,
        source_review.DIFFERENTIAL_REVISION,
        source_review.DIFFERENTIAL_GRANT,
        source_review.DIFFERENTIAL_SCOPE,
    ),
    "e-screen-classfieldpartial-20261222-01": (
        "2c8296a6d168f42a6e9d72bf15c6c4cfb3a16b675c19e802ef6a7b8bfd34680f",
        "n-yamaguchi-0729/ClassFieldTheory",
        "dd6dad148c10d51f94b4d1972d89a4fcaff89314",
        "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
        r"Nyll(?:/[A-Za-z0-9_]+)*\.lean",
    ),
    "e-screen-privaterecoverclassfieldpartial-20261222-01": (
        "344fa5fc7d5b91400188b9c22221049a888d03673cf9198bceeb9ad1c2fe964c",
        "n-yamaguchi-0729/ClassFieldTheory",
        "dd6dad148c10d51f94b4d1972d89a4fcaff89314",
        "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
        r"Nyll(?:/[A-Za-z0-9_]+)*\.lean",
    ),
}


_EXTERNAL_MIT_REVIEWS = {
    "e-screen-axelresearchbreadth-20261222-01": (
        "8169d2bfe3db4389c9a45a84999cf4d0619c0d07486bbc4639da161b36e29dc8",
        source_review.AXEL_RESEARCH_ORIGIN,
        source_review.AXEL_RESEARCH_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axelresearchwide-20261222-01": (
        "845d8780908257947b8692ff0afc16c11545130465f1530ce3e0efa864196557",
        source_review.AXEL_RESEARCH_ORIGIN,
        source_review.AXEL_RESEARCH_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axeloverlapswide-20261222-01": (
        "3f2658271811e2f935613efaaa7e7f6ac29a492467b36a4deb88b01afcdcf3cc",
        source_review.AXEL_OVERLAPS_ORIGIN,
        source_review.AXEL_OVERLAPS_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axelresearchvolume-20261222-01": (
        "e5054f579daa2c8facc979baba6b4a78c560e799db45281a41b6381f5b070192",
        source_review.AXEL_RESEARCH_ORIGIN,
        source_review.AXEL_RESEARCH_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axeloverlapsvolume-20261222-01": (
        "686602f060d3c7ccbc7ee1d5c5ad67d940344988a37afd31e3934750a7a8201f",
        source_review.AXEL_OVERLAPS_ORIGIN,
        source_review.AXEL_OVERLAPS_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axelresearchexpansion-20261222-01": (
        "a96e84eaef6ba4141086e7a5b941098058ed04cfd088969bc1465c50fcf9c883",
        source_review.AXEL_RESEARCH_ORIGIN,
        source_review.AXEL_RESEARCH_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axeloverlapsexpansion-20261222-01": (
        "87f4f7800aaddd821b17bf935b8e8be928e20192b025f2347a9827f64e69c4e5",
        source_review.AXEL_OVERLAPS_ORIGIN,
        source_review.AXEL_OVERLAPS_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axelresearchpilot-20261222-01": (
        "18641fe8ba7e2fcfa2b7e7352b353cf824fad3f72dd00ccbad64d5a860dc578f",
        source_review.AXEL_RESEARCH_ORIGIN,
        source_review.AXEL_RESEARCH_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
    "e-screen-axeloverlapspilot-20261222-01": (
        "2b89415bfee091a6dff733200373e48d40e88fd056179870a1b3fdda9531286a",
        source_review.AXEL_OVERLAPS_ORIGIN,
        source_review.AXEL_OVERLAPS_REVISION,
        source_review.AXEL_GRANT,
        source_review.AXEL_SCOPE,
    ),
}


def external_native_scope(batch):
    return _EXTERNAL_APACHE_REVIEWS.get(batch) or _EXTERNAL_MIT_REVIEWS.get(batch)


def external_native_review(cohort):
    scope = external_native_scope(cohort["batch"])
    if scope is None:
        return None
    checksum, origin, revision, grant, _ = scope
    reviews = cohort["source_reviews"]
    require(set(reviews) == {checksum}, "unreviewed external source scope")
    review = reviews[checksum]
    require(
        digest(review) == checksum
        and (review["origin"], review["revision"], review["license"]) == (origin, revision, grant)
        and review["uses"] == []
        and review["teacher"] is None
        and review["dependency_notices"]
        and review["cache_provenance"],
        "unreviewed external compiler or rights lineage",
    )
    return review


def lineage(manifest, manifest_hash, cohort, private, crosswalk_hash):
    source = manifest["render_policy_id"] == dense.RENDER
    use = dense.USE if source else USE
    nodes = {}
    licenses = {pin["review"]["license"] for pin in private["sources"].values()}
    require(len(licenses) == 1, "mixed grant lineage requires separate batches")
    license_id = next(iter(licenses))

    def add(role, checksum, parents, info, **extra):
        node = dict(
            role=role,
            sha256=checksum,
            parents=parents,
            review="GREEN",
            license=license_id,
            objections=False,
            unauthorized=False,
            uses=[use],
            evidence=info,
            **extra,
        )
        nodes[digest(node)] = node
        return digest(node)

    parents = []
    dependency_notices = None
    economics_review = None
    native_review = external_native_review(cohort)
    native_mit = cohort["batch"] in _EXTERNAL_MIT_REVIEWS
    native_prefix = "formal/" if native_mit else ""
    if native_review and native_review["origin"] == source_review.INFOGEOMETRY_ORIGIN:
        require(native_review.get("source_dir") == "lean", "wrong InfoGeometry source directory")
        native_prefix = "lean/"
    if cohort["batch"] in _ECON_BATCHES:
        reviews = list(cohort["source_reviews"].values())
        environment = (
            _ECON_ENVIRONMENT if cohort["batch"] == _ECON_BATCH
            else _ECON_VOLUME_ENVIRONMENT
        )
        require(
            len(reviews) == 1
            and digest(reviews[0]["dependency_notices"]) == _ECON_DEPENDENCIES
            and digest(reviews[0]["environment"]) == environment,
            "unreviewed economics compiler dependencies",
        )
        economics_review = reviews[0]
        dependency_notices = economics_review["dependency_notices"]
    for sid, pin in sorted(private["sources"].items()):
        external_project = {
            "BHPT": "BHPT",
            "ErdosPosa": "ErdosPosa",
            "Pivot": "PivotGray",
        }.get(pin["module"].split("/")[0].removesuffix(".lean"))
        external = (
            cohort["batch"] in _JAMES_BATCHES
            and pin["origin"] == source_review.JAMES_ORIGIN
            and pin["revision"] == source_review.JAMES_REVISION
            and pin["grant"] == source_review.JAMES_GRANT
            and source_review.JAMES_SCOPE.fullmatch(pin["module"])
            and external_project is not None
            and pin["review"]["upstream_path"] == external_project + "/" + pin["module"]
            and pin["review"]["license"] == "MIT"
        )
        tautology = (
            cohort["batch"] in _TAUTOLOGY_BATCHES
            and pin["origin"] == source_review.TAUTOLOGY_ORIGIN
            and pin["revision"] == source_review.TAUTOLOGY_REVISION
            and pin["grant"] == source_review.TAUTOLOGY_GRANT
            and source_review.TAUTOLOGY_SCOPE.fullmatch(pin["module"])
            and pin["review"]["upstream_path"] == pin["module"]
            and pin["review"]["license"] == "MIT"
        )
        economics = (
            cohort["batch"] in _ECON_BATCHES
            and pin["origin"] == "matheconlib/matheconlib"
            and pin["revision"] == "d8863a6e174d5c6d210595c9367280f187fda8bf"
            and pin["grant"] == "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"
            and economics_review is not None
            and economics_review["files"].get(pin["module"]) == pin["review"]
            and re.fullmatch(r"MathEconLib(?:/[A-Za-z0-9_]+)*\.lean", pin["module"])
            and pin["review"]["upstream_path"] == pin["module"]
            and pin["review"]["license"] == "Apache-2.0"
        )
        native = (
            native_review is not None
            and (pin["origin"], pin["revision"], pin["grant"])
            == (native_review["origin"], native_review["revision"], native_review["license"])
            and re.fullmatch(external_native_scope(cohort["batch"])[4], pin["review"]["upstream_path"])
            and native_review["files"].get(pin["module"]) == pin["review"]
            and pin["review"]["upstream_path"] == native_prefix + pin["module"]
            and pin["review"]["license"] == ("MIT" if native_mit else "Apache-2.0")
            and pin["permission"] == native_review["permission"]
            and pin["modification"] == native_review["modification"]
        )
        require(
            (
                external
                or tautology
                or economics
                or native
                or (
                    pin["review"]["license"] == "Apache-2.0"
                    and (
                        pin["origin"] in ("leanprover/lean4", "leanprover-community/batteries")
                        or (
                            pin["origin"] == "leanprover-community/mathlib4"
                            and cohort["batch"] in _MATHLIB_BATCHES
                            and pin["revision"] == "0c200c9b54fe785fbaeea52be8f47c60245788bc"
                            and pin["grant"]
                            == "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1"
                        )
                    )
                )
            )
            and pin["teacher"] is None
            and pin["grant"] in cohort["licenses"],
            "unreviewed source",
        )
        source_evidence = dict(source_id=sid, review=pin, license_key=pin["grant"])
        if economics:
            source_evidence["compiler_dependencies"] = dependency_notices
        if native:
            source_evidence["compiler_dependencies"] = native_review["dependency_notices"]
            source_evidence["source_review_sha256"] = external_native_scope(cohort["batch"])[0]
            source_evidence["cache_provenance"] = native_review["cache_provenance"]
            if native_review.get("semantic_module_profile") == "approved-original-module-v1":
                source_evidence["semantic_module_profile"] = native_review["semantic_module_profile"]
                source_evidence["original_module"] = pin["module"].removesuffix(".lean").replace("/", ".")
                for field in ("recovery_receipt", "prior_hold_selection",
                              "recovery_receipts", "prior_hold_selections",
                              "replay_receipts", "replay_selections",
                              "postflight_environment_receipt", "native_import_closure",
                              "dependency_review", "dependency_supplement", "source_supplement",
                              "prior_compiled_hold", "derived_build_plan", "original_source_scope",
                              "library_inventory", "checker_address_space_limit", "source_dir",
                              "yesmeta_environment", "yesmeta_plan", "source_metadata",
                              "contribution_review", "citation", "references", "compiler_options",
                              "source_signal_review", "metamath_fv3_receipt",
                              "source_inventory", "source_manifest"):
                    if field in native_review:
                        source_evidence[field] = native_review[field]
        parents.append(
            add(
                "source",
                pin["review"]["sha256"],
                [],
                source_evidence,
            )
        )
    supervision = add(
        "supervision",
        next(f["sha256"] for f in manifest["files"] if f["path"] == "examples.parquet"),
        parents,
        dict(
            method="original",
            teacher=None,
            modification="Original declaration span, outer assignment retained, prefix omitted."
            if source
            else "Exact original spans. Prefix omitted from the proof view.",
            source_map="audit.parquet by example_id and source_id",
            crosswalk_sha256=crosswalk_hash,
            draft=cohort["draft"],
            prior_rights=cohort["rights"],
            screening_batch=cohort["batch"],
            projection=cohort["projection"],
            staging=cohort["staging"],
            **(
                dict(
                    semantic_module_profile=native_review["semantic_module_profile"],
                    **{field: native_review[field] for field in
                       ("recovery_receipt", "recovery_receipts", "replay_receipts",
                        "native_import_closure", "postflight_environment_receipt")
                       if field in native_review},
                )
                if native_review is not None and native_review.get("semantic_module_profile")
                else {}
            ),
        ),
        method="original",
    )
    root = add(
        "batch",
        manifest_hash,
        [supervision],
        dict(
            producer_commit=manifest["producer_commit"],
            batch_id=manifest["batch_id"],
            licenses=cohort["licenses"],
            review_scope=use,
            required_consumer_subset=manifest["exclusion_digest"],
            consumer_acceptance_required=True,
            training_authorization=False,
            publication=False,
            processing_software="separate",
            training_software=None,
            model_weights=None,
        ),
    )
    record = dict(
        schema=rights.POLICY, artifact_sha256=manifest_hash, root=root, nodes=nodes
    )
    rights.verify(record, manifest_hash, use)
    return record


def parser_map(rows, sources, reports):
    """Check the full outer-node map. Publish only a compact module recipe."""
    expected = {}
    for row in rows:
        x = row["local_receipt"]
        expected.setdefault(x["path"], []).append(row["syntax"])
    require(
        len(reports) == len(expected) and set(expected) == {r["path"] for r in reports},
        "module scope",
    )
    result = {}
    for r in reports:
        path = r["path"]
        spans = sorted(expected[path], key=lambda s: s["proof"][1])
        end = spans[-1]["proof"][1]
        require(
            not r["held"]
            and spans == r["spans"]
            and end == r["prefix_end"]
            and fixture.sha(sources[path][:end].decode()) == r["prefix"],
            "parser drift",
        )
        result[path] = dict(
            prefix_end=end,
            prefix_sha256=r["prefix"],
            spans_sha256=digest(spans),
            count=len(spans),
            driver_sha256=r["driver"],
            output_sha256=r["output"],
        )
        if r.get("semantic_module") is not None:
            require(
                r["semantic_module"] == path.removesuffix(".lean").replace("/", "."),
                "parser main module drift",
            )
            result[path]["semantic_module"] = r["semantic_module"]
    return result


# Pin consumer receipts individually. No producer-chosen subset or count fallback.
_FIRST = "0d673a934d0eff1fe10fbf72f948700eeda5251123f09f4501d4993ce0e72e9d"
_SCOPES = {
    "e-screen-infogeometryexpansion0-20261222-01": (
        "87f231b4e6bc6d1dde117dee27ec0a1a62c808796a66b3605d76fe6a9d6f9855",
        "f21b3787afcbc837cf25ec08c5d5cf95250a2dc3af125a10066d56cfc582d831",
        1270, 1270, 0, 1216,
    ),
    "e-screen-infogeometryexpansion1-20261222-01": (
        "c296625d8493d51d82ae671aef7ece688c46d2b9445bd442ad998c1977b2f5b8",
        "6ef26f78a4a5c959c1232368bff6304b0d083484bd1fd7af59d3fd9d9f0d9ea6",
        1269, 1269, 0, 1206,
    ),
    "e-screen-infogeometryexpansion2-20261222-01": (
        "a7d42b74a60510ba1dd650c6b2fa33e49dbc53c03857f5d5a190744efbe71abc",
        "240023d22674676cc065a25dbd91e495579ed02703a677929c7cbaa7b1475b3c",
        1269, 1269, 0, 1204,
    ),
    "e-screen-infogeometryexpansion3-20261222-01": (
        "713e40bc3d3c9211242c168f99883ab0d8b313e926060451aa3964d3542a5b0a",
        "892580e01d014bd5674ecca3a9bd1d566f847e483eb21fc9d48364e601cc3834",
        1269, 1269, 0, 1200,
    ),
    "e-screen-classfieldmemoryrecovery-20261222-01": (
        "476e1514cc70621d41c7050c8689bbbfa769f7ab1684ba564b1736b9a4f3996b",
        "1ad5776acd1b495d9db961a9ab84f17f6b672fd1a729b302d5ee32164b601cf2",
        1158, 1158, 0, 108,
    ),
    "e-screen-differentialadditional-20261222-01": (
        "19caf909eb08e0feba5184a7d9a2f256d71b714872fbf250ac1c4595e0d20fba",
        "6f941faea629504137210ebc4733ba34862afdf575245bab8f46bf7b860a6461",
        1870, 1870, 0, 106,
    ),
    "e-screen-infogeometrypilot-20261222-01": (
        "5a9383fc92bb68f44fc3e17213722a1fa7caf5af6e6a06a371c6b87981b48e0c",
        "f8be06e0a43f4593288f2fa87f5e1a2da21cd667832f1251004f505423cc97f5",
        249, 249, 0, 42,
    ),
    "e-screen-geometrymemoryrecovery-20261222-01": (
        "7e3f8555a24e0f2ca0e916e806edd499170e12043a66dd856e3eae5f1fd35e9c",
        "a74b14aa366f96f4e93296bad2a5bd2285f7e728f6c169d57ad7cfe482f66849",
        715,
        715,
        0,
        65,
    ),
    "e-screen-differentialfinalbreadth0-20261222-01": (
        "ef12998fd2ee5c9b7c6ce717ff641db5a3b0a4e9bb37ba0e7a5ff820e7c027e4",
        "641d8cf75af071b7c1607f9a9e96584570fd813afeea1f70e2c1a5903413a06c",
        1814,
        1814,
        0,
        161,
    ),
    "e-screen-differentialfinalbreadth1-20261222-01": (
        "6f0c9ea14a138eece57d3bbb2454fd8ef1547cf9fff17be0a74c3a6693f2e688",
        "178b87237b5382a83509fb89f64caa4c43dd113fca80b244cb9e3e2817514a59",
        1926,
        1926,
        0,
        197,
    ),
    "e-screen-differentialfinalbreadth2-20261222-01": (
        "00ba054dd002142f069479e64e22d7bb4096ae817cdc3430467b24e94eadfabe",
        "2570ecbcaa6c2bfb5e617c8d7b5c408e67d1734aa1024909dbdee9115a51ed9c",
        1924,
        1924,
        0,
        176,
    ),
    "e-screen-classfieldrecovery-20261222-01": (
        "0eff563c61c157fd58c5bd2b71fb4b60ccc79d482782f1d1e2c6e2f0db3e8ac8",
        "66a1facc831b97e4a9ae4c87b3f0e21b9e4e4a336937ba0019fc92fe0ff0f4e2",
        1133,
        1133,
        0,
        194,
    ),
    "e-screen-alphacentauripilot-20261222-01": (
        "9fb149c8eebac53e28263ca3544fbc87d2ee71da314d6f5392d4423f261d56a5",
        "ec377c78c464295fdf6382b87db9510d480efa53ea6d65d89d57abe849cd76bc",
        221,
        221,
        0,
        48,
    ),
    "e-screen-axelresearchbreadth-20261222-01": (
        "33bd567025eeb699233ceb4b000962af5a91dc8c8ead48979249dfda36d0e7ce",
        "b96da63b72130062574930352e60a7426c9958309c6de58280757666aa1a9812",
        4242,
        4242,
        0,
        349,
    ),
    "e-screen-foundationexpansion-20261222-01": (
        "1f9a97ed243472bad69cba07b6d2f910649bc4cb26202027f28698c87a01b0f2",
        "73596058fb4c4012d4eeefe19adb032bd171905867692679d03ee2915b9f53c6",
        762,
        762,
        0,
        534,
    ),
    "e-screen-axelresearchwide-20261222-01": (
        "513896a5dc6239f9ebcb0e37edb1e0ce7c867e2ef878de2e4fa13e0942e3cd28",
        "309df2fcd8ea9e68475cc6e328f7da83ff31570c2c738cf2c695a0e8cd43452a",
        4586,
        4586,
        0,
        333,
    ),
    "e-screen-axeloverlapswide-20261222-01": (
        "ef1172235a7981f916798dd2dd959f6d6ba6890922cd71244ed16caa346e193c",
        "b5131be6605f43c7302b7eafb8fbe22e4cfc958e7c71d040a7697a56901723c2",
        68,
        68,
        0,
        5,
    ),
    "e-screen-foundationpilot-20261222-01": (
        "5cba5a14ffa2bb4d112708e6447b9c2bb7435bae2507b2816040bd14cebf0672",
        "8406318f3dc3d61894c699cb16ff52eb4ca57e6c4e55e7ac3e9166420fbe6866",
        169,
        169,
        0,
        67,
    ),
    "e-screen-axelresearchvolume-20261222-01": (
        "a2cc64bd188e6baefa0835c1ffedc2a05c9c3f6721ae1e6f3af0a33132c0f23f",
        "095295c0b23bf81c6e3c1f4ac6d9f972b9859b7e70288297b8048a2a08d1edfa",
        3692,
        3692,
        0,
        367,
    ),
    "e-screen-axeloverlapsvolume-20261222-01": (
        "34693f0d8a205c654b77851684d1509eb151dfaf7783075814781640c87d53c8",
        "fa3870c599941735dffc3a24980ec3f794878604f7b320043e1f41f8694e34be",
        411,
        411,
        0,
        51,
    ),
    "e-screen-axelresearchexpansion-20261222-01": (
        "7300800ce7578dc0b0e13f92863e1b0cab16c805c734879817fc91fa457a1210",
        "a4890951999de537f340d6d0b674bf0526cd322fbe35b94a1c66d217c1be770c",
        1353,
        1353,
        0,
        130,
    ),
    "e-screen-axeloverlapsexpansion-20261222-01": (
        "10fcc9e84e891fc70e694135a4fe9271843704fe439e89acfcccea9aa10cc68d",
        "4ab23c622df06e2260bacc08b32fdb09fbdffc1a8e019b87258c3bb7a8b8d8fa",
        661,
        661,
        0,
        140,
    ),
    "e-screen-differentialbreadth-20261222-01": (
        "4f5c590b347403ac66f54980420352670ea6de4288e3652c5719f9df7b942083",
        "b06bd59b81a11bd524fb8378f7d7c3e20591038618827863602f56b236dccb0b",
        4757,
        4757,
        0,
        470,
    ),
    "e-screen-infinitaryyesmeta-20261222-01": (
        "07f3cad0cebdd7adc1243dc39ad1358965f0d1e4ee6b26be7d47b48e50011183",
        "7e47954df98eca6489254df9fdaa1f7134e6d76da7691ed2f0d0ee6468600c85",
        45,
        45,
        0,
        13,
    ),
    "e-screen-yesmetavolume-20261222-01": (
        "55ff679806cbc2e96cea4c5fa183452b8a088c98c5cabfa8cca00c5490d22f7e",
        "ad3a92240fc68a17546122014f78378ce8c011a001b4da552fb7927c4943e630",
        3,
        3,
        0,
        3,
    ),
    "e-screen-axeloverlapspilot-20261222-01": (
        "2001ccd39a4b78e257003f3356a0913f069b66883bab9ae784854588f52eae17",
        "3dd9a535b447935cd2a99ed81a66e0f564025786bd05a880992b47434f5138ab",
        47,
        47,
        0,
        4,
    ),
    "e-screen-axelresearchpilot-20261222-01": (
        "bffaf46a6ac87e924161b6dd89cd258c31705598af1b767065c3004786957ead",
        "5c4642404253aca144fb4575de73ea95942d06be75cb68e054d10e35fce54886",
        597,
        597,
        0,
        61,
    ),
    "e-screen-infinitarynative-20261222-01": (
        "1bdc612c08150086be1d915fe7c4b742922722525bf0df85e909c5b818b02a3f",
        "d63a636768121d61e89be55e5c94cafdf0bc7c3292ca6354d7d4336aebb8c946",
        68,
        68,
        0,
        30,
    ),
    "e-screen-yesmetapilot-20261222-01": (
        "9f48085a6092a737335e301c96064051052a7abbf8ecb2c17c5c8bc09dec5e93",
        "40dc07b1df8d9865de2bd6779ab52ae9f10319ab7e34b7b1cd92098f296d3b10",
        215,
        215,
        0,
        189,
    ),
    "e-screen-classfieldvolume-20261222-01": (
        "741753931eef5f91613a61a74cced73714d7f4d5031ed489e4ff29fda56cd4e6",
        "a0b01d75fbc473ec814b525518479042c8f25d1c879876e29797b18a1acd3ccf",
        770,
        770,
        0,
        140,
    ),
    "e-screen-differentialvolume-20261222-01": (
        "084ea7e19d8c1988181d896393401ec3daa523668052a31e27ff721b0d0d7324",
        "8635680e2b46d4ccdce8d37a7d28216f6b63ce63828b1efa3843a0fbdabe606d",
        3026,
        3026,
        0,
        417,
    ),
    "e-screen-privaterecovergeometrynative-20261222-01": (
        "5a0d4d259f59784394cabf3fbe37e7b9a31d196592c3c82127e82aa493218163",
        "193fb2c6575eee5e9a9d5accb90fb4bf1721032f0c5e0cb4a36d15d6f1f3098b",
        245,
        245,
        0,
        138,
    ),
    "e-screen-privaterecovergeometryscale-20261222-01": (
        "a42b70ae0c4dc45a63c7fdb7fb3058121ca8ae6cd97a7628ad50bda12a3c2ffc",
        "8308b66836956bbfa791ef97a2f8e0fb78a77db51b5fa372258d843f250f0fac",
        229,
        229,
        0,
        31,
    ),
    "e-screen-privaterecovergeometryvolume-20261222-01": (
        "4dbc3ebb8e12d21372fb4ba4572b5cefb89e6e518fa0e7a8a7a51968783a5829",
        "b71402784e3831c1926fa6c94eff3d5ddf1bcceac889c2133542c3ab98ea1bcd",
        515,
        515,
        0,
        36,
    ),
    "e-screen-privaterecoverclassfieldpartial-20261222-01": (
        "4ddded651dd4437aacf20f7879f701a2b75b4a4a9212958b05f074093bdeb459",
        "dd655551a85e1435a687f8607b6507b7f2c92a136f05eba728ce0340dd0d43b9",
        98, 98, 0, 13,
    ),
    "e-screen-differentialscale-20261222-01": (
        "bfbcbcbe1aa546cde0c0e314f99a004122320f75ca78455a9e4d940044adac67",
        "b2bb883b5c2aa5403faa25f6ff3b5115db242b8bd726ff34edcb88c3f21146dd",
        1834, 1834, 0, 236,
    ),
    "e-screen-classfieldpartial-20261222-01": (
        "eea433b27bb1281a1a1ce4bc124320d20426442c3d2dd6d1eb49abc477596fc3",
        "3c0ffa80b350309ea151d47fe8466d8b4b6723563ffaef91445063caacd0ffdc",
        1361, 1361, 0, 273,
    ),
    "e-screen-mathfinvolume-20261222-01": (
        "ba4ec9ee17dee0d8524f159a36b42d0d07179fcbafa5d864e0a8532b692c4031",
        "05673c5bb8c1899821cc01fb5ce487bae6928910d382db8f8f77fdbe61474f41",
        1570, 1570, 0, 144,
    ),
    "e-screen-differentialnative-20261222-01": (
        "777ed74ef0e36775f90c306b90122748370ceb1fd40769ecf7d86b5426e67f4c",
        "fac9b679e636ce0921a7e677d2b828a561b876183e887b765464164cc5fcfe42",
        906, 906, 0, 122,
    ),
    "e-screen-classfieldclean-20261222-01": (
        "554e11934c28e8b8bf473a9c819342fc23bae62edee033852bf33f07424cd0ab",
        "07a8b2963a80af1d93f34fe912b199752edd1b219d67104ce66e8b15fe22a4a1",
        2067, 2067, 0, 632,
    ),
    "e-screen-jamesvolumebhpt-20261222-01": (
        "3ba96ad9e926ba34aad78acaca4c52d615959175d09425d8f29a5c676617098a",
        "677015d0d92417ba4e4204728308cc6f425351c86150d33eb7b5aa8fbb97bb0c",
        255, 255, 0, 236,
    ),
    "e-screen-jamesvolumeerdosposa-20261222-01": (
        "3380aeff35130da250edf0bf6f72cd9941ac310768d3eb102c97746ef8323156",
        "677015d0d92417ba4e4204728308cc6f425351c86150d33eb7b5aa8fbb97bb0c",
        19, 19, 0, 19,
    ),
    "e-screen-jamesvolumepivotgray-20261222-01": (
        "117e70782356b80581a6d368eec850644fb991fb073d81263d3e2b5d18048e00",
        "677015d0d92417ba4e4204728308cc6f425351c86150d33eb7b5aa8fbb97bb0c",
        88, 88, 0, 44,
    ),
    "e-screen-tautfinal-20261222-01": (
        "779f2273219da1673142e9e2e8dd1b10ad78e979f058c51e23446ec4f88dde4e",
        "dc953490541d9828ca66d4d9733869e0c903a3eb708112b507e4189710438396",
        292, 292, 0, 268,
    ),
    "e-screen-nestedtaut-20261222-01": (
        "7f5570bd84b760e69b7409c28fd1bfac0d53e793cb5b9ee3c59db16ba8b140fc",
        "c433f6e0117358bd3328467ced500eac1e1c50c7d2a57d6dcdddb7fbcd05734a",
        920, 920, 0, 845,
    ),
    "e-screen-nestedjamesbhpt-20261222-01": (
        "dcce06201fe449cd73bef5a26659a972edd4d4830fd70da2ba07fe992e15af2d",
        "f7e0e11cf13e56dc39726b92e8095ff0c188da87ff4891a4346d54faa39ba607",
        270, 270, 0, 240,
    ),
    "e-screen-nestedjameserdosposa-20261222-01": (
        "356ae6744340c22ee8984e2031e90c26c9238a537e9d0a68cc519f77ce44d8fd",
        "f7e0e11cf13e56dc39726b92e8095ff0c188da87ff4891a4346d54faa39ba607",
        46, 46, 0, 38,
    ),
    "e-screen-nestedjamespivotgray-20261222-01": (
        "d0dd16eb49d276a09e85ad6dfb4e4885b9cbed6e8379d8f3776d1c44e4d8e4cf",
        "f7e0e11cf13e56dc39726b92e8095ff0c188da87ff4891a4346d54faa39ba607",
        275, 275, 0, 109,
    ),
    "e-screen-nestedmathecon-20261222-01": (
        "c0da8feb456cc39debcb27a7a0bf56462352e537897de1b10c2bdfebcfb4b5c0",
        "6066c54d0507a51f1eabb53535220853d55d8a3fade021006bcf08b67e19d4d1",
        107, 107, 0, 75,
    ),

    "e-screen-tautvolume-20261222-01": (
        "9af10dede5e15c17c10ed95c66acef7104320916c8aceeaeaf38540ce2d84619",
        "55a5406c807049427cacffbaf01d23c4fc9320822255388f88d4f5e5dd789847",
        1513, 1513, 0, 1407,
    ),
    _ECON_VOLUME_BATCH: (
        "efda3d0ec0f1d98c1c03f5340fe8dc77dd9673d21dd47d94cf0ddf210a376dc4",
        "a6bcfb53a86693bc454c70de36b606f17b743a0b38db197bc656708f43f09b08",
        215, 215, 0, 186,
    ),
    "e-screen-tautexp-20261222-01": (
        "2ff00da45b110b6dad71a6df611d53030dba91d066ac0c1acb62c7a25357bdb5",
        "741d41825f750fc81349c9c9063b64bea1b646466528ab0fdfdef8e160b7f0b2",
        62, 62, 0, 61,
    ),
    "e-screen-bhptscalebhpt-20261222-01": (
        "3ca225e3852d1bab58063a97db3f56ca007296b6f272b5cd235c23ce99b9b228",
        "576709f2c4767c94326f3cb724e096d036ee5aac5907b04caaab7d721361fb19",
        68, 68, 0, 61,
    ),
    _ECON_BATCH: (
        "29749debfc0251b9ee8be841f16e0e2bcd40b60c227ed41b7075558adb00aa4f",
        "fb196f3bd4b7e8b4af131663179ab25e02b8ca357e61a37d52cabf62118ae5c7",
        25, 25, 0, 19,
    ),
    _TAUTOLOGY_BATCH: (
        "1e10fd63d1928bdaaa5738a0a91c204b6e1d1cdc3dd8a51c9dccf897db44ded8",
        "4c1644c17753846f260c5727d9ec486c973cc287440253b5e62964f5c68366c2",
        58, 58, 0, 56,
    ),
    "e-screen-jamesbhpt-20261222-01": (
        "179828ca48c9a211183d4f604dea6e44407381318139d6f1a11088f537255e67",
        "0713784edd7ea545349e4506b5a942f545934f5c0aef3bf9599e4f486229ea0c",
        33, 33, 0, 33,
    ),
    "e-screen-jameserdosposa-20261222-01": (
        "a1ed9c145a6234b456c7edaa08f147d5853a3ff55da4548ee820f27a5207c682",
        "0713784edd7ea545349e4506b5a942f545934f5c0aef3bf9599e4f486229ea0c",
        17, 17, 0, 17,
    ),
    "e-screen-jamespivotgray-20261222-01": (
        "240a56fc76c024b2cd20f2f30638a0e61ab3d36d78922fe5492c4aa1b2304d1d",
        "0713784edd7ea545349e4506b5a942f545934f5c0aef3bf9599e4f486229ea0c",
        33, 33, 0, 22,
    ),
    "e-screen-jamesexpbhpt-20261222-01": (
        "d0ef2beda4f963a0fc5cb53d266030439b45291b7f346cdaef125204bb8290de",
        "8eb415ae9320ce3ecfdb575773bdcbf069d27528b9738693cb485873d1576e01",
        2, 2, 0, 2,
    ),
    "e-screen-jamesexperdosposa-20261222-01": (
        "27e1ffb390751f4a2a7b2aa1b979ac3e2b8db7a68c2e9f31a588ddcd0859ae9f",
        "8eb415ae9320ce3ecfdb575773bdcbf069d27528b9738693cb485873d1576e01",
        1, 1, 0, 1,
    ),
    "e-screen-jamesexppivotgray-20261222-01": (
        "7f222c15ba4c7111917eb043fe915b09c6b5c00fbdb45314a306c73ef1bea2db",
        "8eb415ae9320ce3ecfdb575773bdcbf069d27528b9738693cb485873d1576e01",
        154, 154, 0, 78,
    ),
    "e-screen-parnumbers0-20261221-01": (
        "3ddfe42c0f2a4b17b3728cd10abc9c057339afd4e2cf61daaad51bc58a23176a",
        "3f2d6746d0d654f75da8093f7e8188b871562ee0434deb3d647f290d380ad8cb",
        127, 127, 0, 10,
    ),
    "e-screen-parrings1-20261221-01": (
        "773d54f3595499afdbad74c478652fc5e2b1042b865d68b62f76800c5ce41b3b",
        "3f2d6746d0d654f75da8093f7e8188b871562ee0434deb3d647f290d380ad8cb",
        101, 101, 0, 3,
    ),
    "e-screen-parlinear0-20261221-01": (
        "1832e4422b113835ae814e2154e456f8e81b8170a0c0fe1ac72399c0fab80f9f",
        "3f2d6746d0d654f75da8093f7e8188b871562ee0434deb3d647f290d380ad8cb",
        162, 162, 0, 36,
    ),
    "e-screen-parlinear1-20261221-01": (
        "28bfb1a22c6640cba5da67b575de3238ac9ee8d9cf26a91e6c52399cad0ed0a2",
        "3f2d6746d0d654f75da8093f7e8188b871562ee0434deb3d647f290d380ad8cb",
        12, 12, 0, 2,
    ),
    "e-screen-horizlane1-20261221-01": (
        "54103f72f0e56b1392c8a7777c49fa0dfaa1f8e877a658ecd18037978fa36881",
        "eac1f9af9aa9cf3f18fd06621b803f3a87ee3612107bad49bb2a1f4aa080870a",
        111,
        111,
        0,
        1,
    ),
    "e-screen-frontorder0-20261221-01": (
        "b163f05095f6d61bf32e3f1681ff52fc98cbb1896e9bcb4a9a278400efd2bf5a",
        "9a1acfd23087658cec8d1e5a23cd3cfdd904678587ded828c26d1376af322c17",
        133,
        133,
        0,
        4,
    ),
    "e-screen-extralane5-20261221-01": (
        "89f037117408a555fac1974dee6a8038fad658d0303914b1ca7c109e2fd767f1",
        "8a4f5e2fd8174156f397dfd7e3b0e78a188010c37e2107f93ceeaecbd21592fc",
        23,
        23,
        0,
        19,
    ),
    "e-screen-mida-20261221-01": (
        "6b6eee0c276c8e7bdabf2e61bfccf3df3b8f4f07df7ec47a53f67d9ad576b10d",
        "981f480da1eccea09314236200efb6aadd12ecda51845afdc24c24ac58af3f57",
        62,
        62,
        0,
        4,
    ),
    "e-screen-midb-20261221-01": (
        "66021817159beeea75e4f7a902ba47d0527b4ed6dfa472a76d20c1b80cce3b88",
        "981f480da1eccea09314236200efb6aadd12ecda51845afdc24c24ac58af3f57",
        63,
        63,
        0,
        2,
    ),
    "e-screen-distlongpilot-20261221-01": (
        "64bf9befc03657d506c119672866360ea07618db16afcab3f532a0611aa30edf",
        "03c488f0b064a7a69021ffbbc07cc9b9ec6c286048373dc181d7d6a6b97ac4bc",
        12,
        12,
        0,
        10,
    ),
    "e-screen-distlongb-20261221-01": (
        "4e42be5c36d44492da1b5dfd56fde5a97e6dc78a68fd5d998dd7e7588284afe3",
        "03c488f0b064a7a69021ffbbc07cc9b9ec6c286048373dc181d7d6a6b97ac4bc",
        49,
        49,
        0,
        43,
    ),
    "e-screen-widetopology-20261221-01": (
        "d28f0d16146b6c9b3ff48307983875aeb464ede4da631fb206ff08e2febfc6af",
        "adc8e2135f44e40fe4e7b38667aa38170eed01112db3bcc1be3c698c28a91530",
        422,
        422,
        0,
        27,
    ),
    "e-screen-widecardinality-20261221-01": (
        "328cab583bf7b69c4544146f240bf64387f7ee1378f28b548cad47cc03707ba8",
        "adc8e2135f44e40fe4e7b38667aa38170eed01112db3bcc1be3c698c28a91530",
        337,
        335,
        0,
        14,
    ),
    "e-screen-wideproducts-20261221-01": (
        "25b22c1beb7ef5c9214435f58a90721c679f646bd069b6a5b737e8bf9dec0c3a",
        "adc8e2135f44e40fe4e7b38667aa38170eed01112db3bcc1be3c698c28a91530",
        369,
        369,
        0,
        14,
    ),
    "e-screen-wideordered-20261221-01": (
        "d8a3c5da3969a148a6ea18b679fc6990dbf4ae105ce83288ec210d38ed73086a",
        "adc8e2135f44e40fe4e7b38667aa38170eed01112db3bcc1be3c698c28a91530",
        314,
        313,
        0,
        11,
    ),
    "e-screen-widerings-20261221-01": (
        "b1cd67343848bc494203dd0cc920f336443331c34d4e4fa3f5ed516ebc067bdd",
        "549a71c00683445b767da5e0f1daebabc9f73acce25b197258674fe7f104d8d1",
        205,
        205,
        0,
        9,
    ),
    "e-screen-wideorder0-20261221-01": (
        "ae1451ea3eedda21ac3c14d72fc39419246a3d7d08fc63128982dbe8e06d62b1",
        "549a71c00683445b767da5e0f1daebabc9f73acce25b197258674fe7f104d8d1",
        289,
        289,
        0,
        24,
    ),
    "e-screen-wideorder1-20261221-01": (
        "a330da05d0c594a5c96f93d4c87d46f74f982f8efb6b6e3fd5ea7a5e94d73bf2",
        "549a71c00683445b767da5e0f1daebabc9f73acce25b197258674fe7f104d8d1",
        280,
        280,
        0,
        16,
    ),
    "e-screen-wideorder2-20261221-01": (
        "53f45776782b95213c8a6a9fcb75870ddd27c18f0fc2af49e3110fae1984f1e0",
        "549a71c00683445b767da5e0f1daebabc9f73acce25b197258674fe7f104d8d1",
        214,
        214,
        0,
        3,
    ),
    "e-screen-extscalars-20261221-01": (
        "6c68558e9d64eb553e32b0c34344a9eedbf8f44dea284ac2cf2a3f797868d504",
        "cab8434404892846b03b2a26bf98f5c28bfaad5400ceec8a3cd583f2adb98f25",
        260,
        260,
        0,
        4,
    ),
    "e-screen-extstructures-20261221-01": (
        "eb144f21ad633f96af5caabc97c60b12d8c00419c1e812bc17f2650d252e1288",
        "cab8434404892846b03b2a26bf98f5c28bfaad5400ceec8a3cd583f2adb98f25",
        246,
        246,
        0,
        13,
    ),
    "e-screen-extlattice-20261221-01": (
        "b6522d51b5ca009ec3c75a667d1571843407d351d7c7385b5c3f5810f03b0956",
        "cab8434404892846b03b2a26bf98f5c28bfaad5400ceec8a3cd583f2adb98f25",
        63,
        63,
        0,
        7,
    ),
    "e-screen-nestpilot-20261221-01": (
        "27dde9da8e2a0895f674053552b6d28ca14460b305a61ee90086876446c7a2b2",
        "ea36545f6e9bcda2890af3f8210b25c7dcfd615e4848e221207376937df35158",
        46,
        46,
        0,
        1,
    ),
    "e-screen-nestb-20261221-01": (
        "3122f056cc658353968450e26c6ec165ca1173d1f053e968559c4663f65d80cb",
        "ea36545f6e9bcda2890af3f8210b25c7dcfd615e4848e221207376937df35158",
        63,
        63,
        0,
        1,
    ),
    "e-screen-domainfinite-20261221-01": (
        "9aba1d499c14a072f2808f8a825a14fa83fb8eb07f00412ebd13bd311fcc9390",
        "ff92c951c64bf00024aac89e04157da976a37383068d0204f5c9b9c164ad9a4f",
        343,
        343,
        0,
        10,
    ),
    "e-screen-domainlinear-20261221-01": (
        "455541a08232968dc965e330f43eaad7c9ce5b14acc25f490a1ee4ca1e456850",
        "ff92c951c64bf00024aac89e04157da976a37383068d0204f5c9b9c164ad9a4f",
        487,
        486,
        0,
        12,
    ),
    "e-screen-domainfunctions-20261221-01": (
        "0a2ace6959aafb5a115c7e7a227b162c29e9e6206ad7433762ae90a54c524f2a",
        "1703d7612be9c7fda79cfd4dfaaab76d2e9e21e6f9f89e81f60e6551221b9b1e",
        519,
        518,
        0,
        25,
    ),
    "e-screen-domaincollections-20261221-01": (
        "38e2417a1ca4c347eede028729c98cd907a44a55aacd72961b7ff399045c1491",
        "1703d7612be9c7fda79cfd4dfaaab76d2e9e21e6f9f89e81f60e6551221b9b1e",
        384,
        384,
        0,
        34,
    ),
    "e-screen-domainorders-20261221-01": (
        "581928d1fffd5a25996382d31e085e97b5cc9baf3db5a46a749f86fc33d95152",
        "1703d7612be9c7fda79cfd4dfaaab76d2e9e21e6f9f89e81f60e6551221b9b1e",
        402,
        402,
        0,
        11,
    ),
    "e-screen-replaycore-20261221-01": (
        "b3cc52f6a8605fdc4a1c20765b134710505773a5c0b8814a7650d04e269aafb4",
        "cc8fcee9733c84948a7d03aa0cd25e4eb0dc8bbc357abd7550fb2fb9ab4f3de9",
        685,
        685,
        0,
        672,
    ),
    "e-screen-replaypartial-20261221-01": (
        "75e3f599a2b4a68e0b7d13533de6619bb77a9f82eedfc1faad16cf7e622ca1ee",
        "cc8fcee9733c84948a7d03aa0cd25e4eb0dc8bbc357abd7550fb2fb9ab4f3de9",
        450,
        449,
        0,
        431,
    ),
    "e-screen-volume-20261221-01": (
        "c6fc26ef98316df419631f2b31a5ff3477bb006eedc92f849bc8fd3974157816",
        "2df571751618bb4048a2d4685bdfa739f2a8afd1df08acf6542145a86d8aa051",
        1863,
        1863,
        0,
        1839,
    ),
    "e-screen-longmore-20261221-01": (
        "534fd82b72f87365d238f6d71ed135dc368a9f6f15f66fd6ca1797d4561eab4e",
        "a1b343f3ae5e576dc8c5f10a22d99bfa98fe805a54735c3e4a962200ecb97f28",
        136,
        136,
        0,
        136,
    ),
    "e-screen-longstd-20261221-01": (
        "bd38d02d1d188db7e773a08122ab44e4a13b9d57419b936ebae7befe47c4284a",
        "14f5564fbad0d51f573e539e1e3fe416a08ebbf387f6db1ee4a9664c02a0d211",
        237,
        237,
        0,
        226,
    ),
    "e-screen-fields-20261221-01": (
        "095ce263ded484989cbd4ae11f9d7ec370206311e1788d0a9f00ab15e53a4bbd",
        _FIRST,
        177,
        177,
        0,
        11,
    ),
    "e-screen-init-20261221-01": (
        "4711f26d274a646b75a38a94d0633af9d9794da2c41fda4bc6d41033d0fa6630",
        _FIRST,
        3420,
        3374,
        11,
        2889,
    ),
    "e-screen-range-20261221-01": (
        "5dd017ac0d89852e927ff085f0aa4a8b212c73e614b12c17a9e09c7b44972470",
        _FIRST,
        823,
        817,
        15,
        521,
    ),
    "e-screen-stdmap-20261221-01": (
        "b57940dae84a5bc2717d7ba68408d87bd738d61c8e7a8576d4eb48d44b5b83dc",
        "1a967b7ff446e62f84c00e428def833bd9e79ed3d66a84463ddd4fa0591342b1",
        703,
        703,
        0,
        700,
    ),
    "e-screen-nested2taut-20261222-01": (
        "77b4c835ad6abbbf417657272eb5479fa66d03b542b14e124c856687b7bc656b",
        "035fd413f8d6d195948f6420f7cc1e328517650c2bba4e0d9e29d8e6f0c10bf6",
        792,
        792,
        0,
        723,
    ),
    "e-screen-nested2jamesbhpt-20261222-01": (
        "dc03925528986ec7dbfac3c0e36bcdaedc70b6781bef31f2ce2aa51ba63a4f35",
        "59e4f0d824cfd6765b412ccfbd632f99914c61df056119e2dc86d582d43b0db0",
        94,
        94,
        0,
        90,
    ),
    "e-screen-nested2jameserdosposa-20261222-01": (
        "1d06da275349700f111009f02de7ca002d79977e5dc9b6ecfa76e3fc559642bd",
        "59e4f0d824cfd6765b412ccfbd632f99914c61df056119e2dc86d582d43b0db0",
        4,
        4,
        0,
        3,
    ),
    "e-screen-nested2jamespivotgray-20261222-01": (
        "acdde874ecb404ad120dcf5b85832c8ccbb4b4d59454e38a81ae7bb1b438b37f",
        "59e4f0d824cfd6765b412ccfbd632f99914c61df056119e2dc86d582d43b0db0",
        102,
        102,
        0,
        49,
    ),
    "e-screen-nested2mathecon-20261222-01": (
        "312e6a028d41f6481575de96390427f888c3c4525fb38c8e363c9ceccd674e0e",
        "57fcc5f2721e7d518fe00f4a6fddfeabb2012e0f3c46bdd2a5f89bd8f9a5f5f3",
        1,
        1,
        0,
        1,
    ),
}


def scope(screening, crosswalk_hash):
    batch = screening["offer"]["batch_id"]
    require(batch in _SCOPES, "unknown screening batch")
    receipt, crosswalk, strict, types, context, retained = _SCOPES[batch]
    roles = dict(proof_supervision=strict)
    if context:
        roles["context_only"] = context
    require(
        digest(screening) == receipt
        and crosswalk_hash == crosswalk
        and screening["retained"] == retained
        and screening["uses"] == []
        and screening["offer"]["roles"] == roles,
        "unbound screening receipt",
    )
    return dict(strict=strict, types=types, context_only=context, uses=[])


def build(
    root: Path,
    commit,
    *,
    batch,
    stage,
    lookup,
    sources,
    acquired,
    cohort,
    records,
    screening,
    crosswalk_hash,
    reports,
    source_view=False,
):
    rights.require_new_id(batch)
    offer = screening["offer"]
    require(
        re.fullmatch("[a-z0-9-]+", batch)
        and re.fullmatch("[0-9a-f]{40}", commit)
        and all(
            re.fullmatch("[0-9a-f]{64}", v)
            for v in [crosswalk_hash, screening["subset"]]
        )
        and stage["source_reviews"] == cohort["source_reviews"],
        "offer scope",
    )
    expected = scope(screening, crosswalk_hash)
    totals = evidence.reconcile(
        cohort,
        records,
        batch=offer["batch_id"],
        staging=offer["staging_sha256"],
        commitment=offer["projection_sha256"],
    )
    require(totals == expected, "scope drift")
    _, examples, audits, private = intake.prepare(stage, lookup, sources, acquired)
    require(
        private["staging"] == cohort["staging"]
        and len(examples) == totals["strict"]
        and {r["example_id"]: digest(r) for r in private["receipts"]}
        == {q["example_id"]: q["receipt_sha256"] for q in cohort["strict"]},
        "identity drift",
    )
    native_review = external_native_review(cohort)
    for source in private["sources"].values():
        require(
            offer["source_revisions"][source["origin"]] == source["revision"],
            "source review",
        )
        source_review.validate(
            native_review if native_review is not None else
            dict(origin=source["origin"], revision=source["revision"], license=source["grant"]),
            source["review"], sources[source["module"]], source["module"],
        )
    context = parser_map([q["row"] for q in cohort["strict"]], sources, reports)
    if native_review is not None and native_review.get("semantic_module_profile"):
        require(
            all("semantic_module" in report for report in context.values()),
            "missing original-module parser evidence",
        )
    for row in audits:
        row.update(
            rights=private["sources"][row["source_id"]]["review"]["license"],
            permitted_use=USE,
            split="quarantine",
            exclusion="consumer_subset_required",
        )
    if source_view:
        require(batch.startswith("e-source-"), "source batch identity")
        examples, audits, private["receipts"] = dense.project(
            examples, audits, private["receipts"]
        )
    for rows in (examples, audits, private["receipts"]):
        rows.sort(key=lambda r: r["example_id"])
    folder = root / batch
    folder.mkdir(mode=0o700, exist_ok=False)
    for fname, rows, cols in [
        ("examples.parquet", examples, fixture.EXAMPLE),
        ("audit.parquet", audits, fixture.AUDIT),
    ]:
        t = pa.Table.from_pylist(rows, schema=fixture.schema(cols))
        pq.write_table(t, folder / fname, compression="zstd")
        require(
            pq.ParquetFile(folder / fname).read().equals(t, check_metadata=True),
            "parquet drift",
        )
    write_json(folder / "evidence.json", private["receipts"])
    manifest = dict(
        schema="track-e/v1",
        batch_id=batch,
        kind="pilot",
        producer_commit=commit,
        supersedes=None,
        source_revisions={k: v["revision"] for k, v in private["sources"].items()},
        environment_pins=private["environments"],
        split_policy_id=SPLIT,
        exclusion_digest=screening["subset"],
        render_policy_id=dense.RENDER if source_view else intake.RENDER,
        counts=dict(
            source=len(examples) if source_view else 0,
            statement=0,
            proof=0 if source_view else len(examples),
            segment=0,
            transition=0,
            families=len({r["family_id"] for r in examples}),
        ),
        files=[
            dict(
                path=f,
                sha256=file_hash(folder / f),
                bytes=(folder / f).stat().st_size,
                rows=len(examples),
            )
            for f in fixture.FILES
        ],
    )
    write_json(folder / "manifest.json", manifest)
    h = file_hash(folder / "manifest.json")
    side = lineage(manifest, h, cohort, private, crosswalk_hash)
    write_json(root / (batch + ".rights.json"), side)
    write_json(
        root / (batch + ".parser.json"),
        dict(
            manifest=h,
            screening=offer["batch_id"],
            modules=context,
            profile="strict-prefix-outer-declValSimple-v1",
            uses=[],
        ),
    )
    return manifest
