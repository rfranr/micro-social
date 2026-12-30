from strictdoc.core.project_config import ProjectConfig


def create_config() -> ProjectConfig:
    return ProjectConfig(
        project_title="Structured functional specification experiment",
        project_features=["REQUIREMENT_TO_SOURCE_TRACEABILITY", "DIFF"],
        include_source_paths=["**.feature", "**.yaml"],
    )
