import java.nio.file.Paths

import com.chilipiper.allium.cli.{AlliumCli, Release}
import com.chilipiper.allium.gate.ObligationGate
import com.chilipiper.allium.model.{Problem, SpecName}
import com.chilipiper.allium.model.syntax.*
import com.chilipiper.allium.munit.MunitCoverage

class ObligationGateSuite extends munit.FunSuite:
  private lazy val gate =
    val root = ObligationGate.findRoot(Paths.get("")).orThrow
    val cache = Paths.get(sys.props("user.home"), ".cache", "allium-cli")
    ObligationGate(AlliumCli.download(Release.latest, cache).orThrow, root)

  // every munit suite whose tests carry `obligation:<id>` tags
  private def suites: List[munit.Suite] = Nil

  test("every obligation is covered") {
    val markers = suites.flatMap(MunitCoverage.markers(_, SpecName("001-stock")))
    val result = gate.run(markers, suites.flatMap(MunitCoverage.problems(_))).orThrow
    println(result.reportLines.mkString("\n"))
    assert(result.isClean, result.summary)
  }

  test("the specs pass allium check") {
    val problems = gate.lint.orThrow
    assert(problems.isEmpty, Problem.summary(problems))
  }
