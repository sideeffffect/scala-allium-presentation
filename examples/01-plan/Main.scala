import java.nio.file.{Path, Paths}

import com.chilipiper.allium.circe.AlliumJson
import com.chilipiper.allium.cli.{AlliumCli, Release}
import com.chilipiper.allium.gate.ObligationGate
import com.chilipiper.allium.model.syntax.*

/** What does the spec oblige us to test? And what does the gate say with no tests at all? */
@main def plan(): Unit =
  val root = ObligationGate.findRoot(Paths.get("")).orThrow
  val cache = Paths.get(sys.props("user.home"), ".cache", "allium-cli")
  val cli = AlliumCli.download(Release.latest, cache).orThrow

  // 1. `allium plan`, decoded into typed values
  val testPlan = cli.plan(root, Path.of("specs/001-stock.allium")).flatMap(AlliumJson.plan).orThrow
  println(s"allium ${Release.latest.version.value}: ${testPlan.obligations.size} obligations")
  testPlan.obligations.foreach { o =>
    val expr = o.expression.fold("")(e => s"  [$e]")
    println(f"  ${o.id.value}%-28s ${o.category.value}%-14s$expr")
  }

  // 2. The gate, with no test markers: every obligation is missing
  val result = ObligationGate(cli, root).run(markers = Nil).orThrow
  println()
  println(result.summary)
