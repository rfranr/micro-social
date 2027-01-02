# Restricted Access

## Restricted-access conformance

**Framework and approval:** v0.3 at `e10478a825399b9065e678391fb61d2d95aab101`, following `templates/functional-iteration.md`. [Review and explicit human approval](../../verification/reviews/restricted-access-review.md), [RF-018](../requirements/functional.md#rf-018), [RN-026](../requirements/business-rules.md#rn-026), [DD-007](../decisions/007-optional-access-policies.md), and remaining OQ-006 questions were reviewed before implementation. RN-027 remains Proposed. The approved bounded scope selects invitation-only rather than approval requests.

**Bidirectional trace:** authoritative requirement/rule/decision ↔ [domain contract](restricted-access.md#restricted-access-contract) ↔ [Gherkin](restricted-access.feature) / [CEL](restricted-access.yaml) ↔ [TypeScript](../../implementation/domain/restricted-access.ts) / [acceptance tests](../../implementation/domain/restricted-access.test.ts). The validator checks the three nested UID ranges across all four source artifacts, Gherkin syntax and all four scenario/test names. StrictDoc exports DD-007 and both specification files. Generated HTML links and destination files were checked in both directions for all six new UID/artifact relationships; no browser/editor integration is claimed.

| Approved behavior | Executable evidence |
|---|---|
| Absent/open/invitation-only local policies; no owner bypass or ancestor policy composition | Node matrix crosses three policy states and three invitation states with guests, local owners, inherited owners and creators. Ancestor invitation-only data does not restrict a locally open/absent space. Read-only inspection preserves all data and never creates participation. |
| Equal direct/inherited human/automated owner management | Every issuer/revoker pair among four effective owners exercises issue, accept and revoke with exact status/eligibility assertions. Composite-kind imposters, sibling owners and creators without ownership are rejected. |
| User self-acceptance; repeats and revocation | No target-user parameter exists on acceptance. Pending denies restricted access; acceptance grants it. Repeated issue/accept preserves state, including accepted status on reissue. Revocation removes pending or accepted entries; repeated revocation succeeds unchanged. Reissue starts pending again. |
| Missing targets and unauthorized operations | Actual calls throw the exact plain Error constructor; entire input snapshots and supplied actor data are checked unchanged. Acceptance by an uninvited user, a different uninvited user or a same-ID automated actor is rejected. Ownership-hierarchy membership alone does not establish a Social Space. |
| Boundaries and frames | Empty user/space/owner IDs, delimiter/Unicode identities, other users/spaces, policies, complete event/community/provenance, capabilities, ownership, subscription, interest and participation data are preserved. Removing the last invitation deletes the empty local bucket without affecting other spaces. |
| Independent actual-implementation conformance | Python derives authority from original hierarchy/owner data independently of TypeScript, then evaluates CEL over **2,160 actual observations: 360 eligibility inspections, 282 successful transitions (252 management calls and 30 self-acceptances), and 1,518 actual plain Error rejections**. Crosses policy/status/identity/space/actor/operation combinations. Full input/rejection frames and every non-target invitation are checked. |
| Predicate sensitivity, not rejection evidence | Deliberately changed inspection answers, error names, input/frame/other-invitation data and resulting statuses fail CEL, separately from actual invalid-operation checks. |

**Verification results:** `npm run verify` passes **65 Node tests, 33 specification tests and TypeScript 5.9.3 compilation**, retaining all prior slices. All **10 traceability-LSP regressions**, both environments' `pip check`, StrictDoc export (**8 documents, 18 sources**) and `git diff --check` pass. The initial verification exposed an incorrect expected enumeration count (336 vs. the independently calculated 282 transitions); the expected count was corrected, not implementation semantics. StrictDoc initially rejected nonconforming Implementation metadata and a missing paragraph separator in DD-007; existing metadata conventions were restored and export rerun successfully. Generated output is not committed.

**Status and limitations:** RF-018 and RN-026 are Implemented for this human-approved bounded contract. Explicit typed snapshots and the existing valid ownership hierarchy/owner sets are caller-supplied; no production boundary validates arbitrary malformed snapshots or authenticates actor identities. Readonly use remains an unverified caller obligation. Gherkin is parsed, not step-bound; finite tests and CEL observations are not formal proof. Policy configuration operations, approval requests, expiry, ancestor policy composition, storage and authentication are excluded. Invitation eligibility does not establish participation or enforce an application-wide entry gate. RN-027 stays Proposed and remaining OQ-006 questions stay open. No merge is authorized.


## Visibility and access — accepted feature direction (DD-007)

Visibility and access are independent, optional policy dimensions.

Candidate visibility: Public / Restricted.
Candidate access: Open / Approval / Invitation.
Candidate default: open/public.

Candidate composition: effective visibility is the intersection of ancestor and local visibility grants; effective access is the conjunction of applicable conditions. Descendants must not bypass ancestor restrictions. This precise composition, defaults, subject sets and owner bypass behavior require confirmation; the user approved optional restricted spaces and invitation/approval support, not all these details.

The subsequent [RF-018 bounded approval](../../verification/reviews/restricted-access-review.md#human-approved-continuation) selects only the local access contract below. The other candidates above remain unapproved; RN-027 remains Proposed.


## Restricted-access contract

[RF-018](../requirements/functional.md#rf-018), [RN-026](../requirements/business-rules.md#rn-026), [DD-007](../decisions/007-optional-access-policies.md) → [Gherkin](restricted-access.feature), [CEL](restricted-access.yaml), [TypeScript](../../implementation/domain/restricted-access.ts), [acceptance tests](../../implementation/domain/restricted-access.test.ts).

Policies are explicitly supplied local Social Space snapshot data: `open` or `invitation-only`; absence means open. `inspectAccessEligibility` returns true for open/absent policies or an accepted user invitation, otherwise false. Ownership never bypasses this test. Eligibility neither creates nor implies participation. No ancestor policy is consulted.

`issueInvitation` and `revokeInvitation` reuse effective ownership authority (composite actor kind/ID, direct and inherited equal). Issuance adds pending status only if absent, preserving accepted status on repeat. Revocation removes pending or accepted entries, and absent-entry revocation succeeds unchanged. `acceptInvitation` takes the accepting user actor, not a separate target: only that user's existing invitation may become accepted. Repeated acceptance succeeds unchanged. Automated actors may manage invitations as owners but cannot accept user invitations. Invitations may be managed for open as well as restricted spaces; only the local policy affects eligibility.

All operations reject missing spaces with plain `Error`; management rejects non-owners, and acceptance rejects automated actors or absent invitations with plain `Error`. No rejection mutates input. Successful transformations preserve complete inputs and all unrelated snapshot data; read-only inspection preserves everything. Pair uniqueness is structural in nested maps. Empty string IDs remain opaque valid IDs, consistent with existing identity types.

Callers supply typed, otherwise-valid snapshots, with existing space IDs mapped into the valid ownership hierarchy, valid explicit owner sets/policy/status values and readonly use. Authentication, runtime decoding and validation of arbitrary malformed snapshots are not provided; these inherited boundary assumptions are unverified, not claims of invalid-state rejection. See [review and coverage derivation](../../verification/reviews/restricted-access-review.md). Policy configuration, approval requests, expiry and ancestor composition are excluded; remaining OQ-006 questions remain open.




## Functional artifacts

[restricted-access.feature](restricted-access.feature) · [restricted-access.yaml](restricted-access.yaml)
