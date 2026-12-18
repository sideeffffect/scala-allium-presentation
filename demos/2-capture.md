# Demo 2: capture the spec in tests with scala-allium (~9 min)

Goal: the build fails while an obligation has no test, goes green when every obligation is covered, and goes red
again the moment the spec grows.

Start: `~/allium-demo` after [demo 1](1-specify.md) (a committed `specs/001-stock.allium`). Left terminal:
`claude`. Right terminal: a shell.

## 1. Add the gate (1–2 min, by hand)

This is the scala-allium part: type it, or paste it, and walk through it. The file is
[`snippets/ObligationGateSuite.test.scala`](snippets/ObligationGateSuite.test.scala).

```bash
cp ~/Projects/scala-allium-presentation/demos/snippets/ObligationGateSuite.test.scala .
```

Point at:

- `ObligationGate.findRoot`: finds the directory with `specs/`
- `AlliumCli.download(Release.latest, cache)`: the real `allium` CLI, pinned version, SHA-256 checked
- `suites`: the munit suites whose tests carry `obligation:<id>` tags. Empty for now.
- `gate.run(markers, problems)`: `allium plan` on every spec, reconciled with the tags
- `gate.lint`: `allium check`, as a test

The dependencies are already in `project.scala` (show the two `com.chilipiper` lines).

## 2. Red: nothing is covered (30 s)

```bash
scala-cli test .
```

```text
001-stock: 7 obligations, 0 covered, 7 uncovered (… missing: 7)
==> X ObligationGateSuite.every obligation is covered
…
specs/001-stock.allium: rule-failure.Ship.2 — Verify rule Ship is rejected when requires clause fails
  [quantity <= product.stock]: no test carries a marker for rule-failure.Ship.2
```

(The clause text depends on the spec that Claude wrote.)

> "Every obligation from the plan is now a failing assertion. The message names the spec, the obligation and the
> clause."

```bash
git add -A && git commit -qm "gate"
```

## 3. Let the AI write the tests (2 min)

Show `CLAUDE.md` first: the tag convention, "do not edit the gate", "never weaken or delete a test".

Left terminal (Claude Code):

```text
/allium:propagate Write munit tests for specs/001-stock.allium against Warehouse.scala: one test per
obligation of `allium plan`, each tagged obligation:<id>.
Rules go in WarehouseSuite.test.scala (class WarehouseSuite), invariants in InvariantSuite.test.scala
(class InvariantSuite, a ScalaCheckSuite using InvariantProperty).
Skip entity-fields obligations: I mark them out of scope myself. Do not touch ObligationGateSuite.
Run `scala-cli test .` and stop when your suites pass.
```

While it works, talk about the split: **the AI drafts the tests, the human approves them**. The tags are the
only link between a test and the spec.

Open `WarehouseSuite.test.scala` when it is done. Point at the `rule-failure.Ship.2` test: the test that slide 5 was missing, now written from the spec.
The AI says the gate is still red: it was told not to touch the gate.

## 4. Green (1–2 min, by hand)

Register the suites in `ObligationGateSuite.test.scala`. Use the package the AI chose (in a rehearsal: `stock`):

```scala
private def suites: List[munit.Suite] = List(stock.WarehouseSuite(), stock.InvariantSuite())
```

```bash
scala-cli test .
```

Still one missing: `entity-fields.Product`. Shape, not behaviour: the case class has the field by construction.
Say so in a data file, with a reason:

```bash
mkdir -p specs/plan
cat > specs/plan/out-of-scope.json <<'JSON'
[{ "spec": "001-stock", "obligation": "entity-fields.Product",
   "reason": "the Scala case class has the fields by construction" }]
JSON
scala-cli test .
```

```text
001-stock: 7 obligations, 6 covered, 1 uncovered (out of scope: 1, superseded: 0, missing: 0)
```

```bash
git add -A && git commit -qm "green"
```

## 5. Break it (1 min)

> "Next week, an agent deletes a test to get a build green."

In `WarehouseSuite.test.scala`, delete one test whose tag is `rule-failure.…` (or only its `.tag(…)`), then:

```bash
scala-cli test .
```

The gate names the missing obligation and its `requires` clause. Undo:

```bash
git checkout WarehouseSuite.test.scala
```

## 6. The spec grows (2 min, plus 1–2 min for the fix run)

Left terminal:

```text
/allium:tend In specs/001-stock.allium: a single shipment may not be larger than a configurable maximum,
100 by default. Add the new requires clause after the existing ones of that rule. Change only the spec, run allium check, and stop.
```

Show the diff (`git diff specs/`): a `config { max_shipment…: Integer = 100 }` and a new `requires:` on the
shipment rule.

```bash
scala-cli test .
```

```text
specs/001-stock.allium: config-default.max_shipment_quantity — …: no test carries a marker for …
specs/001-stock.allium: rule-failure.Ship.3 — … [quantity <= config.max_shipment_quantity]: …
001-stock: 9 obligations, 6 covered, 3 uncovered (… missing: 2)
```

The config name and the counts depend on the spec from demo 1; with the fallback spec it is 9 obligations and
`rule-failure.Ship.3`.

> "Nobody changed a test, and the build is red. The spec says something new, and the gate knows which tests
> are owed."

Why "after the existing ones": failure ids count the `requires:` clauses. A clause inserted in the middle
renumbers the old ones, and an old tag then silently covers the new clause.

```bash
git add -A && git commit -qm "spec: max shipment"   # so the final diff shows only code and tests
```

Left terminal:

```text
The scala-allium gate (ObligationGateSuite) is red after the spec change. Implement the new behaviour in
Warehouse.scala and cover the new obligations with tagged tests. Run `scala-cli test .` until everything
is green, then stop.
```

```bash
scala-cli test .
git diff --stat
```

```text
001-stock: 9 obligations, 8 covered, 1 uncovered (out of scope: 1, superseded: 0, missing: 0)
```

> "Spec, code, tests: the AI changed two of them, the third held. That's the stool with three legs."

## Fallbacks

| Problem | Do |
|---|---|
| `/allium:propagate` is slow or writes tests that do not compile | `cp ~/Projects/scala-allium-presentation/examples/02-munit-gate/WarehouseSuite.test.scala .` (needs the spec of the fallback in demo 1, and package `stock`); register `List(stock.WarehouseSuite())`; for the invariant, copy `specs/plan/pending.json` from the same example |
| no network on stage | `./demos/setup.sh` downloaded everything; scala-cli works offline from its cache (`scala-cli --offline test .`) |
| the gate passes when it should fail | `suites` is empty or lists the wrong class: the gate sees only the suites you give it |
| step 6 takes too long | play the recorded clips `out/video/clips/d2-tend-diff.mp4` and `d2-fix-result.mp4` (made by `uv run video/build.py --record`) |
| no time at all for step 6 | skip it; point to the `AGENTS.md` bullet on the backup slide *Lessons from production*: spec first, see it red, then code |
