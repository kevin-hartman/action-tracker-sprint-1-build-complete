Feature: Open a meeting and see its actions
  Scenario: Open meeting returns its owned dated action
    Given a meeting seeded with an owned dated action
    When the organizer opens the meeting
    Then the response is 200 with the meeting and that action's title owner name due date and status

  Scenario: Open meeting returns only its own actions
    Given a meeting seeded with several actions and another meeting with an action
    When the organizer opens the meeting
    Then the response lists every one of its actions and none from the other meeting

  Scenario: Unknown meeting id returns 404
    Given an id that matches no meeting
    When the organizer opens the meeting
    Then the response is 404 with an error body

  Scenario: Unowned action has a null owner name
    Given a meeting seeded with an action whose owner is null
    When the organizer opens the meeting
    Then the action has a null owner name

  Scenario: Undated action has a null due date
    Given a meeting seeded with an action that has no due date
    When the organizer opens the meeting
    Then the action has a null due date

  Scenario: Departed owner action has a null owner name
    Given a meeting seeded with an action whose owner matches no people row
    When the organizer opens the meeting
    Then the action has a null owner name and the meeting is intact

  Scenario: Unreachable database returns a clear error
    Given a meeting seeded with an owned dated action
    When the organizer opens the meeting and the database is unreachable
    Then the response is 503 with a clear error and no partial meeting
