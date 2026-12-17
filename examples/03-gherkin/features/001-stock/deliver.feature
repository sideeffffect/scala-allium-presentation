Feature: Deliveries

  @obligation:rule-success.Deliver
  Scenario: a delivery adds to the stock
    Given a product with 2 in stock
    When 3 are delivered
    Then the product has 5 in stock

  @obligation:rule-failure.Deliver.1
  Scenario: an empty delivery is rejected
    Given a product with 2 in stock
    When 0 are delivered
    Then it is rejected
    And the product has 2 in stock
