# @relation(RF-008, scope=range_start)
# @relation(RF-016, scope=range_start)
# @relation(DD-002, scope=range_start)
Feature: Explicit social-space context removal
  Scenario: RF-008 removes only target social-space context or rejects atomically
    Given a social space with local context state and no descendant hierarchy node
    When the caller removes that space
    Then only its space, participation, invitations, access policy, ownership and capability node are removed
    And the associated event, event interests, history and unrelated state remain unchanged

# @relation(DD-002, scope=range_end)
# @relation(RF-016, scope=range_end)
# @relation(RF-008, scope=range_end)
