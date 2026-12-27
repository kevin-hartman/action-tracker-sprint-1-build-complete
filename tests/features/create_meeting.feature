Feature: Create meeting save failure
  Scenario: Failed commit returns a clear error
    Given a valid meeting title and date
    When the organizer posts it and the commit fails
    Then the response is a 5xx with a non-empty error message

  Scenario: Failed commit returns no created meeting
    Given a valid meeting title and date
    When the organizer posts it and the commit fails
    Then the response body carries no created meeting id
