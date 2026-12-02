@UIValidation @Regression
Feature: UI validation
  As a user
  I want every page to show its expected elements
  So that the shop is usable and consistent

  @Smoke @Positive
  Scenario: Login page shows all its elements
    Given I am on the SauceDemo login page
    Then I should see the login logo
    And I should see the username field
    And I should see the password field
    And I should see the login button
    And the browser title should be "Swag Labs"
    And the page URL should contain "saucedemo.com"

  @Positive
  Scenario: Products page shows all its elements
    Given I am logged in as "standard_user"
    Then I should see the page heading "Products"
    And the header should show the app logo, cart icon and menu button
    And I should see the product sort dropdown
    And the page URL should contain "inventory.html"

  @Positive
  Scenario: Cart page shows all its elements
    Given I am logged in as "standard_user"
    When I open the cart
    Then I should see the page heading "Your Cart"
    And I should see the continue shopping button
    And I should see the checkout button
    And the page URL should contain "cart.html"

  @Positive
  Scenario: Checkout pages have the right headings and URLs
    Given I am logged in as "standard_user"
    And I add product "Sauce Labs Backpack" to cart
    And I open the cart
    When I click checkout
    Then I should see the page heading "Checkout: Your Information"
    And the page URL should contain "checkout-step-one.html"
    When I fill checkout information with "John" "Doe" "12345"
    And I continue to the overview
    Then I should see the page heading "Checkout: Overview"
    And the page URL should contain "checkout-step-two.html"

  @Positive
  Scenario: Every product card is complete
    Given I am logged in as "standard_user"
    Then the page should list 6 products
    And every product should show a name, price, image and Add to cart button
    And every product image should have a valid source

  @Positive
  Scenario: Product details page shows all its elements
    Given I am logged in as "standard_user"
    When I open product "Sauce Labs Bike Light"
    Then I should see the product name "Sauce Labs Bike Light"
    And I should see the product description
    And I should see the product price
    And I should see the product image
    And I should see the Add to cart button on the details page
    And I should see the Back to products button

  @Positive
  Scenario: Header is consistent across pages
    Given I am logged in as "standard_user"
    Then the header should show the app logo, cart icon and menu button
    When I open the cart
    Then the header should show the app logo, cart icon and menu button
    When I continue shopping
    Then I should be redirected to the products page
    And the header should show the app logo, cart icon and menu button
