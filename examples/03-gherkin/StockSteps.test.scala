package stock

import com.chilipiper.allium.model.ConstructName
import com.chilipiper.allium.model.syntax.*
import com.chilipiper.allium.scalacheck.{InvariantProperty, PropertyCheck}
import io.cucumber.scala.{EN, ScalaDsl}
import org.scalacheck.Gen

/** Step definitions: the scenario states the claim, the step chooses the technique. */
class StockSteps extends ScalaDsl with EN:
  private var product = Product(0)
  private var rejected: Option[Rejected] = None

  private def apply(result: Either[Rejected, Product]): Unit =
    result.fold(r => rejected = Some(r), p => product = p)

  Given("""a product with {int} in stock""") { (n: Int) => product = Product(n) }
  When("""{int} are delivered""") { (n: Int) => apply(Warehouse.deliver(product, n)) }
  When("""{int} are shipped""") { (n: Int) => apply(Warehouse.ship(product, n)) }
  Then("""the product has {int} in stock""") { (n: Int) => assert(product == Product(n), product) }
  Then("""it is rejected""") { () => assert(rejected.nonEmpty, "not rejected") }

  // "For any sequence": a ScalaCheck property, run inside the step
  private enum Op:
    case Deliver(quantity: Int)
    case Ship(quantity: Int)

  private def step(p: Product, op: Op): Product = op match
    case Op.Deliver(q) => Warehouse.deliver(p, q).getOrElse(p)
    case Op.Ship(q)    => Warehouse.ship(p, q).getOrElse(p)

  private def operation(p: Product): Gen[Op] =
    Gen.oneOf(Gen.choose(-5, 20).map(Op.Deliver(_)), Gen.choose(-5, p.stock + 5).map(Op.Ship(_)))

  Given("""any sequence of deliveries and shipments, from an empty stock""") { () => () }
  Then("""the stock is never negative, from the start and after every step""") { () =>
    val name = ConstructName("NonNegativeStock")
    val prop = InvariantProperty(name)(Gen.const(Product(0)), operation, step)(_.stock >= 0)
    PropertyCheck.run(name.value, prop).orThrow
  }
