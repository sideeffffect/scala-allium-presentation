package stock

import java.nio.file.Paths

import com.chilipiper.allium.cli.{AlliumCli, Release}
import com.chilipiper.allium.gate.ObligationGate
import com.chilipiper.allium.model.{Problem, SpecName}
import com.chilipiper.allium.model.syntax.*
import com.chilipiper.allium.munit.MunitCoverage

/** Fails when an obligation of `allium plan` has no test. */
class ObligationGateSuite extends munit.FunSuite:
  private lazy val gate =
    val root = ObligationGate.findRoot(Paths.get("")).orThrow
    val cache = Paths.get(sys.props("user.home"), ".cache", "allium-cli")
    ObligationGate(AlliumCli.download(Release.latest, cache).orThrow, root)

  test("every obligation is covered") {
    val suite = new WarehouseSuite
    val markers = MunitCoverage.markers(suite, SpecName("001-stock"))
    val result = gate.run(markers, MunitCoverage.problems(suite)).orThrow
    println(result.reportLines.mkString("\n"))
    assert(result.isClean, result.summary)
  }

  test("the specs pass allium check") {
    val problems = gate.lint.orThrow
    assert(problems.isEmpty, Problem.summary(problems))
  }
