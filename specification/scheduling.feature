Feature: Bounded future scheduling of incorporated events
  # @relation(RF-010, scope=range_start)
  Scenario: Schedule an incorporated event while retaining its provenance
    Given an unscheduled incorporated event with user or automated-agent provenance
    And safe integer UTC epoch millisecond instants reference 1000 start 1001 and end 1002
    When the event is scheduled with that interval and explicit reference
    Then the event retains its identity community description and actor provenance
    And its schedule contains exactly start 1001 and end 1002
    And other events communities and the input snapshot are unchanged

  Scenario: An existing schedule remains valid as reference time advances
    Given an event scheduled with reference 1000 start 1001 and end 1002
    And another unscheduled event in the same snapshot
    When the other event is scheduled with reference 2000 start 2001 and end 2002
    Then the earlier event and its original schedule are unchanged
    And no lifecycle transition or deletion occurs
    And communities and the input snapshot are unchanged

  Scenario: Incorporating another event preserves existing schedules
    Given an incorporated event scheduled with start 1001 and end 1002
    And an existing community and eligible actor with a fresh event identity
    When the actor incorporates the fresh event using the existing incorporation operation
    Then the existing event retains all its data including its schedule
    And the fresh event has no schedule and retains the requested provenance
    And communities and the input snapshot are unchanged
  Scenario: Reject invalid scheduling without changing any input state
    Given an otherwise valid snapshot containing unscheduled and scheduled events
    And a request with a missing or already scheduled target or a non-safe-integer temporal value
    And alternatively the request has a start at or before reference or an end at or before start
    When scheduling is attempted with that request
    Then a simple Error is thrown
    And the entire input snapshot and requested interval are unchanged
  # @relation(RF-010, scope=range_end)
