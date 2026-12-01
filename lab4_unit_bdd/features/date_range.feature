Feature: Date range parser
  As a user of the schedule service
  I want to validate dates and work with date ranges in YYYY-MM-DD format
  So that wrong input is rejected and ranges are calculated correctly

  Scenario: A regular calendar date is valid
    Given the date string "2026-03-15"
    When I validate the date string
    Then the date string is valid

  Scenario: A leap day exists only in a leap year
    Given the date string "2028-02-29"
    When I validate the date string
    Then the date string is valid

  Scenario Outline: Malformed or non-existent dates are rejected
    Given the date string "<value>"
    When I validate the date string
    Then the date string is not valid

    Examples:
      | value      |
      | 2026-02-29 |
      | 2026-13-01 |
      | 2026-01-00 |
      | 20260315   |
      | 2026-3-5   |
      | 2026/03/15 |
      | hello      |

  Scenario: An empty string is not a date
    Given the empty date string
    When I validate the date string
    Then the date string is not valid

  Scenario: Counting days inside one month
    Given the range from "2026-01-01" to "2026-01-31"
    When I count the days between the range boundaries
    Then the result is 30 days

  Scenario: The same day gives zero days
    Given the range from "2026-03-15" to "2026-03-15"
    When I count the days between the range boundaries
    Then the result is 0 days

  Scenario: The end date before the start date is an error
    Given the range from "2026-03-15" to "2026-03-14"
    When I count the days between the range boundaries
    Then a value error is raised

  Scenario: A date inside the range
    Given the range from "2026-03-01" to "2026-03-31"
    When I check whether "2026-03-15" is in the range
    Then the date is in the range

  Scenario: The boundaries of the range are inclusive
    Given the range from "2026-03-01" to "2026-03-31"
    When I check whether "2026-03-31" is in the range
    Then the date is in the range

  Scenario: A date outside the range
    Given the range from "2026-03-01" to "2026-03-31"
    When I check whether "2026-04-01" is in the range
    Then the date is not in the range
