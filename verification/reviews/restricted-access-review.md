# RF-018 bounded restricted-access review

Framework: Beyond Codegen Framework v0.3, `e10478a825399b9065e678391fb61d2d95aab101`; `templates/functional-iteration.md`. Base: `origin/main` at `79d2a1c`.

## Human-approved continuation

The human explicitly approved local Social Space policies `open` and `invitation-only`, with an absent policy meaning open. Policies are supplied snapshot data; configuration operations are excluded. Invitations target users, not automated actors. Direct and inherited owners have equal issuance/revocation authority. Users accept only their own invitations. Repeated issuance and acceptance are idempotent. Revocation removes pending invitations or accepted access; repeated revocation succeeds unchanged. Owners have no implicit access bypass. Eligibility does not establish participation.

Unauthorized management, missing spaces and acceptance without an invitation throw plain `Error`, preserving input state. Approval requests, expiry, ancestor policy composition and authentication are excluded. RN-027 remains Proposed. Remaining OQ-006 questions remain open.

## Impact and bounded model

Existing `SocialSpaceId`, `SocialSpace`, `UserId`, composite `Owner` and `OwnershipSnapshot` are reused. Existing ownership inspection already computes direct/inherited authority without creator-based authority. `hasLocalConfigurationAuthority` is reused for invitation management; no change to capability or ownership operations is needed. No existing implementation supplies invitation state or access eligibility.

`AccessSnapshot` combines the existing space collection and ownership projection with explicit local policy and invitation maps. The same space identity addresses the ownership hierarchy. Invitation keys are `(spaceId, userId)` represented by nested maps, with `pending` or `accepted` values. No invitation object ID, timestamps, account model, automatic trigger, participation state or storage is introduced. Issuing an accepted invitation preserves accepted status. Management and acceptance are policy-independent: invitations may exist for open spaces; they do not restrict otherwise open eligibility. This follows the approved optional local restriction rather than inventing a restriction on invitation issuance.

## Contract and acceptance derivation

See [domain contract](../../model/specification/restricted-access.md#restricted-access-contract), [Gherkin](../../model/specification/restricted-access.feature), [CEL](../../model/specification/restricted-access.yaml) and [implementation/tests](../../implementation/domain/restricted-access.test.ts).

- Inspect: existing space; eligibility is open/absent policy OR accepted invitation. Pending/absent invitations do not permit invitation-only access, including for owners. Read-only.
- Issue: existing space and effective owner; add pending iff absent. Preserve accepted/pending entries on repeat.
- Accept: existing space, user actor and invitation under that actor's own user ID; set accepted, idempotently. There is deliberately no separate target-user argument.
- Revoke: existing space and effective owner; remove only target user's entry, regardless of status; repeat unchanged.
- Every rejection preserves the whole input, and every success preserves all unrelated data, input snapshots and request actors. Space existence is checked before authority or invitation processing.
- Boundaries include empty opaque IDs, kind collisions, multiple owners, inheritance, unrelated/sibling owners, open/absent/restricted policies, pending/accepted/absent entries, revocation/reissue cycles and missing spaces.

The input is a typed domain snapshot, not an untrusted JSON boundary. Valid ownership trees, owner collections, policy/status values, user identities and readonly use are supplied by the snapshot caller, as in the reused ownership contract. There is no production adapter establishing those assumptions; malformed trees, forged identities and arbitrary runtime type violations remain unverified limitations, not validated rejection claims. Authentication is explicitly excluded. No new caller precondition replaces the approved operation rejection checks.

## Readiness and limits

The human-approved behavior above is sufficient for this bounded implementation. Gherkin is parsed and scenario names are linked to Node acceptance tests, not executed through step bindings. CEL checks serialized actual implementation outcomes independently of the TypeScript assertions; it is not formal verification. Verification evidence will be recorded in `model/specification/README.md`. No approval of RN-027, merge, or broader policy behavior is implied.
