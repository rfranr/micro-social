# Specification workspace

This directory owns Micro-social's structured specification, not M2. For artifact responsibilities and model validation, start with the [functional metamodel (M2)](../../framework/metamodel/README.md) and [consumer adoption record](../../verification/reviews/framework-adoption.md). Run `npm run validate:metamodel` for the actual model and `npm run test:metamodel` for metamodel fixtures; both are included in `npm run verify`.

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

- [event-removal.feature](event-removal.feature) · [event-removal.yaml](event-removal.yaml)
- [ephemeral-context-removal.feature](ephemeral-context-removal.feature) · [ephemeral-context-removal.yaml](ephemeral-context-removal.yaml)

## Relationship to verification

Authoritative requirements, business rules and open questions remain consolidated in [functional requirements](../requirements/functional.md), [business rules](../requirements/business-rules.md) and [open questions](../discovery/open-questions.md). The functional documents link to these sources and retain historical approvals and embedded evidence pending consolidation. Run or inspect verification in [verification/](../../verification/README.md); evidence is not normative functional content.
