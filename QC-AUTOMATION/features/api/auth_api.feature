Feature: DummyJSON Authentication API
  Validate login, refresh, and protected resource access.

  Scenario: Successful login with valid credentials
    Given I have valid API credentials
    When I send a POST request to "/auth/login" with the credentials
    Then the response status code should be 200
    And the response should contain an "accessToken"
    And the response should contain a "refreshToken"
    And the response should contain "username" and "email"

  Scenario: Failed login with invalid credentials
    Given I have invalid API credentials
    When I send a POST request to "/auth/login" with the credentials
    Then the response status code should be 400
    And the response should contain "message"

  Scenario: Access protected resource with valid token
    Given I am authenticated with valid credentials
    When I send a GET request to "/auth/me"
    Then the response status code should be 200
    And the response should contain "username" and "email"

  Scenario: Access protected resource without token
    Given I am not authenticated
    When I send a GET request to "/auth/me"
    Then the response status code should be 401 or 403
    And the response should contain "message"

  Scenario: Refresh token successfully
    Given I am authenticated with valid credentials
    When I send a POST request to "/auth/refresh" with the refresh token
    Then the response status code should be 200
    And the response should contain a new "accessToken"
