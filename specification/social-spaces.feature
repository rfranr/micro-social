Feature: Bounded social-space creation with identifiable provenance
  # @relation(RF-011, scope=range_start)
  # @relation(RN-006, scope=range_start)
  # @relation(RF-012, scope=range_start)
  # @relation(RN-004, scope=range_start)
  # @relation(RN-005, scope=range_start)
  # @relation(RN-007, scope=range_start)
  # @relation(DD-002, scope=range_start)
  Scenario: A human creates a space with independent creator provenance
    Given an existing event concert incorporated by an automated agent
    And an eligible human alice and a fresh space identity discussion
    When alice creates discussion associated with concert
    Then discussion records concert and creator alice with kind user
    And the event retains its original incorporation provenance
    And all communities, existing spaces and input snapshots are unchanged
    And no ownership, authority, participation or opening is established

  Scenario: An automatic actor creates a space using the same transformation
    Given an existing event concert incorporated by a human
    And an eligible platform agent and a fresh space identity discussion
    When the agent creates discussion associated with concert
    Then discussion records concert and the agent identity with kind automated-agent
    And all events, communities, existing spaces and input snapshots are unchanged
    And no automatic trigger or lifecycle behavior is established

  Scenario: Creating a space preserves existing social spaces and event data
    Given existing communities and events including an event with a schedule
    And existing social spaces including one associated with concert
    And an eligible creator and a fresh space identity discussion
    When the creator creates discussion associated with concert
    Then exactly the requested space is added with its creator provenance
    And every existing space and complete event and community record is preserved
    And all input snapshots are unchanged

  Scenario: Spaces sharing an event and creator retain distinct identities
    Given an existing event concert and an eligible creator
    And three fresh space identities first, second and third
    When that creator creates all three spaces associated with concert
    Then all three identities coexist even with identical creator provenance
    And each identity retains concert and the exact requested creator provenance
    And every earlier space, event, community and input snapshot is preserved

  Scenario: Creating spaces preserves associations and provenance across events
    Given existing events concert and screening including a scheduled event
    And existing spaces on both events with their own creator provenance
    When an eligible different creator creates a fresh space on concert
    Then the new space retains concert and its requested creator provenance
    And all earlier spaces retain their identities, event associations and creator provenance
    And all events, communities and input snapshots are preserved
  Scenario: Reject duplicate spaces and nonexistent events
    Given an otherwise valid snapshot containing zero or more spaces and scheduled or unscheduled events
    And a duplicate space identity or a nonexistent event
    When social-space creation is attempted
    Then a plain Error is thrown
    And the entire input state and creator provenance request are unchanged
  # @relation(DD-002, scope=range_end)
  # @relation(RN-007, scope=range_end)
  # @relation(RN-005, scope=range_end)
  # @relation(RN-004, scope=range_end)
  # @relation(RF-012, scope=range_end)
  # @relation(RN-006, scope=range_end)
  # @relation(RF-011, scope=range_end)
