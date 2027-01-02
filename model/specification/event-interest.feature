# @relation(RF-005, scope=range_start)
# @relation(RF-017, scope=range_start)
# @relation(RN-020, scope=range_start)
# @relation(RN-021, scope=range_start)
# @relation(RN-022, scope=range_start)
# @relation(DD-006, scope=range_start)
Feature: Independent event interest and event-specific following
  Expressing interest and following are one relation (approved OQ-017).

  Scenario: Follow an unscheduled event without other relations
    Given an existing unscheduled event without spaces or subscriptions
    When a user expresses interest
    Then inspection returns true for that pair
    And only that interest is added without changing the input

  Scenario: Repeated event interest succeeds unchanged
    Given an existing user-event interest
    When the user expresses interest again
    Then the operation succeeds unchanged
    And that pair remains unique

  Scenario: Users and events have independent interests
    Given two users and two existing events
    When each admissible interest is added
    Then inspection reflects exactly the requested pairs
    And all unrelated state and prior snapshots are preserved

  Scenario: Reject interest operations for nonexistent events
    Given a valid snapshot with no requested event
    When interest is added or inspected
    Then a plain Error is thrown
    And the entire input state is preserved

  Scenario: Opaque and empty identities remain distinct
    Given existing events with opaque identities including the empty string
    When users with opaque identities express interest
    Then pairs cannot collide through concatenation
    And absent pairs return false without changing state
# @relation(DD-006, scope=range_end)
# @relation(RN-022, scope=range_end)
# @relation(RN-021, scope=range_end)
# @relation(RN-020, scope=range_end)
# @relation(RF-017, scope=range_end)
# @relation(RF-005, scope=range_end)
