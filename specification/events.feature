Feature: Bounded event incorporation with actor provenance
  # @relation(RF-004, scope=range_start)
  Scenario: A user incorporates an event without a social space
    Given an existing community indie with no events
    And an eligible user actor alice and a fresh event identity concert
    When alice incorporates concert into indie with opaque descriptive text
    Then concert retains that text and its indie community reference
    And its provenance records alice with kind user
    And no social space, ownership, authorization or schedule is established
    And all communities and the input snapshot are unchanged

  Scenario: An automated agent incorporates an event using the same transformation
    Given an existing community indie
    And an eligible automated agent collector and a fresh event identity concert
    When collector incorporates concert into indie with opaque descriptive text
    Then concert retains that text and its indie community reference
    And its provenance records collector with kind automated-agent
    And no social space, ownership, authorization or schedule is established
    And all communities and the input snapshot are unchanged

  Scenario: Incorporating another event preserves all existing event data
    Given existing communities indie and cinema
    And an event in indie with user provenance
    When an eligible automated agent incorporates a fresh event into cinema
    Then exactly the requested event is added with its description and provenance
    And the existing event retains its description, community reference and provenance
    And all communities and earlier snapshots are unchanged
  Scenario: Reject duplicate events and nonexistent communities
    Given an otherwise valid snapshot with empty or opaque event and community identities
    And a duplicate event identity or a nonexistent target community
    When event incorporation is attempted
    Then a plain Error is thrown
    And the entire input state and requested provenance are unchanged
  # @relation(RF-004, scope=range_end)
