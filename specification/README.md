# Specification workspace

Functional contracts, decisions, scope boundaries and verification evidence are organized by the existing DSL filename:

- [capabilities.md](capabilities.md) · [capabilities.feature](capabilities.feature) · [capabilities.yaml](capabilities.yaml)
- [communities.md](communities.md) · [communities.feature](communities.feature) · [communities.yaml](communities.yaml)
- [subscriptions.md](subscriptions.md) · [subscriptions.feature](subscriptions.feature) · [subscriptions.yaml](subscriptions.yaml)
- [events.md](events.md) · [events.feature](events.feature) · [events.yaml](events.yaml)
- [scheduling.md](scheduling.md) · [scheduling.feature](scheduling.feature) · [scheduling.yaml](scheduling.yaml)
- [social-spaces.md](social-spaces.md) · [social-spaces.feature](social-spaces.feature) · [social-spaces.yaml](social-spaces.yaml)
- [event-interest.md](event-interest.md) · [event-interest.feature](event-interest.feature) · [event-interest.yaml](event-interest.yaml)
- [ownership.md](ownership.md) · [ownership.feature](ownership.feature) · [ownership.yaml](ownership.yaml)
- [restricted-access.md](restricted-access.md) · [restricted-access.feature](restricted-access.feature) · [restricted-access.yaml](restricted-access.yaml)
- [social-space-participation.md](social-space-participation.md) · [social-space-participation.feature](social-space-participation.feature) · [social-space-participation.yaml](social-space-participation.yaml)

## Shared verification guide

Authoritative requirements, business rules and open questions remain consolidated in `requirements/functional.md`, `requirements/business-rules.md` and `discovery/open-questions.md`. The functional documents link to these sources and retain historical approvals and verification evidence. StrictDoc source-range annotations in the DSL files and requirement backlinks provide bidirectional navigation; the root `strictdoc_config.py` remains the export configuration.

Run `npm run verify`, the existing traceability-LSP regression suite, and `.venv/bin/strictdoc export . --output-dir build/specification --no-parallelization`. Validate affected links and finish with `git diff --check`. Gherkin is syntax-checked; executable acceptance evidence and limitations are recorded with each capability.
