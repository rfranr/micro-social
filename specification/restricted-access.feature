# @relation(RF-018, scope=range_start)
# @relation(RN-026, scope=range_start)
# @relation(DD-007, scope=range_start)
Feature: Optional local Social Space access
  Policies are snapshot data; configuration and ancestor policy composition are excluded.

  Scenario: Local policies distinguish eligibility from ownership and participation
    Given existing Social Spaces with absent, open and invitation-only policies
    And a user is an owner but has no accepted invitation
    When access eligibility is inspected
    Then absent and open policies permit access
    And invitation-only denies access without an accepted invitation
    And no participation or snapshot data changes

  Scenario: Direct and inherited owners manage user invitation lifecycle equally
    Given an existing invitation-only Social Space and direct and inherited owners
    When each owner issues a user invitation twice
    Then its status is pending and access is denied
    When the invited user accepts twice
    Then its status is accepted and access is allowed
    And issuing again preserves accepted status
    When either owner revokes twice
    Then the invitation is absent and access is denied
    And unrelated state and input snapshots remain unchanged

  Scenario: Reject unauthorized management missing spaces and invalid acceptance
    Given existing spaces and pending and absent user invitations
    When a non-owner manages an invitation or a space is missing
    Then a plain Error is thrown
    When a different user or automated actor attempts acceptance without their own invitation
    Then a plain Error is thrown
    And every rejected operation preserves the entire input state

  Scenario: Opaque user identities and local policy independence
    Given an existing space with an empty opaque user identity
    And an ancestor has an invitation-only policy
    When local policy is absent or open
    Then access is allowed regardless of ancestor policy
    And invitation issuance acceptance and revocation still work
    And other users spaces policies and ownership remain unchanged
# @relation(DD-007, scope=range_end)
# @relation(RN-026, scope=range_end)
# @relation(RF-018, scope=range_end)
