"""Synthetic controls for the offline FormalMath attribution audit."""

from hashlib import sha256
import unittest

from lean_corpus.track_e.formalmath_notices import audit, check_credit, closure


def text_record(value):
    data = value.encode()
    return dict(text=value, bytes=len(data), sha256=sha256(data).hexdigest())


def fixture():
    grant = text_record("sample terms")
    notice = text_record("sample notice")
    tool = text_record("tool license")
    dependency = text_record("dependency license")
    citation = text_record("cite this work")
    license_hash = grant["sha256"]
    root = dict(license="example", license_text=grant["text"], license_sha256=license_hash,
                notice_text=notice["text"], notice_sha256=notice["sha256"],
                attribution="demo/project", source_revision="version")
    credit = dict(source_sha256="source", disposition="example")
    review = dict(license="example", notice="adaptation", review="candidate",
                  sha256="source", upstream_path="Demo.lean", attribution=credit)
    module = dict(origin=root["attribution"], revision="version", path="Demo.lean",
                  root_grant=license_hash, root_notice=notice["sha256"],
                  source_sha256="source", file_review=review)
    member = dict(file="Demo.lean", row=0, source_sha256="source", attribution=credit.copy(),
                  notice="adaptation", modification="verbatim")
    terms = {"demo-LICENSE": b"sample terms", "demo-NOTICE": b"sample notice"}
    rights = dict(teacher=None, split="train", attribution=root["attribution"],
                  origin="https://github.com/demo/project", revision="version",
                  license="example", members=[member],
                  terms={k: sha256(v).hexdigest() for k, v in terms.items()})
    metadata = {"LICENSE": dependency, "CITATION.md": citation}
    package = dict(revision="v1", root_grant=dependency["sha256"],
                   root_and_nested_metadata=metadata)
    tool_docs = {"LICENSE": tool, "LICENSES": text_record("related licenses")}
    permissions = dict(uses=[], training_authorization=False, release_approved=False)
    source = dict(root_grant=root, source_modules={"Demo": module},
                  compiled_native_imports={"Demo": [dict(module="Lib")]},
                  dependencies={"package": package}, toolchain_notices=tool_docs,
                  **permissions)
    lib = dict(package="package", root_grant=dependency["sha256"], revision="v1",
               applicable_notice_hashes={k: v["sha256"] for k, v in metadata.items()})
    compiler = dict(package="Lean-toolchain",
                    root_notices={k: v["sha256"] for k, v in tool_docs.items()})
    graph = dict(module_source_and_compiled_edges={
        "Lib": dict(package="package", source=lib, imports=[dict(module="Core")]),
        "Core": dict(package="Lean-toolchain", source=compiler, imports=[]),
    }, **permissions)
    return rights, terms, source, graph


class NoticeCheck(unittest.TestCase):
    def setUp(self):
        self.rights, self.terms, self.source, self.graph = fixture()
        self.nodes = self.graph["module_source_and_compiled_edges"]

    def check(self):
        return audit("demo", self.rights, self.terms, self.source, self.graph)

    def test_valid(self):
        self.assertEqual(self.check(), dict(pairs=1, files=1, noticed_files=1, reached=3,
                                            external=2, package_grants=1, metadata_texts=2,
                                            toolchain_texts=2))

    def test_shared_import_counted_once(self):
        graph = {"A": [dict(module="C")], "B": [dict(module="C")], "C": []}
        self.assertEqual(closure(graph, {"A", "B"}), set(graph))

    def test_missing_transitive_module(self):
        del self.nodes["Core"]
        with self.assertRaisesRegex(ValueError, "missing import"):
            self.check()

    def test_omitted_notice(self):
        self.rights["members"][0]["notice"] = ""
        with self.assertRaisesRegex(ValueError, "file notice"):
            self.check()

    def test_omitted_root_document(self):
        del self.terms["demo-NOTICE"]
        with self.assertRaisesRegex(ValueError, "missing or extra"):
            self.check()

    def test_omitted_citation(self):
        del self.nodes["Lib"]["source"]["applicable_notice_hashes"]["CITATION.md"]
        with self.assertRaisesRegex(ValueError, "root metadata"):
            self.check()

    def test_corrupt_notice_text(self):
        self.source["toolchain_notices"]["LICENSES"]["text"] = "changed"
        with self.assertRaisesRegex(ValueError, "text digest"):
            self.check()

    def test_wrong_revision(self):
        self.nodes["Lib"]["source"]["revision"] = "other"
        with self.assertRaisesRegex(ValueError, "package revision"):
            self.check()

    def test_implicit_grant_rejected(self):
        self.graph["training_authorization"] = True
        with self.assertRaisesRegex(ValueError, "authorization"):
            self.check()

    def test_assistance_credit_binding(self):
        credit = dict(credit=dict(name="Helper"), origin="project", revision="version",
                      scope="code", source_packet="packet", readme_blob="blob")
        evidence = dict(origin="project", revision="version", root_grant="terms",
                        upstream_ai_assistance=dict(name="Helper"), source_scope="code",
                        source_packet="packet", direct_teacher_generation=None,
                        readmes={"README.md": dict(blob="blob", **text_record("By Helper"))})
        check_credit(credit, evidence, "project", "version", "terms")
        credit["scope"] = "all content"
        with self.assertRaisesRegex(ValueError, "assistance binding"):
            check_credit(credit, evidence, "project", "version", "terms")
