# Warehouse demo

A tiny warehouse: products have a stock; deliveries add to it, shipments take from it.

- Scala 3, built with scala-cli. Run the tests with `scala-cli test .` in this directory.
- Allium specs live in `specs/NNN-name.allium` (language version 3). Check them with `allium check specs/`.
- Domain code is in `Warehouse.scala`: pure functions that return `Either[Rejected, Product]`.
- Tests are munit suites in `*.test.scala` files.
- Every test that covers an obligation of `allium plan` carries the munit tag `obligation:<id>`,
  for example `test("...".tag(new munit.Tag("obligation:rule-success.Ship")))`.
- `ObligationGateSuite.test.scala` is the scala-allium gate. Do not edit it, and never weaken or delete a test
  to make the gate pass.
- Test a top-level `invariant` with `com.chilipiper.allium.scalacheck.InvariantProperty`
  (munit-scalacheck `ScalaCheckSuite`, `property(...)`).
- Keep the code minimal. Do not add dependencies.
