# @relation(RF-006, scope=range_start)
# @relation(RN-016, scope=range_start)
# @relation(RN-017, scope=range_start)
# @relation(RN-018, scope=range_start)
# @relation(RN-022, scope=range_start)
# @relation(DD-002, scope=range_start)
# @relation(DD-003, scope=range_start)
# @relation(DD-006, scope=range_start)
# @relation(DD-007, scope=range_start)
Feature: Explicit social-space participation and contextual capability eligibility
  Participation is separate from subscription, event interest, ownership and access eligibility.

  Scenario: Join an opened accessible space and repeat without change
    Given an opened space and a user currently eligible for access
    When the user joins the space twice
    Then the user-space pair exists exactly once
    And all other state and input snapshots remain unchanged

  Scenario: Reject joining a missing closed or inaccessible space
    Given a missing space, a closed space or a user without current access
    When the user attempts to join
    Then a plain Error is thrown
    And the entire input state remains unchanged

  Scenario: Leave an existing space and repeat without change
    Given an existing space with or without the user's participation
    When the user leaves the space
    Then only that participation pair is removed
    And repeated leave succeeds unchanged

  Scenario: Capability use requires participation access and effective capability
    Given an opened or closed space and its contextual capability hierarchy
    When capability use is checked for a user and capability
    Then it succeeds only when participation, current access and the effective capability all hold
    And owners receive no access bypass
    And rejected use preserves the entire input state

  Scenario: Access revocation blocks capability use without removing participation
    Given a participating user whose invitation is revoked
    When capability use is checked after revocation
    Then use is rejected immediately
    And participation remains unchanged

  Scenario: Participation is independent of subscriptions and event interest
    Given arbitrary subscription and event-interest relations
    When participation is joined or left
    Then those relations and all unrelated state remain unchanged
# @relation(DD-007, scope=range_end)
# @relation(DD-006, scope=range_end)
# @relation(DD-003, scope=range_end)
# @relation(DD-002, scope=range_end)
# @relation(RN-022, scope=range_end)
# @relation(RN-018, scope=range_end)
# @relation(RN-017, scope=range_end)
# @relation(RN-016, scope=range_end)
# @relation(RF-006, scope=range_end)
