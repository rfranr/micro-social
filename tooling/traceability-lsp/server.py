"""Minimal source-based traceability LSP. stdout is reserved for JSON-RPC."""

import logging
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

from lsprotocol import types as lsp
from pygls.lsp.server import LanguageServer
from pygls.uris import to_fs_path

IDENTIFIER = r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*"
DEFINITION = re.compile(r"^\s*\*\*UID\*\*:\s*(?P<uid>" + IDENTIFIER + r")\s*\\?\s*$")
REFERENCE = re.compile(r"@relation\(\s*(?P<uid>" + IDENTIFIER + r")(?=\s*[,\)])")
SCOPES = {
    "requirements": {".md"},
    "decisions": {".md"},
    "domain": {".ts"},
    "specification": {".feature", ".yaml", ".yml"},
}
server = LanguageServer("traceability-lsp", "0.1.0")


def local_path(uri: str) -> Path | None:
    if urlparse(uri).scheme != "file":
        return None
    return Path(to_fs_path(uri)).resolve()


def project_root() -> Path | None:
    """Use initialization workspace folders, falling back to rootUri; never cwd."""
    folders = list(server.workspace.folders.values())
    uri = folders[0].uri if folders else server.workspace.root_uri
    return local_path(uri) if uri else None


def in_scope(root: Path, path: Path) -> bool:
    try:
        relative = path.relative_to(root)
    except ValueError:
        return False
    if (len(relative.parts) > 2 and relative.parts[0] == "specification"
            and relative.parts[1] == "conformance"):
        return path.suffix == ".ts"
    return len(relative.parts) > 1 and path.suffix in SCOPES.get(relative.parts[0], set())


@dataclass
class Occurrence:
    uid: str
    path: Path
    line: int
    start: int
    end: int
    declaration: bool
    excerpt: str = ""

    def location(self, texts: dict[Path, str]) -> lsp.Location:
        lines = texts[self.path].splitlines()
        codec = server.workspace.position_codec
        return lsp.Location(
            uri=self.path.as_uri(),
            range=lsp.Range(
                start=codec.position_to_client_units(lines, lsp.Position(self.line, self.start)),
                end=codec.position_to_client_units(lines, lsp.Position(self.line, self.end)),
            ),
        )


def snapshot(root: Path) -> tuple[dict[Path, str], list[Occurrence]]:
    """Re-read only relevant sources; open buffers override disk (including new files)."""
    texts = {}
    for directory in SCOPES:
        base = root / directory
        if not base.resolve().is_relative_to(root):
            continue
        for path in sorted(base.rglob("*")):
            if in_scope(root, path.resolve()) and path.is_file():
                try:
                    texts[path.resolve()] = path.read_text(encoding="utf-8")
                except (OSError, UnicodeError):
                    logging.warning("Cannot read traceability source: %s", path)
    for document in server.workspace.text_documents.values():
        path = local_path(document.uri)
        if path is not None and in_scope(root, path):
            texts[path] = document.source

    occurrences = []
    for path, text in sorted(texts.items()):
        lines = text.splitlines()
        declaration = path.suffix == ".md"
        pattern = DEFINITION if declaration else REFERENCE
        for number, line in enumerate(lines):
            for match in pattern.finditer(line):
                excerpt = ""
                if declaration:
                    end = number + 1
                    while end < len(lines) and not re.match(r"^#{1,6}\s|^\s*\*\*UID\*\*:", lines[end]):
                        end += 1
                    excerpt = "\n".join(lines[number:end]).strip()
                occurrences.append(Occurrence(
                    match["uid"], path, number, *match.span("uid"), declaration, excerpt
                ))
    return texts, occurrences


def query(params):
    root = project_root()
    path = local_path(params.text_document.uri)
    if root is None or path is None or not in_scope(root, path):
        return None
    texts, occurrences = snapshot(root)
    lines = texts.get(path, "").splitlines()
    position = params.position
    if not 0 <= position.line < len(lines):
        return None
    column = server.workspace.position_codec.position_from_client_units(lines, position).character
    selected = next((item for item in occurrences if item.path == path
                     and item.line == position.line and item.start <= column < item.end), None)
    return (root, texts, occurrences, selected) if selected else None


@server.feature(lsp.TEXT_DOCUMENT_DEFINITION)
def definition(params: lsp.DefinitionParams) -> list[lsp.Location]:
    if result := query(params):
        _, texts, occurrences, selected = result
        return [item.location(texts) for item in occurrences
                if item.uid == selected.uid and item.declaration]
    return []


@server.feature(lsp.TEXT_DOCUMENT_REFERENCES)
def references(params: lsp.ReferenceParams) -> list[lsp.Location]:
    if result := query(params):
        _, texts, occurrences, selected = result
        return [item.location(texts) for item in occurrences
                if item.uid == selected.uid
                and (not item.declaration or params.context.include_declaration)]
    return []


@server.feature(lsp.TEXT_DOCUMENT_HOVER)
def hover(params: lsp.HoverParams) -> lsp.Hover | None:
    if not (result := query(params)):
        return None
    root, texts, occurrences, selected = result
    definitions = [item for item in occurrences if item.uid == selected.uid and item.declaration]
    content = "\n\n".join(
        f"{item.path.relative_to(root).as_posix()}\n{item.excerpt}" for item in definitions
    ) if definitions else f"Unresolved traceability identifier: {selected.uid}"
    return lsp.Hover(
        contents=lsp.MarkupContent(kind=lsp.MarkupKind.PlainText, value=content),
        range=selected.location(texts).range,
    )


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    server.start_io()
