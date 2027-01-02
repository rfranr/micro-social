# @relation(RF-008, scope=range_start)
# @relation(RF-016, scope=range_start)
# @relation(DD-002, scope=range_start)
# @relation(DD-005, scope=range_start)
Feature: Explicit social-space context removal
  Scenario: RF-008 removes only target social-space context or rejects atomically
    Given a social space with local context state and no descendant hierarchy node
    When the caller removes that space
    Then only its space, participation, invitations, access policy, ownership and capability node are removed
    And only unique current participants receive an atomic aggregate removed-space count increment
    And the associated event, event interests and unrelated state remain unchanged

  Scenario: RF-016 counts only current participants across sequential removals
    Given individual summaries containing only user IDs and nonnegative safe-integer counts
    When spaces are removed sequentially and a user leaves before a removal
    Then only users still participating at each removal are counted
    And repeated removal or overflow rejects preserving the entire input

# @relation(DD-005, scope=range_end)
# @relation(DD-002, scope=range_end)
# @relation(RF-016, scope=range_end)
# @relation(RF-008, scope=range_end)
