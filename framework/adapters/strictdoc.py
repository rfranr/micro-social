"""Read the consumer's StrictDoc project into the framework's generic graph."""

from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from strictdoc.api import (
    Parallelizer, ProjectConfigLoader, SDocDocumentIterator, SDocNode,
    TraceabilityIndexBuilder,
)

from strictdoc.helpers.exception import StrictDocException

from framework.validation import Model, Relation


@dataclass
class DocumentGraph:
    model: Model
    metadata: dict
    schemas: dict


class NativeConformanceError(ValueError):
    """StrictDoc rejected the document graph before it could be queried."""


def read_model(root: Path) -> Model:
    """Load the conformance graph without extracting query metadata."""
    return _read(root, details=False).model


def read_document_graph(root: Path) -> DocumentGraph:
    """Load the same graph with authored fields and native grammar metadata."""
    return _read(root, details=True)


def _read(root: Path, *, details: bool) -> DocumentGraph:
    root = root.resolve()
    if not (root / "strictdoc_config.py").is_file():
        raise ValueError(f"No StrictDoc project configuration in {root}")
    with TemporaryDirectory() as output:
        try:
            config = ProjectConfigLoader.load(str(root), output)
        except (Exception, SystemExit) as exc:
            if not details:
                raise
            raise ValueError(f"Invalid StrictDoc configuration: {exc}") from exc
        config.dir_for_sdoc_cache = str(Path(output) / "cache")
        config.source_root_path = str(root)
        try:
            index = TraceabilityIndexBuilder.create(
                project_config=config, parallelizer=Parallelizer.create(False),
                skip_source_files=True,
            )
        except (StrictDocException, SystemExit) as exc:
            if not details:
                raise
            message = str(exc) if isinstance(exc, StrictDocException) else "see native diagnostics"
            raise NativeConformanceError(f"StrictDoc rejected the graph: {message}") from exc
        tree = index.document_tree
        types, roles, nodes, relations = set(), set(), {}, []
        metadata, schemas = {}, {}
        for grammar in tree.map_grammars_by_filenames.values():
            types.update(grammar.elements_by_type)
            for name, element in grammar.elements_by_type.items():
                outgoing = set()
                for relation in element.relations:
                    if relation.relation_type == "File":
                        continue
                    if relation.relation_type != "Parent" or not relation.relation_role:
                        raise ValueError("Only named Parent document roles are supported")
                    roles.add(relation.relation_role)
                    outgoing.add(relation.relation_role)
                if details:
                    schema = (
                        {field.title: field.required for field in element.fields},
                        sorted(outgoing),
                    )
                    definitions = schemas.setdefault(name, [])
                    if schema not in definitions:
                        definitions.append(schema)
        if not roles:
            raise ValueError("No named Parent roles found in project grammar")
        for document in tree.document_list:
            for node, _ in SDocDocumentIterator(document).all_content():
                if not isinstance(node, SDocNode) or not node.reserved_uid:
                    continue
                nodes[node.reserved_uid] = node.node_type
                if details:
                    owner = node.get_document()
                    meta = owner.meta if owner is not None else document.meta
                    path = (Path(meta.input_doc_full_path).relative_to(root).as_posix()
                            if meta is not None else None)
                    fields = {}
                    for name, entries in node.ordered_fields_lookup.items():
                        values = [field.get_text_value() for field in entries
                                  if field.is_document_origin()]
                        if values:
                            fields[name] = values[0] if len(values) == 1 else values
                    metadata[node.reserved_uid] = {
                        "title": node.reserved_title, "path": path, "fields": fields,
                    }
                for ref in node.relations:
                    if ref.ref_type == "File":
                        continue
                    if ref.ref_type != "Parent" or not ref.role:
                        raise ValueError("Only named Parent document references are supported")
                    relations.append(Relation(node.reserved_uid, ref.role, ref.ref_uid))
        return DocumentGraph(Model(types, roles, nodes, relations), metadata, schemas)
