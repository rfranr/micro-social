Feature: Persistent thematic communities independent of events
  # @relation(RF-001, scope=range_start)
  # @relation(RF-003, scope=range_start)
  # @relation(DD-001, scope=range_start)
  Scenario: A thematic community can be created without events
    Given an empty community snapshot
    And a fresh caller-supplied identity indie and theme indie music
    And no events exist
    When the community is created
    Then inspecting indie returns theme indie music
    And the original snapshot is still empty

  Scenario: Adding another community preserves an eventless community
    Given an existing community indie with theme indie music
    And no events exist
    When a community cinema with theme film discussion is created
    Then inspecting indie still returns theme indie music
    And inspecting cinema returns theme film discussion
    And the original snapshot contains only indie

  Scenario: Observing a community does not depend on event context
    Given an existing community indie with theme indie music
    And a separate illustrative event context containing two events
    When the event context becomes empty without editing the community snapshot
    Then inspecting indie still returns theme indie music
    And repeated inspections do not change the community snapshot
  Scenario: Reject duplicate creation and missing community inspection
    Given an otherwise valid community snapshot including empty or opaque identities
    And a duplicate creation identity or a nonexistent inspection identity
    When that community operation is attempted
    Then a plain Error is thrown
    And the entire input state is unchanged
  # @relation(DD-001, scope=range_end)
  # @relation(RF-003, scope=range_end)
  # @relation(RF-001, scope=range_end)
