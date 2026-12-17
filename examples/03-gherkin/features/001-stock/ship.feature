Feature: Shipments

  @obligation:rule-success.Ship
  Scenario: a shipment takes from the stock
    Given a product with 5 in stock
    When 3 are shipped
    Then the product has 2 in stock

  @obligation:rule-failure.Ship.1
  Scenario: an empty shipment is rejected
    Given a product with 5 in stock
    When 0 are shipped
    Then it is rejected

  @obligation:rule-failure.Ship.2
  Scenario: we cannot ship more than we have
    Given a product with 2 in stock
    When 3 are shipped
    Then it is rejected
    And the product has 2 in stock

  @obligation:invariant.NonNegativeStock
  Scenario: the stock is never negative
    Given any sequence of deliveries and shipments, from an empty stock
    Then the stock is never negative, from the start and after every step
