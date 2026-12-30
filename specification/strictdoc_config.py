from strictdoc.core.project_config import ProjectConfig


def create_config() -> ProjectConfig:
    return ProjectConfig(
        project_title="Micro-social specification workspace",
        project_features=["REQUIREMENT_TO_SOURCE_TRACEABILITY"],
        include_source_paths=["**.feature", "**.yaml"],
    )
