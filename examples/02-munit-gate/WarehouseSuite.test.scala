package stock

import munit.Tag

/** Ordinary munit tests. The tag `obligation:<id>` says which obligation a test covers. */
class WarehouseSuite extends munit.FunSuite:
  private def obligation(id: String) = new Tag(s"obligation:$id")

  test("a delivery adds to the stock".tag(obligation("rule-success.Deliver"))) {
    assertEquals(Warehouse.deliver(Product(2), 3), Right(Product(5)))
  }

  test("an empty delivery is rejected".tag(obligation("rule-failure.Deliver.1"))) {
    assertEquals(Warehouse.deliver(Product(2), 0), Left(Rejected.NonPositiveQuantity(0)))
  }

  test("a shipment takes from the stock".tag(obligation("rule-success.Ship"))) {
    assertEquals(Warehouse.ship(Product(5), 3), Right(Product(2)))
  }

  test("an empty shipment is rejected".tag(obligation("rule-failure.Ship.1"))) {
    assertEquals(Warehouse.ship(Product(5), -1), Left(Rejected.NonPositiveQuantity(-1)))
  }

  test("we cannot ship more than we have".tag(obligation("rule-failure.Ship.2"))) {
    assertEquals(Warehouse.ship(Product(2), 3), Left(Rejected.NotEnoughStock(2, 3)))
  }
