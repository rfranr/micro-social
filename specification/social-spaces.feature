Feature: Bounded social-space creation with identifiable provenance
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
  # @relation(DD-002, scope=range_end)
  # @relation(RN-007, scope=range_end)
  # @relation(RN-005, scope=range_end)
  # @relation(RN-004, scope=range_end)
  # @relation(RF-012, scope=range_end)
