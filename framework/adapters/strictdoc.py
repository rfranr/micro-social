"""Read the consumer's StrictDoc project into the framework's generic graph."""

from pathlib import Path
from tempfile import TemporaryDirectory

from strictdoc.api import (
    Parallelizer, ProjectConfigLoader, SDocDocumentIterator, SDocNode,
    TraceabilityIndexBuilder,
)

from framework.validation import Model, Relation


def read_model(root: Path) -> Model:
    """Use the pinned StrictDoc API and its project scope, not Markdown regex."""
    if not (root / "strictdoc_config.py").is_file():
        raise ValueError(f"No StrictDoc project configuration in {root}")
    with TemporaryDirectory() as output:
        config = ProjectConfigLoader.load(str(root.resolve()), output)
        config.dir_for_sdoc_cache = str(Path(output) / "cache")
        config.source_root_path = str(root.resolve())
        index = TraceabilityIndexBuilder.create(
            project_config=config, parallelizer=Parallelizer.create(False),
            skip_source_files=True,
        )
        tree = index.document_tree
        types, roles, nodes, relations = set(), set(), {}, []
        for grammar in tree.map_grammars_by_filenames.values():
            types.update(grammar.elements_by_type)
            for element in grammar.elements_by_type.values():
                for relation in element.relations:
                    if relation.relation_type == "File":
                        continue
                    if relation.relation_type != "Parent" or not relation.relation_role:
                        raise ValueError("Only named Parent document roles are supported")
                    roles.add(relation.relation_role)
        if not roles:
            raise ValueError("No named Parent roles found in project grammar")
        for document in tree.document_list:
            for node, _ in SDocDocumentIterator(document).all_content():
                if not isinstance(node, SDocNode) or not node.reserved_uid:
                    continue
                nodes[node.reserved_uid] = node.node_type
                for ref in node.relations:
                    if ref.ref_type == "File":
                        continue
                    if ref.ref_type != "Parent" or not ref.role:
                        raise ValueError("Only named Parent document references are supported")
                    relations.append(Relation(node.reserved_uid, ref.role, ref.ref_uid))
        return Model(types, roles, nodes, relations)
