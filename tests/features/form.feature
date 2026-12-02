@Form @Regression
Feature: Form validation
  As a user
  I want clear validation messages on forms
  So that I can correct my mistakes

  Background:
    Given I am on the SauceDemo login page

  @Negative
  Scenario: Login form requires a username
    When I leave the username field empty
    And I enter password "secret_sauce"
    And I click the login button
    Then I should see an error message
    And the error message should contain "Username is required"

  @Negative
  Scenario: Login form requires a password
    When I enter username "standard_user"
    And I leave the password field empty
    And I click the login button
    Then I should see an error message
    And the error message should contain "Password is required"

  @Negative
  Scenario: Checkout form reports each missing field in turn
    Given I am logged in as "standard_user"
    And I add product "Sauce Labs Backpack" to cart
    And I open the cart
    And I click checkout
    When I continue to the overview
    Then I should see a checkout error containing "First Name is required"
    When I enter first name "John"
    And I continue to the overview
    Then I should see a checkout error containing "Last Name is required"
    When I enter last name "Doe"
    And I continue to the overview
    Then I should see a checkout error containing "Postal Code is required"
    When I enter postal code "12345"
    And I continue to the overview
    Then I should be on the checkout overview page

  @Positive
  Scenario: Error message stays until the user dismisses it
    When I enter username "invalid_user" and password "wrong_password"
    And I click the login button
    Then I should see an error message
    When I clear the username and password fields
    Then the error message should still be displayed
    When I dismiss the error message
    Then the error message should not be displayed
