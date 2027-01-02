"""Check native StrictDoc HTML relations in a fresh export, not Markdown links."""

import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from functools import cache
from html.parser import HTMLParser
from pathlib import Path

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
CAPABILITIES = (
    "specification/capabilities.feature",
    "specification/capabilities.yaml",
    "domain/capabilities.ts",
    "domain/capabilities.test.ts",
)
CONTEXT_REMOVAL = (
    "specification/ephemeral-context-removal.feature",
    "specification/ephemeral-context-removal.yaml",
    "domain/ephemeral-context-removal.ts",
    "domain/ephemeral-context-removal.test.ts",
    "specification/conformance/ephemeral-context-removal.cases.ts",
    "specification/conformance/ephemeral-context-removal.test.ts",
)


# Independent inventory of migrated edges, with reciprocal textual references
# (RF-006/RN-017 and RF-006/RN-018) counted once.
DOCUMENT_EDGES = """
RF-001 DD-001 DC-COMMUNITY
RF-002 DD-001 DD-006 DC-USER DC-COMMUNITY DC-SUBSCRIPTION
RF-003 DD-001 DC-COMMUNITY DC-EVENT
RF-004 VP-001 DC-ACTOR DC-EVENT DC-COMMUNITY
RF-005 DD-006 DC-USER DC-EVENT DC-EVENT-INTEREST
RF-006 DD-002 DD-003 DD-006 DD-007 RN-016 RN-022 DC-USER DC-SOCIAL-SPACE DC-PARTICIPATION DC-CAPABILITY
RF-007 DD-002 OQ-001 RN-023
RF-008 DD-002 DD-005
RF-009 DD-001
RF-010 DD-002 DC-EVENT
RF-011 DD-002 DC-EVENT DC-SOCIAL-SPACE
RF-012 DD-002 DC-ACTOR DC-SOCIAL-SPACE DC-CREATOR
RF-013 DD-002
RF-014 DD-003
RF-015 DD-004 RN-013 RN-014 RN-015 RN-024
RF-016 DD-005
RF-017 DD-006
RF-018 DD-007 RN-026
RF-019 DD-006 OQ-008
RN-001 DD-001 DD-002
RN-002 DD-001 DD-002
RN-003 DD-001
RN-004 DD-002
RN-005 DD-002
RN-006 DD-002
RN-007 DD-002
RN-008 DD-003
RN-009 DD-003
RN-010 DD-003
RN-011 DD-003
RN-012 DD-003
RN-013 DD-004
RN-014 DD-004
RN-015 DD-004
RN-016 DD-006
RN-017 DD-006 RF-006
RN-018 DD-006 RF-006
RN-019 DD-006
RN-020 DD-006
RN-021 DD-006
RN-022 DD-006
RN-023 DD-002 DD-006
RN-024 DD-004
RN-025 DD-005
RN-026 DD-007
RN-027 DD-007
SC-001 RN-001 RN-002 RN-003
SC-002 RF-013
SC-003 RN-004 RN-005 RN-006 RN-007 RN-011
SC-004 RN-009 RN-012 CAP-CHANGE CAP-INSPECT
SC-005 RN-012 CAP-CHANGE CAP-INSPECT
SC-006 RN-014 RN-015
SC-007 RN-024 RN-009
SC-008 RN-017 RN-018
SC-009 RN-020 RN-021 RN-022
SC-010 RF-003 RF-009
SC-011 RF-008 RN-025
SC-012 RN-026 OQ-006
DR-PLATFORM-COMMUNITY DC-PLATFORM DC-COMMUNITY
DR-COMMUNITY-EVENT DC-COMMUNITY DC-EVENT
DR-EVENT-SOCIAL-SPACE DC-EVENT DC-SOCIAL-SPACE
DR-USER-COMMUNITY DC-USER DC-COMMUNITY DC-SUBSCRIPTION
DR-USER-EVENT DC-USER DC-EVENT DC-EVENT-INTEREST
DR-USER-SOCIAL-SPACE DC-USER DC-SOCIAL-SPACE DC-PARTICIPATION
DR-NODE-OWNER DC-NODE DC-OWNER
DR-SOCIAL-SPACE-CREATOR DC-SOCIAL-SPACE DC-CREATOR
DR-NODE-CAPABILITY DC-NODE DC-CAPABILITY
CAP-INSPECT RF-014 DD-003 RN-009
CAP-CHANGE RF-014 DD-003 RN-009 RN-010 RN-011 RN-012
"""


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.uids = set()
        self.node_uid = None
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "sdoc-anchor" and attrs.get("data-uid"):
            self.node_uid = attrs["data-uid"]
            self.uids.add(self.node_uid)
        if tag == "a" and "href" in attrs:
            self.links.append((self.node_uid, attrs))

    def handle_endtag(self, tag):
        if tag == "sdoc-node":
            self.node_uid = None


