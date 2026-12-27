Feature: Set action status
  Scenario: T1 done to open
    Given an imported action with status "done"
    When I PATCH its status to "open"
    Then the response is 200 with status "open"
  Scenario: T2 done to open read back
    Given an imported action with status "done"
    When I PATCH its status to "open"
    Then the meeting lists the action with status "open"
  Scenario: T3 open to in progress
    Given an imported action with status "open"
    When I PATCH its status to "in progress"
    Then the response is 200 with status "in progress"
  Scenario: T4 in progress to done
    Given an imported action with status "in progress"
    When I PATCH its status to "done"
    Then the response is 200 with status "done"
    And the meeting lists the action with status "done"
  Scenario: T5 same status
    Given an imported action with status "done"
    When I PATCH its status to "done"
    Then the response is 200 with status "done"
  Scenario: T12 invalid status
    Given an imported action with status "open"
    When I PATCH its status to "blocked"
    Then the response is 422 naming the allowed statuses
  Scenario: T13 invalid status leaves status
    Given an imported action with status "open"
    When I PATCH its status to "blocked"
    Then the meeting lists the action with status "open"
  Scenario: T14 omitted status
    Given an imported action with status "open"
    When I PATCH with no status
    Then the response is 422 naming the allowed statuses
  Scenario: T15 empty status
    Given an imported action with status "open"
    When I PATCH its status to an empty string
    Then the response is 422 naming the allowed statuses
    And the meeting lists the action with status "open"
  Scenario: T19 unowned undated status change
    Given an imported action with status "open"
    When I PATCH its status to "done"
    Then the response is 200 with status "done"
  Scenario: T20 owner and due stay null
    Given an imported action with status "open"
    When I PATCH its status to "done"
    Then owner and due date are still null in the response and the meeting
  Scenario: T21 title and meeting unchanged
    Given an imported action with status "open"
    When I PATCH its status to "done"
    Then title and meeting are unchanged
  Scenario: T22 extra fields ignored
    Given an imported action with status "open"
    When I PATCH its status to "done" with extra owner and due fields
    Then the response is 200 with status "done"
    And owner and due date are still null in the response and the meeting
