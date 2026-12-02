@Checkout @Regression
Feature: Checkout
  As a customer with items in my cart
  I want to complete the checkout
  So that I can place my order

  Background:
    Given I am logged in as "standard_user"
    And I add product "Sauce Labs Backpack" to cart
    And I open the cart
    And I click checkout

  @Smoke @Positive @DataDriven @critical
  Scenario Outline: Complete an order as <firstName> <lastName>
    When I fill checkout information with "<firstName>" "<lastName>" "<zipCode>"
    And I continue to the overview
    Then I should be on the checkout overview page
    When I finish the order
    Then I should see the order confirmation
    And the confirmation message should contain "Thank you for your order"

    Examples:
      | firstName | lastName | zipCode |
      | John      | Doe      | 12345   |
      | Jane      | Smith    | 67890   |

  @Positive @DataDriven
  Scenario Outline: Complete an order with customer "<customer>" from the <source> data source
    When I fill checkout information for customer "<customer>" from the "<source>" data source
    And I continue to the overview
    And I finish the order
    Then I should see the order confirmation

    @Excel
    Examples: Excel
      | customer  | source |
      | customer3 | excel  |

    @CSV
    Examples: CSV
      | customer  | source |
      | customer4 | csv    |

    @Database
    Examples: Database
      | customer  | source   |
      | customer1 | database |

    @Redis
    Examples: Redis
      | customer  | source |
      | customer2 | redis  |

  @Negative @DataDriven
  Scenario Outline: Checkout form requires <missing>
    When I fill checkout information with "<firstName>" "<lastName>" "<zipCode>"
    And I continue to the overview
    Then I should see a checkout error containing "<message>"

    Examples:
      | missing     | firstName | lastName | zipCode | message                 |
      | first name  |           | Doe      | 12345   | First Name is required  |
      | last name   | John      |          | 12345   | Last Name is required   |
      | postal code | John      | Doe      |         | Postal Code is required |
      | all fields  |           |          |         | First Name is required  |

  @Positive
  Scenario: Overview shows correct totals
    When I fill checkout information with "John" "Doe" "12345"
    And I continue to the overview
    Then the overview should list 1 item
    And the item total should equal the sum of the product prices
    And the order total should equal item total plus tax

  @Positive
  Scenario: Cancel checkout and return to the cart
    When I cancel the checkout
    Then I should be on the cart page
    And the cart should list 1 item
