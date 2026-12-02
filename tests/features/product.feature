@Product @Regression
Feature: Product catalogue and cart
  As a logged-in customer
  I want to browse, sort and pick products
  So that I can choose what to buy

  Background:
    Given I am logged in as "standard_user"

  @Positive @DataDriven
  Scenario Outline: Sort products by <option>
    When I sort products by "<option>"
    Then the products should be sorted by <field> in <direction> order

    Examples:
      | option              | field | direction  |
      | Price (low to high) | price | ascending  |
      | Price (high to low) | price | descending |
      | Name (A to Z)       | name  | ascending  |
      | Name (Z to A)       | name  | descending |

  @Positive @Database
  Scenario: Product details page matches the product database
    When I open product "Sauce Labs Backpack"
    Then I should be on the product details page
    And the product details should match the "database" record for "Sauce Labs Backpack"
    And I should see the product image

  @Smoke @Positive
  Scenario: Add a single product to the cart
    When I add product "Sauce Labs Backpack" to cart
    Then the cart badge should show 1 item
    And product "Sauce Labs Backpack" should show the "Remove" button

  @Positive
  Scenario: Add several products listed in a data table
    When I add the following products to cart:
      | Sauce Labs Backpack     |
      | Sauce Labs Bike Light   |
      | Sauce Labs Bolt T-Shirt |
    Then the cart badge should show 3 items
    And the cart should contain exactly those products

  @Positive
  Scenario: Remove a product from the products page
    Given I add product "Sauce Labs Backpack" to cart
    When I remove product "Sauce Labs Backpack" from cart
    Then the cart badge should not be displayed
    And product "Sauce Labs Backpack" should show the "Add to cart" button

  @Positive
  Scenario: Add a product from its details page
    When I open product "Sauce Labs Fleece Jacket"
    And I click Add to cart on the details page
    Then the cart badge should show 1 item
    And the details page should show the Remove button

  @Positive
  Scenario: Return to the product list from a details page
    When I open product "Sauce Labs Onesie"
    And I click Back to products
    Then I should be redirected to the products page
