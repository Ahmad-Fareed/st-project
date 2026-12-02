@Login @Regression
Feature: User login
  As a SauceDemo customer
  I want to log in with my credentials
  So that I can browse and buy products

  Background:
    Given I am on the SauceDemo login page

  @Smoke @Positive @blocker
  Scenario: Standard user logs in successfully
    When I login with username "standard_user" and password "secret_sauce"
    Then I should be redirected to the products page
    And I should see the page heading "Products"

  @Positive @DataDriven
  Scenario Outline: Valid user "<username>" can log in
    When I enter username "<username>" and password "<password>"
    And I click the login button
    Then I should be redirected to the products page

    Examples:
      | username                | password     |
      | standard_user           | secret_sauce |
      | problem_user            | secret_sauce |
      | performance_glitch_user | secret_sauce |

  @Negative @DataDriven @critical
  Scenario Outline: Login is rejected - <case>
    When I enter username "<username>" and password "<password>"
    And I click the login button
    Then I should see an error message
    And the error message should contain "<message>"
    And I should remain on the login page

    Examples:
      | case            | username        | password       | message                              |
      | wrong password  | standard_user   | wrong_password | Username and password do not match   |
      | unknown user    | invalid_user    | secret_sauce   | Username and password do not match   |
      | empty username  |                 | secret_sauce   | Username is required                 |
      | empty password  | standard_user   |                | Password is required                 |
      | both empty      |                 |                | Username is required                 |
      | locked out user | locked_out_user | secret_sauce   | Sorry, this user has been locked out |

  @DataDriven @Excel
  Scenario Outline: Login outcome for "<username>" matches the expected result stored in Excel
    When I log in as "<username>" using credentials from the "excel" data source
    Then the login outcome should match the expected result for "<username>" in the "excel" data source

    Examples:
      | username                |
      | standard_user           |
      | locked_out_user         |
      | invalid_user            |
      | performance_glitch_user |

  @Positive
  Scenario: User can log out from the side menu
    When I login with username "standard_user" and password "secret_sauce"
    And I log out using the side menu
    Then I should be redirected to the login page
    And I should see the login logo
