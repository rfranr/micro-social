# Specification workspace

This directory owns Micro-social's structured specification, not M2. For artifact responsibilities and model validation, start with the [functional metamodel (M2)](../framework/metamodel/README.md) and [consumer adoption record](../docs/framework-adoption.md). Run `npm run validate:metamodel` for the actual model and `npm run test:metamodel` for metamodel fixtures; both are included in `npm run verify`.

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

[Relocated implementation evidence](implementation-evidence.md) preserves the former explicit implementation annotations from functional requirements, rules and decisions pending consolidation against the existing detailed verification records. This evidence is not normative functional content.

Authoritative requirements, business rules and open questions remain consolidated in `requirements/functional.md`, `requirements/business-rules.md` and `discovery/open-questions.md`. The functional documents link to these sources and retain historical approvals and verification evidence. StrictDoc uses the existing `@relation` markers in DSL, domain TypeScript and native conformance artifacts to generate bidirectional links. The root `strictdoc_config.py` controls the export scope.

Run `npm run verify` from the repository root. It includes `npm run test:traceability`, which generates a fresh HTML export and validates native file links and source backlinks, not Markdown links. For traceability changes, also run the [LSP protocol tests](../tooling/traceability-lsp/README.md#verification) and follow the [HTML navigation checks](../README.md#generate-specification-documentation). Finish with `git diff --check`. Gherkin is syntax-checked; executable acceptance evidence and limitations are recorded with each capability.
