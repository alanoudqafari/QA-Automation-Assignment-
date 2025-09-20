Feature: SDAIA website search
  As a visitor
  I want to search on the SDAIA website
  So that I can find relevant information

  Background:
    Given I am on the SDAIA home page

  @ui @positive
  Scenario Outline: Valid searches return results (and ideally relevant content)
    When I search for "<term>"
    Then I should see results
    And results may contain the query "<term>"

    Examples:
      | term        |
      | data        |
      | AI          |
      | SDAIA       |

  @ui @negative
  Scenario: Nonsense query shows no results or a message
    When I search for "zzzzqwerty-nohits"
    Then I should see a no results message or zero results

  @ui @edge
  Scenario: Empty search handled gracefully
    When I search for ""
    Then I should see either results or a validation message

  @ui @edge
  Scenario: Long query handled without crashing
    When I search for "artificial intelligence national data governance longlonglonglong"
    Then I should see either results or a validation message
