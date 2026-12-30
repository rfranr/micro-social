Feature: Explicit completed-event removal
  # @relation(RF-007, scope=range_start)
  # @relation(RN-023, scope=range_start)
  Scenario: Remove an ended scheduled event and its interests
    Given a scheduled event with end 20, no associated social spaces, and interest relations
    When its removal is invoked with safe-integer reference time 20
    Then the event and only its interest relations are removed
    And communities, subscriptions, unrelated events, history and all other state remain unchanged
    And the input snapshot remains unchanged

  Scenario: Reject an ineligible event removal
    Given a missing or unscheduled event, an invalid or early reference time, or an associated social space
    When removal is invoked
    Then a plain Error is thrown
    And the entire input state remains unchanged
  # @relation(RN-023, scope=range_end)
  # @relation(RF-007, scope=range_end)
