Feature: Independent community subscriptions
  # @relation(RF-002, scope=range_start)
  # @relation(RN-003, scope=range_start)
  # @relation(RN-016, scope=range_start)
  # @relation(RN-022, scope=range_start)
  # @relation(DD-006, scope=range_start)
  Scenario: Subscribe to an eventless community without participation
    Given an existing community indie with no events
    And user alice has no subscriptions or participation
    When alice subscribes to indie
    Then inspecting the alice indie pair returns subscribed
    And the community and original subscription snapshot are unchanged
    And no participation, event interest or interaction authority is established

  Scenario: Repeated subscription succeeds without changing domain state
    Given alice is already subscribed to indie
    And other subscriptions exist
    When alice subscribes to indie again
    Then the operation succeeds with exactly one alice indie subscription
    And all communities and subscriptions are unchanged
    And the input snapshot is unchanged

  Scenario: Users and communities have independent subscriptions
    Given existing communities indie and cinema
    And alice is subscribed to indie
    When alice subscribes to cinema and bob subscribes to indie
    Then those three user community pairs are subscribed
    And bob is not subscribed to cinema
    And inspecting any pair changes no domain state
    And the communities and earlier snapshots are unchanged
  Scenario: Reject subscription operations for a nonexistent community
    Given an otherwise valid empty or populated subscription snapshot
    And a requested community that does not exist
    When subscription or membership inspection is attempted
    Then a plain Error is thrown
    And the entire input state is unchanged
    And an absent pair for an existing community still returns false
  # @relation(DD-006, scope=range_end)
  # @relation(RN-022, scope=range_end)
  # @relation(RN-016, scope=range_end)
  # @relation(RN-003, scope=range_end)
  # @relation(RF-002, scope=range_end)