def resolve(page, link):
    path, _, fragment = link["href"].partition("#")
    return ((page.parent / path).resolve() if path else page), fragment


class StrictDocTraceabilityTests(unittest.TestCase):
    def test_native_relations_in_both_directions(self):
        with tempfile.TemporaryDirectory() as output:
            subprocess.run(
                [str(Path(sys.executable).with_name("strictdoc")), "export", ".",
                 "--output-dir", output, "--no-parallelization"],
                cwd=ROOT, check=True,
            )
            html = Path(output) / "html"
            page = cache(Page)
            self.check_document_edges(html, page)
            self.check_domain_navigation(html)
            self.check_source_edges(html, page)
            for uid, document, artifacts in (
                ("RN-010", "requirements/business-rules.md", CAPABILITIES),
                ("RF-014", "requirements/functional.md", CAPABILITIES),
                ("RF-016", "requirements/functional.md", CONTEXT_REMOVAL),
                ("DD-005", "decisions/005-ephemerality.md", CONTEXT_REMOVAL),
            ):
                definition, = html.glob(f"*/{document}.html")
                self.assertIn(uid, page(definition).ids)
                forward = [resolve(definition, link) for owner, link in page(definition).links
                           if owner == uid and "requirement__link-file" in link.get("class", "").split()]
                for artifact in artifacts:
                    with self.subTest(uid=uid, artifact=artifact):
                        source = html / "_source_files" / f"{artifact}.html"
                        ranges = [fragment for path, fragment in forward
                                  if path == source and fragment.startswith(f"{uid}#")]
                        self.assertTrue(ranges, "Missing native file relation")
                        for fragment in ranges:
                            _, begin, end = fragment.split("#")
                            # StrictDoc's JS resolves this fragment to source line IDs.
                            self.assertIn(f"line-{begin}", page(source).ids)
                            self.assertIn(f"line-{end}", page(source).ids)
                        self.assertIn(
                            (definition, uid),
                            [resolve(source, link) for _, link in page(source).links
                             if link.get("title") == "Go to requirement in document"],
                            "Missing native backlink to the authoritative UID",
                        )

    def test_typed_grammar_rejects_malformed_nodes(self):
        grammar = (ROOT / "traceability.gra.md").read_text(encoding="utf-8")
        valid = (
            "# Fixture\n\n**Grammar**: @traceability\n\n"
            "## A functional obligation\n\n"
            "**Type**: FUNCTIONAL_REQUIREMENT \\\n"
            "**UID**: RF-TEST \\\n"
            "**Status**: Accepted\n\n"
            "The system shall accept a valid request.\n"
        )
        cases = {
            "valid": (valid, True),
            "missing UID": (valid.replace("**UID**: RF-TEST \\\n", ""), False),
            "missing status": (valid.replace("**Status**: Accepted", ""), False),
            "untyped node": (valid.replace("**Type**: FUNCTIONAL_REQUIREMENT \\\n", ""), False),
            "unknown field": (
                valid.replace("**Status**: Accepted", "**Status**: Accepted \\\n**Implementation**: leaked"),
                False,
            ),
            "wrong role": (
                valid.replace(
                    "**Status**: Accepted\n\n",
                    "**Status**: Accepted\n**Relations**:\n"
                    "- **Type**: `Parent` \\\n"
                    "  **ID**: `DD-TEST` \\\n"
                    "  **Role**: `Illustrates`\n\n",
                ) + "\n## Decision\n\n**Type**: DOMAIN_DECISION \\\n**UID**: DD-TEST \\\n"
                    "**Status**: Accepted\n\nDecide the contract.\n",
                False,
            ),
        }
        for name, (document, expected) in cases.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "traceability.gra.md").write_text(grammar, encoding="utf-8")
                (root / "fixture.md").write_text(document, encoding="utf-8")
                (root / "strictdoc_config.py").write_text(
                    'from strictdoc.core.project_config import ProjectConfig\n'
                    'def create_config():\n'
                    '    return ProjectConfig(grammars={"@traceability": "traceability.gra.md"})\n',
                    encoding="utf-8",
                )
                result = subprocess.run(
                    [str(Path(sys.executable).with_name("strictdoc")), "export", ".",
                     "--output-dir", str(root / "output"), "--no-parallelization"],
                    cwd=root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode == 0, expected,
                                 result.stdout + result.stderr)

    def check_domain_navigation(self, html):
        glossary, = html.rglob("docs/domain/glossary.md.html")
        soup = BeautifulSoup(glossary.read_text(encoding="utf-8"), "html.parser")
        toc = soup.select_one("#toc")
        self.assertIsNotNone(toc)

        # Verify the generated navigation hierarchy, not just the input Markdown.
        previous = None
        for uid in ("DC-PLATFORM", "DC-COMMUNITY", "DC-EVENT", "DC-SOCIAL-SPACE"):
            anchor = toc.select_one(f'a[href="#{uid}"]')
            self.assertIsNotNone(anchor, uid)
            self.assertIsNotNone(soup.find(id=uid))
            item = anchor.find_parent("li")
            if previous is not None:
                self.assertIs(item.find_parent("li"), previous)
            previous = item

        # User is deliberately separate from the governance tree.
        user = toc.select_one('a[href="#DC-USER"]')
        self.assertIsNotNone(user)
        self.assertNotIn(previous, user.find_parents("li"))

    def check_document_edges(self, html, page):
        definitions = {}
        forward, reverse = Counter(), Counter()
        for document in html.rglob("*.md.html"):
            for uid in page(document).uids:
                self.assertNotIn(uid, definitions)
                definitions[uid] = document
            for uid, link in page(document).links:
                classes = link.get("class", "").split()
                path, target = resolve(document, link)
                if "requirement__link-parent" in classes:
                    forward[(uid, (path, target))] += 1
                if "requirement__link-child" in classes:
                    reverse[(uid, (path, target))] += 1
        pairs = []
        for line in DOCUMENT_EDGES.strip().splitlines():
            uid, *targets = line.split()
            for target in targets:
                pairs.append((uid, target))
        for uid in {uid for pair in pairs for uid in pair}:
            self.assertIn(uid, definitions)
            self.assertIn(uid, page(definitions[uid]).ids)
        self.assertEqual(forward, Counter((uid, (definitions[target], target))
                                          for uid, target in pairs))
        self.assertEqual(reverse, Counter((target, (definitions[uid], uid))
                                          for uid, target in pairs))

    def check_source_edges(self, html, page):
        forward, reverse = set(), set()
        for document in html.rglob("*.md.html"):
            for uid, link in page(document).links:
                if "requirement__link-file" not in link.get("class", "").split():
                    continue
                source, fragment = resolve(document, link)
                target, begin, end = fragment.split("#")
                self.assertEqual(uid, target)
                self.assertIn(f"line-{begin}", page(source).ids)
                self.assertIn(f"line-{end}", page(source).ids)
                forward.add((document, uid, source))
        for source in (html / "_source_files").rglob("*.html"):
            for _, link in page(source).links:
                if link.get("title") == "Go to requirement in document":
                    document, uid = resolve(source, link)
                    self.assertIn(uid, page(document).ids)
                    reverse.add((document, uid, source))
        self.assertEqual(forward, reverse)


if __name__ == "__main__":
    unittest.main()
