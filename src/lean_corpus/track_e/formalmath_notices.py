"""Check notice bindings for an already authenticated private FormalMath review.

The caller verifies the outer archives and exact evidence packets first. No
paths referenced by the payloads are opened here. Return aggregate coverage,
never a decision to train, redistribute, or admit additional records.
"""

from hashlib import sha256


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def check_text(entry):
    data = entry["text"].encode("utf-8")
    require(sha256(data).hexdigest() == entry["sha256"], "text digest mismatch")
    if "bytes" in entry:
        require(len(data) == entry["bytes"], "text size mismatch")
    return entry["sha256"]


def closure(imports, roots):
    """Find reachable modules once, rejecting every missing edge."""
    todo = list(roots)
    seen = set()
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        require(name in imports, "missing import binding")
        seen.add(name)
        todo.extend(edge["module"] for edge in imports[name])
    return seen


def check_dependency(node, grants, tools):
    source = node["source"]
    package = node["package"]
    require(source["package"] == package, "package identity mismatch")
    if package == "Lean-toolchain":
        require(source["root_notices"] == tools, "toolchain notice mismatch")
        return
    require(package in grants, "missing package grant")
    grant = grants[package]
    require(source["revision"] == grant["revision"], "package revision mismatch")
    terms = source["applicable_notice_hashes"]
    require(terms.get("LICENSE") == source["root_grant"] == grant["root_grant"],
            "package license mismatch")
    metadata = grant["root_and_nested_metadata"]
    for name in ("LICENSE", "NOTICE", "CITATION.md"):
        if name in metadata:
            require(name in terms, "missing root metadata")
    for name, value in terms.items():
        require(name in metadata and metadata[name]["sha256"] == value,
                "dependency notice mismatch")


def check_credit(credit, evidence, origin, revision, license_hash):
    readme = evidence["readmes"]["README.md"]
    check_text(readme)
    require(credit["credit"]["name"] and credit["credit"]["name"] in readme["text"],
            "credit absent from project readme")
    require(credit["origin"] == evidence["origin"] == origin
            and credit["revision"] == evidence["revision"] == revision
            and credit["readme_blob"] == readme["blob"]
            and credit["credit"] == evidence["upstream_ai_assistance"]
            and credit["scope"] == evidence["source_scope"]
            and credit["source_packet"] == evidence["source_packet"]
            and evidence["root_grant"] == license_hash
            and evidence["direct_teacher_generation"] is None,
            "upstream assistance binding mismatch")


def check_member(member, review, license_name):
    require(review["license"] == license_name and review["review"] == "candidate",
            "file license or scope mismatch")
    require(member["attribution"] == review["attribution"]
            and member["source_sha256"] == review["attribution"]["source_sha256"],
            "file attribution mismatch")
    require(member["notice"] == review["notice"], "file notice mismatch")
    require(bool(member["modification"]), "missing modification history")


def audit(stem, rights, terms, source, graph, credit=None):
    """Check a single frozen source against separately supplied producer evidence."""
    for packet in (source, graph):
        require(packet["uses"] == [] and packet["training_authorization"] is False
                and packet["release_approved"] is False, "unexpected authorization")
    require(rights["teacher"] is None and rights["split"] == "train", "unexpected use")
    require(bool(rights["origin"]) and bool(rights["revision"]), "unknown source")
    native = "source_modules" in source
    root = source["root_grant"]
    revision = rights["revision"]
    license_name = root["license"]
    require(license_name == rights["license"], "source license mismatch")
    required = {stem + "-LICENSE"}
    if native:
        required.add(stem + "-NOTICE")
    require(set(terms) == set(rights["terms"]) == required, "missing or extra terms")
    for name, data in terms.items():
        require(sha256(data).hexdigest() == rights["terms"][name], "term digest mismatch")
    license_hash = rights["terms"][stem + "-LICENSE"]
    if native:
        notice_hash = rights["terms"][stem + "-NOTICE"]
        require(root["source_revision"] == revision
                and root["license_sha256"] == license_hash
                and root["notice_sha256"] == notice_hash
                and root["license_text"].encode() == terms[stem + "-LICENSE"]
                and root["notice_text"].encode() == terms[stem + "-NOTICE"],
                "native terms mismatch")
        require("https://github.com/" + root["attribution"] == rights["origin"]
                and root["attribution"] == rights["attribution"], "origin mismatch")
    else:
        require(source["revision"] == revision and source["origin"] == rights["origin"]
                and check_text(root) == license_hash, "project terms mismatch")
        require(credit is not None, "missing credit evidence")
        check_credit(rights["upstream_ai_assistance"], credit, rights["origin"],
                     revision, license_hash)

    nodes = graph["module_source_and_compiled_edges"]
    imports = {name: node["imports"] for name, node in nodes.items()}
    if native:
        native_imports = source["compiled_native_imports"]
        require(native_imports.keys() == source["source_modules"].keys()
                and imports.keys().isdisjoint(native_imports), "native module drift")
        imports.update(native_imports)
    roots = set()
    noticed = set()
    for index, member in enumerate(rights["members"]):
        require(member["row"] == index, "member order mismatch")
        path = member["file"]
        require(path.endswith(".lean"), "missing Lean source")
        module_path = path if native else path.removeprefix("formal/")
        name = module_path[:-5].replace("/", ".")
        roots.add(name)
        if native:
            item = source["source_modules"][name]
            require(item["origin"] == root["attribution"]
                    and item["file_review"]["upstream_path"] == path
                    and item["file_review"]["sha256"] == member["source_sha256"]
                    and item["path"] == path and item["revision"] == revision
                    and item["root_grant"] == license_hash and item["root_notice"] == notice_hash
                    and item["source_sha256"] == member["source_sha256"],
                    "native file binding mismatch")
            review = item["file_review"]
        else:
            review = source["source_files"][path]
            item = nodes[name]["source"]
            require(item["package"] == "project" and item["relative"] == path
                    and item["revision"] == revision and item["root_grant"] == license_hash
                    and item["blob"] == review["git_blob"]
                    and item["source_sha256"] == review["source_sha256"] == member["source_sha256"],
                    "project file binding mismatch")
        check_member(member, review, license_name)
        if member["notice"]:
            noticed.add(path)

    require(roots, "empty source")
    scope = source if native else graph
    grants = scope["dependencies" if native else "dependency_grants"]
    tools = {k: check_text(v) for k, v in scope["toolchain_notices"].items()}
    require(set(tools) == {"LICENSE", "LICENSES"}, "incomplete toolchain terms")
    metadata = 0
    for grant in grants.values():
        files = grant["root_and_nested_metadata"]
        require(grant["root_grant"] == files["LICENSE"]["sha256"], "grant drift")
        for entry in files.values():
            check_text(entry)
            metadata += 1
    reached = closure(imports, roots)
    dependencies = set()
    for name in reached:
        if native and name in native_imports:
            item = source["source_modules"][name]
            require(item["revision"] == revision and item["root_grant"] == license_hash
                    and item["root_notice"] == notice_hash, "native import drift")
            continue
        node = nodes[name]
        if node["package"] == "project":
            require(not native and node["source"]["revision"] == revision
                    and node["source"]["root_grant"] == license_hash, "project import drift")
        else:
            check_dependency(node, grants, tools)
            dependencies.add(name)
    return dict(pairs=len(rights["members"]), files=len(roots), noticed_files=len(noticed),
                reached=len(reached), external=len(dependencies), package_grants=len(grants),
                metadata_texts=metadata, toolchain_texts=len(tools))
