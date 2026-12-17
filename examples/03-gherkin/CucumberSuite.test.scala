package stock

/** Runs the scenarios of features/ with Cucumber. */
class CucumberSuite extends munit.FunSuite:
  test("the scenarios pass") {
    val args = Array("--glue", "stock", "--plugin", "summary", "--monochrome", "features")
    val status = io.cucumber.core.cli.Main.run(args, getClass.getClassLoader)
    assertEquals(status.toInt, 0)
  }
