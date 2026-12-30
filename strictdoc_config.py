from strictdoc.core.project_config import ProjectConfig


def create_config() -> ProjectConfig:
    return ProjectConfig(
        project_title="Micro-social specification workspace",
        project_features=["REQUIREMENT_TO_SOURCE_TRACEABILITY"],
        include_doc_paths=[
            "/requirements/functional.md",
            "/requirements/business-rules.md",
            "/decisions/003-capability-composition.md",
            "/decisions/004-contextual-ownership.md",
            "/decisions/001-event-centric-social.md",
            "/decisions/006-independent-user-relations.md",
            "/decisions/002-social-space.md",
            "/decisions/007-optional-access-policies.md",
        ],
        include_source_paths=[
            "/specification/capabilities.feature",
            "/specification/capabilities.yaml",
            "/specification/ownership.feature",
            "/specification/ownership.yaml",
            "/specification/restricted-access.feature",
            "/specification/restricted-access.yaml",
            "/specification/social-space-participation.feature",
            "/specification/social-space-participation.yaml",
            "/specification/communities.feature",
            "/specification/communities.yaml",
            "/specification/subscriptions.feature",
            "/specification/subscriptions.yaml",
            "/specification/event-interest.feature",
            "/specification/event-interest.yaml",
            "/specification/events.feature",
            "/specification/events.yaml",
            "/specification/scheduling.feature",
            "/specification/scheduling.yaml",
            "/specification/event-removal.feature",
            "/specification/event-removal.yaml",
            "/specification/social-spaces.feature",
            "/specification/social-spaces.yaml",
        ],
        exclude_doc_paths=["/experiments/**", "/build/**", "/.venv/**"],
        exclude_source_paths=["/experiments/**", "/build/**", "/.venv/**"],
    )
