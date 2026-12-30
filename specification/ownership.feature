# @relation(RF-015, scope=range_start)
# @relation(RN-013, scope=range_start)
# @relation(RN-014, scope=range_start)
# @relation(RN-015, scope=range_start)
# @relation(RN-024, scope=range_start)
# @relation(DD-004, scope=range_start)
Feature: Explicit multiple owners with inherited local configuration authority
  Actor identity is kind plus actorId; creator provenance assigns no ownership.
  Otherwise valid hierarchies, nonempty direct owner sets and admissible edits
  are unverified caller obligations, not runtime validation guarantees.

  Scenario: Multiple direct and ancestral owners have equal local authority
    Given a valid hierarchy with human and automated direct and ancestor owners
    When ownership is inspected and each effective owner edits a local selection
    Then authority is exactly the union along the root-to-target path
    And each owner can make the same admissible local edit
    And all ownership and unrelated state remain unchanged

  Scenario: Reject upward sibling and unrelated configuration attempts
    Given owners of descendants and a separate sibling subtree
    When they attempt edits outside their owned subtree
    Then each edit throws a plain Error
    And the entire input state and request are preserved

  Scenario: Actor kind collisions never grant authority
    Given explicit owners with opaque actor IDs
    When an actor with an equal ID but different kind attempts an edit
    Then a plain Error is thrown
    And inspection reports no authority for that actor
    And the entire input state is preserved

  Scenario: Creator provenance does not assign ownership
    Given a human or automated creator who is not an explicit or inherited owner
    When the creator attempts to edit local capabilities
    Then a plain Error is thrown
    And creator provenance and the entire input state are preserved
    And creation has established no ownership

  Scenario: Inherited ownership never overrides capability restrictions
    Given an ancestor restricting a retained descendant selection
    When a direct or inherited owner edits the descendant selection admissibly
    Then the ancestor restriction still bounds effective capabilities
    And descendant configuration and other branches are preserved

  Scenario: Missing targets reject ownership operations without mutation
    Given a missing node in an otherwise valid snapshot or empty hierarchy
    When ownership inspection membership or an owner-aware edit is requested
    Then a plain Error is thrown
    And the entire input state and request are preserved

  Scenario: Ownership boundaries use composite set semantics
    Given a root and deep leaf with repeated owner pairs and opaque empty IDs
    When direct and effective ownership are inspected repeatedly
    Then each composite pair appears once with no upward propagation
    And absent membership returns false on existing nodes
    And the snapshot remains unchanged
# @relation(DD-004, scope=range_end)
# @relation(RN-024, scope=range_end)
# @relation(RN-015, scope=range_end)
# @relation(RN-014, scope=range_end)
# @relation(RN-013, scope=range_end)
# @relation(RF-015, scope=range_end)
