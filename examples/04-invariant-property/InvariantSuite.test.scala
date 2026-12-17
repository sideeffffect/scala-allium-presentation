package stock

import com.chilipiper.allium.model.ConstructName
import com.chilipiper.allium.scalacheck.{InvariantProperty, PropertyCheck}
import munit.{ScalaCheckSuite, Tag}
import org.scalacheck.{Gen, Prop}

/** `invariant NonNegativeStock`: must hold after EVERY rule, so one example is not enough. */
class InvariantSuite extends ScalaCheckSuite:
  enum Op:
    case Deliver(quantity: Int)
    case Ship(quantity: Int)

  /** The operations possible in a state: each generated from the current stock. */
  def operation(p: Product): Gen[Op] =
    Gen.oneOf(Gen.choose(-5, 20).map(Op.Deliver(_)), Gen.choose(-5, p.stock + 5).map(Op.Ship(_)))

  def nonNegativeStock(ship: (Product, Int) => Either[Rejected, Product]): Prop =
    def step(p: Product, op: Op): Product = op match
      case Op.Deliver(q) => Warehouse.deliver(p, q).getOrElse(p)
      case Op.Ship(q)    => ship(p, q).getOrElse(p)
    InvariantProperty(ConstructName("NonNegativeStock"))(Gen.const(Product(0)), operation, step)(_.stock >= 0)

  property("invariant NonNegativeStock".tag(new Tag("obligation:invariant.NonNegativeStock"))) {
    nonNegativeStock(Warehouse.ship)
  }

  test("the property catches a ship that forgets `requires: product.stock >= quantity`") {
    def buggyShip(p: Product, q: Int): Either[Rejected, Product] =
      if q <= 0 then Left(Rejected.NonPositiveQuantity(q)) else Right(p.copy(stock = p.stock - q))

    PropertyCheck.run("NonNegativeStock", nonNegativeStock(buggyShip)) match
      case Left(failed) => println(failed.getMessage)
      case Right(_)     => fail("the buggy ship was not caught")
  }
