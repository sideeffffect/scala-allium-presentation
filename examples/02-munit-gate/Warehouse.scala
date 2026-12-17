package stock

final case class Product(stock: Int)

enum Rejected:
  case NonPositiveQuantity(quantity: Int)
  case NotEnoughStock(stock: Int, quantity: Int)

/** The rules of specs/001-stock.allium, as pure functions. */
object Warehouse:
  def deliver(product: Product, quantity: Int): Either[Rejected, Product] =
    if quantity <= 0 then Left(Rejected.NonPositiveQuantity(quantity))
    else Right(product.copy(stock = product.stock + quantity))

  def ship(product: Product, quantity: Int): Either[Rejected, Product] =
    if quantity <= 0 then Left(Rejected.NonPositiveQuantity(quantity))
    else if product.stock < quantity then Left(Rejected.NotEnoughStock(product.stock, quantity))
    else Right(product.copy(stock = product.stock - quantity))
