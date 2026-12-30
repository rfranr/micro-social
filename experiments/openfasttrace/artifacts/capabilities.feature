# Experimental examples of accepted DD-003 semantics only.
# SC-004/005 are source illustrations, not promoted to approved requirements.
Feature: Hierarchical capability composition

  @id:scn~intersection~1
  # Covers: rule~RN-009~1, rule~RN-010~1
  Scenario: Restriction applies to a locally selected capability
    Given Map is locally selected at a descendant and effective at its ancestors
    When its immediate parent no longer has Map effective
    Then Map is not effective at the descendant

  @id:scn~suspend~1
  # Covers: rule~RN-009~1, rule~RN-012~1
  Scenario: Suspension preserves an existing selection
    Given Map is locally selected at a descendant and effective at its ancestors
    When an ancestor disables Map
    Then Map is not effective at the descendant
    And its local selection of Map is preserved

  @id:scn~restore~1
  # Covers: rule~RN-012~1
  Scenario: Restoration respects remaining restrictions
    Given a previously effective Map selection suspended only by an ancestor restriction
    When that restriction is removed and other constraints allow Map
    Then the preserved selection can be effective again
