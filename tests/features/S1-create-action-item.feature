Feature: Create an action item on a meeting
  Scenario: Valid create returns an open item
    Given a meeting and a current person
    When a valid action is posted without a status
    Then the response is 201 with the title owner name due date and status open

  Scenario: Created action is listed once under the meeting
    Given a meeting and a current person
    When a valid action is posted without a status
    Then the meeting contains exactly that one action owned by the person

  Scenario: Explicit open status is accepted
    Given a meeting and a current person
    When a valid action is posted with status open
    Then the response is 201 with status open

  Scenario: Past due date is accepted
    Given a meeting and a current person
    When an action with a past due date is posted
    Then the past due date is returned and retrievable unchanged

  Scenario: Missing owner is rejected
    Given a meeting and a current person
    When an action is posted without an owner
    Then the response is 422 with an error on owner_id and nothing is saved

  Scenario: Unknown owner is rejected
    Given a meeting and a current person
    When an action is posted with an unknown owner
    Then the response is 422 with an error on owner_id and nothing is saved

  Scenario: Departed owner is rejected
    Given a meeting and a departed person
    When an action is posted with the departed owner
    Then the response is 422 with an error on owner_id and nothing is saved

  Scenario: Missing due date is rejected
    Given a meeting and a current person
    When an action is posted without a due date
    Then the response is 422 with an error on due_date and nothing is saved

  Scenario: Non ISO due date is rejected
    Given a meeting and a current person
    When an action is posted with due date 30/06/2026
    Then the response is 422 with an error on due_date and nothing is saved

  Scenario: Impossible calendar date is rejected
    Given a meeting and a current person
    When an action is posted with due date 2026-02-30
    Then the response is 422 with an error on due_date and nothing is saved

  Scenario: Non open status is rejected
    Given a meeting and a current person
    When an action is posted with status done
    Then the response is 422 with an error on status and nothing is saved

  Scenario: Failed save after validation is atomic
    Given a meeting and a current person
    When the commit fails during a valid create
    Then a clear error response is returned and nothing is saved

  Scenario: Owner removed before save completes
    Given a meeting and a current person
    When the owner is removed before the save completes
    Then a clear error response is returned and nothing is saved

  Scenario: Missing title is rejected
    Given a meeting and a current person
    When an action is posted without a title
    Then the response is 422 with an error on title and nothing is saved

  Scenario: Empty title is rejected
    Given a meeting and a current person
    When an action is posted with an empty title
    Then the response is 422 with an error on title and nothing is saved

  Scenario: Whitespace title is rejected
    Given a meeting and a current person
    When an action is posted with a whitespace title
    Then the response is 422 with an error on title and nothing is saved
