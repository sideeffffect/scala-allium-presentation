package stock

import java.nio.file.Paths

import com.chilipiper.allium.cli.{AlliumCli, Release}
import com.chilipiper.allium.gate.ObligationGate
import com.chilipiper.allium.gherkin.{Feature, GherkinCoverage}
import com.chilipiper.allium.model.Problem
import com.chilipiper.allium.model.syntax.*

/** Fails when an obligation of `allium plan` has no scenario. */
class ObligationGateSuite extends munit.FunSuite:
  private lazy val gate =
    val root = ObligationGate.findRoot(Paths.get("")).orThrow
    val cache = Paths.get(sys.props("user.home"), ".cache", "allium-cli")
    ObligationGate(AlliumCli.download(Release.latest, cache).orThrow, root)

  test("every obligation is covered") {
    val features = Feature.readAll(gate.root) // features/<spec>/*.feature
    val result = gate.run(GherkinCoverage.markers(features), GherkinCoverage.problems(features)).orThrow
    println(result.reportLines.mkString("\n"))
    assert(result.isClean, result.summary)
  }

  test("the specs pass allium check") {
    val problems = gate.lint.orThrow
    assert(problems.isEmpty, Problem.summary(problems))
  }
