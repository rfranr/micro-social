"""Check native StrictDoc HTML relations in a fresh export, not Markdown links."""

import subprocess
import sys
import tempfile
import unittest
from functools import cache
from html.parser import HTMLParser
from pathlib import Path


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


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag == "a" and "href" in attrs:
            self.links.append(attrs)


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
            for uid, document, artifacts in (
                ("RN-010", "requirements/business-rules.md", CAPABILITIES),
                ("RF-014", "requirements/functional.md", CAPABILITIES),
                ("RF-016", "requirements/functional.md", CONTEXT_REMOVAL),
                ("DD-005", "decisions/005-ephemerality.md", CONTEXT_REMOVAL),
            ):
                definition, = html.glob(f"*/{document}.html")
                self.assertIn(uid, page(definition).ids)
                forward = [resolve(definition, link) for link in page(definition).links
                           if "requirement__link-file" in link.get("class", "").split()]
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
                            [resolve(source, link) for link in page(source).links
                             if link.get("title") == "Go to requirement in document"],
                            "Missing native backlink to the authoritative UID",
                        )


if __name__ == "__main__":
    unittest.main()
