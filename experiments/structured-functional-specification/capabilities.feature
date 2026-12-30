Feature: Hierarchical capability composition
  # @relation(RF-014, scope=range_start)
  # @relation(RN-009, scope=range_start)
  # @relation(RN-012, scope=range_start)
  # @relation(DD-003, scope=range_start)
  Scenario: A grandparent restriction suspends a social-space capability
    Given the hierarchy Platform > Community > Event > Social Space
    And the Platform catalog and every local selection contain only chat and map
    When the Community deselects map
    Then the Event and Social Space each have only chat effective
    And both descendant local selections still contain chat and map

  Scenario: Availability returns without reconfiguring descendants
    Given the hierarchy Platform > Community > Event > Social Space
    And the Platform catalog contains only chat and map
    And the Community selects only chat while both descendants retain chat and map
    And only chat is effective at the Event and Social Space
    When the Community selects map again
    Then chat and map are effective at the Event and Social Space
    And neither descendant local selection has changed
  # @relation(DD-003, scope=range_end)
  # @relation(RN-012, scope=range_end)
  # @relation(RN-009, scope=range_end)
  # @relation(RF-014, scope=range_end)
