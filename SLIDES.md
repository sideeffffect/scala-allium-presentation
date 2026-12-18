---
marp: true
theme: default
paginate: true
style: |
  section {
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    font-size: 1.55rem;
  }
  section.title {
    text-align: center;
    justify-content: center;
  }
  section.section-break {
    background: #1f2a1a;
    color: #e6e6e6;
    text-align: center;
    justify-content: center;
  }
  section.section-break h1 { color: #c9a227; }
  section.section-break h2 { color: #a8c49a; }
  h1 { color: #1f2a1a; }
  h2 { color: #2f4a26; }
  code { font-size: 0.9em; }
  pre { font-size: 1.2rem; line-height: 1.25; }
  pre code { font-size: 1em; }
  table { font-size: 1.15rem; }
  blockquote { font-size: 1.2rem; }
  .columns { display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; }
  .small { font-size: 1.0rem; }
  img { max-height: 62vh; max-width: 92%; display: block; margin: 0 auto; }
---

<!-- _class: title -->

# Allium + Scala

## Specs that the build can hold you to

**Allium writes the tests. scala-allium keeps them.**

<br>

`github.com/Chili-Piper/scala-allium`
examples: `github.com/sideeffffect/scala-allium-presentation`

---
## Your agent can make the build green by deleting a test

```text
$ git show --stat HEAD
    fix: make CI green

 WarehouseSuite.test.scala | 3 ---
```

The build is green. Did the code get better? Two things are missing:
**what "better" means**, and **a build that checks it**.

**Part 1 — Allium:** write down what "better" means. The AI writes the spec *and* the tests.
**Part 2 — scala-allium:** a plain unit test, no LLM, fails the build when one of those tests goes missing.

In demo 2, this same deletion turns the build **red**.

<!-- Live: "Hands up if you have seen an agent delete, skip or weaken a test to get green. Keep it up if CI caught it." -->

---
## Two problems, two tools, two live demos in 28 minutes

| | Problem → tool | min |
|---|---|---|
| 1 | No precise intent, so the tests agree with the code's bugs → **Allium** | 9 |
| ▶ | **Live demo 1** — specify a warehouse with Allium | 4 |
| 2 | Nothing checks that the tests stay → **scala-allium** | 3 |
| ▶ | **Live demo 2** — the build holds the spec | 9 |
| | What a save looks like, wrapping up | 3 |

Demo scripts: `demos/` · all code on the slides runs: `examples/`

---
<!-- _class: section-break -->

# Part 1 · Allium
## Problem: no precise intent, so the tests agree with the code's bugs

---
## A prose spec says "never ship more than we have"; nothing checks it

```text
spec.md   "Shipping reduces the stock. We never ship more than we have."
code      def ship(p: Product, q: Int) = Right(p.copy(stock = p.stock - q))
test      assertEquals(ship(Product(2), 3), Right(Product(-1)))   // green
```

- The prose said it. **Nothing failed** when the code ignored it.
- The AI wrote the test **from the code**, so the test agrees with the bug.
- A prose spec is a prompt with a longer word count.

AI makes code cheap. Knowing what it should do, and checking it, is the bottleneck now.

<span class="small">An illustrative example, not a real incident.</span>

---
## Spec, code and tests: change any two, the third holds

A statement of intent that is

- **separate from the code** — says *what*, never *how*
- **precise** — contradictions and gaps become visible
- **checkable** — it names the tests it needs: the *obligations*

> *"…LLMs tend to update both the code and the tests at the same time… You've got no fixed points
> around which to check that those changes are correct."* …
> *"you've got that kind of fixed point. It's a bit like three legs of a stool."* — Henry Garner (JUXT)

---
## Allium is a spec language that humans read and the LLM writes

> **An LLM-native specification language** — by JUXT, `allium-lang.org`

- **LLM-native**: *"there's no runtime except for the LLM. There's no compiler except for the LLM."*
- more rigorous than prose, less formal than TLA+
- a spec is typically **5–50 % of the size of the code**

<span class="small">Quotes: Henry Garner on Developer Voices · `allium-lang.org` · Allium = the onion genus: a plant name, like Cucumber and Gherkin</span>

---
## A whole spec fits on one slide: a tiny warehouse

<div class="columns">
<div>

```
entity Product {
    stock: Integer
}

rule Deliver {
    when: Delivered(product, quantity)
    requires: quantity > 0
    ensures: product.stock =
        product.stock + quantity
}
```

</div>
<div>

```
rule Ship {
    when: Shipped(product, quantity)
    requires: quantity > 0
    -- the sentence the prose lost:
    requires: product.stock >= quantity
    ensures: product.stock =
        product.stock - quantity
}

invariant NonNegativeStock {
    for p in Product: p.stock >= 0
}
```

</div>
</div>

<span class="small">`examples/*/specs/001-stock.allium`, reformatted — no HTTP, no tables, no classes. Only behaviour.</span>

---
## Allium does almost everything by itself — even the tests

| Step | Allium |
|---|---|
| intent → spec | `/elicit` (or `/distill` from existing code) |
| check the spec | `allium check` · `allium analyse` |
| list the tests the spec needs | `allium plan` → **obligations** |
| write those tests — expected results from the spec | `/propagate` |
| find spec ↔ code drift | `/weed` |
| after an agent loop: did it cheat? | `/witness` — that loop's run only |

<span class="small">CLI: `brew tap juxt/allium && brew install allium`<br>Claude Code: `/plugin marketplace add juxt/claude-plugins`, then `/plugin install allium`</span>

---
<!-- _class: section-break -->

# ▶ Live demo 1
## Specify a tiny warehouse with Allium

---
## Demo 1: Claude writes the spec, the CLI keeps it honest

**Goal: from one conversation to a checked spec and its test obligations.**

Claude Code + the Allium plugin, in a small Scala project (`demos/start`)

1. `/allium:elicit` — *"I want an Allium spec for a tiny warehouse…"*
   - recording: one prompt with all the answers; live, `/elicit` asks questions first
2. read the spec: `entity`, `rule`, `requires`, `ensures`, `invariant`
3. `allium check specs/` — the CLI keeps the spec honest
4. `allium plan specs/001-stock.allium` — the obligations

<span class="small">Script: `demos/1-specify.md`. The AI writes a different spec each time — that's fine. `/propagate` writes the tests in demo 2.</span>

---
## Allium is almost perfect — one piece is missing

| Step | Allium |
|---|---|
| ✓ intent → spec | `/elicit` (or `/distill` from existing code) |
| ✓ check the spec | `allium check` (also a pre-commit hook) · `allium analyse` |
| ✓ list the tests the spec needs | `allium plan` → **obligations** |
| ✓ write those tests — expected results from the spec | `/propagate` |
| ✓ find spec ↔ code drift | `/weed` |
| ✓ after an agent loop: did it cheat? | `/witness` — that loop's run only |
| ✗ **no LLM, every build: are the tests still there?** | — |

Allium has *"no compiler except for the LLM"*. The last piece must not need one.

---
<!-- _class: section-break -->

# Part 2 · scala-allium
## Problem: nothing checks that the tests stay

---
## Tests written once do not stay: the build does not notice

`/propagate` wrote one test per obligation. Then, next week:

- an agent "fixes" a red build by deleting a test — the commit from the start
- someone adds a `requires:` clause → a new obligation, no test
- a test gets `.ignore` and is skipped forever → it covers nothing

Allium's pre-commit hook checks the spec, not the tests. Its agents run only when asked.
A plain commit, `sbt test`, a CI run: **nothing goes red**.

> The missing piece: an **exact** check that the machine runs, in every build.

---
## scala-allium: an obligation with no test and no reason fails the build

> **The gate is an ordinary unit test.** It runs Allium's CLI (pinned, checksummed) and matches `obligation:<id>` tags.

| Allium tool | Alone | + scala-allium, in every test run |
|---|---|---|
| `allium plan` | lists the tests the spec needs | each one has a tagged test that is not ignored, or a written reason |
| `/propagate` | writes the tests and maps them, when it runs | the tags are the map: delete an obligation's last test, or ignore a tagged one → red |
| `/weed` | spec ↔ code drift, when an agent runs it | spec ↔ tests: a new `requires:` with no test → red |
| `/witness` | one agent loop did not cheat | every commit, any author, no LLM |

<span class="small">Gap on purpose: `out-of-scope.json` or `pending.json`, with a reason · Keep `/weed` for the code, `/witness` for weakened tests.</span>

---
## The gate is exact: same spec and same tests, same verdict, every time

| | Allium's agents (`/propagate`, `/witness`) | scala-allium's gate |
|---|---|---|
| runs as | an LLM agent that follows a skill | plain Scala code in your test suite |
| verdict | the agent's own summary line, or witness's record | a test assertion: pass or fail |
| run it twice | a new model run (even `/witness`'s fixed checklist) | **exactly the same result** |
| cost | tokens, minutes | free; about a tenth of a second in the demo |

No prompt, no model, no fuzziness: an agent cannot talk the gate into green.
**Allium writes the tests. scala-allium keeps them.**

<span class="small">Same spec, tests, data files and pinned CLI → same verdict · Scala 2.13 and 3 · on Maven Central as `com.chilipiper::allium-*` (0.1.1)</span>

---
<!-- _class: section-break -->

# ▶ Live demo 2
## Allium writes the tests, scala-allium keeps them

---
## Demo 2: red, green, red, green — the build holds the spec

**Goal: the build stays red until every obligation has a test that runs, or a written reason.**

1. add the gate — `ObligationGateSuite.test.scala`, under 30 lines → **red**: every obligation missing
2. `/allium:propagate` — the AI writes munit tests tagged `obligation:<id>`
3. register the suites, mark `entity-fields` out of scope → **green**
4. delete a test → **red**, the message names the obligation and its clause
5. `/allium:tend` — *"a shipment may not exceed a configurable maximum"* → **red**: 2 new obligations, named
6. *"make the gate green"* → the AI implements and tests → **green**

<span class="small">Script: `demos/2-capture.md`. If the demo fails: recorded clips of each step, and the backup slides.</span>

---
## A gate's saves stay on a branch, so nobody else hears about them

How a save looks:

```text
agent deletes a test → gate: red → agent puts it back → PR: clean
                       └─ the save: a red run on a branch, never merged
```

- A save leaves no incident and no postmortem, only a red run on a branch or a laptop
- The stories you hear are the misses, like `fix: make CI green`
- So the demo is the evidence: the red run that nobody normally sees

<span class="small">In use on an OAuth authorization server: a dozen specs, hundreds of obligations, every build. Saves are not counted. Lessons: last backup slide.</span>

---
<!-- _class: section-break -->

# Wrapping up

---
## A cheat now has to name the obligation

Deleting the only test of an obligation fails the build. To get green again:

```scala
test("x".tag(obligation("rule-failure.Ship.2"))) {}  // empty, but "covered"
```
`specs/plan/pending.json`:
```json
[{ "spec": "001-stock", "obligation": "rule-failure.Ship.2", "reason": "later" }]
```

**Guard the guard**: CODEOWNERS on `specs/**` and the gate suite; the gate is a required CI check.

---
## The gate checks that tests exist, not that they are good

- **Weak tests** → review, mutation testing, `/witness`
- **Failure ids count clauses** → add a `requires:` at the end, or re-tag: an old tag can sit on the wrong clause
- **Wrong spec** → consistently wrong tests

In return: spec, code and tests stay **three separate legs**.

---
## Takeaways: Allium writes the tests. scala-allium keeps them.

**No precise intent → Allium** — the spec, its checks, the obligations, even the tests

1. A precise spec, separate from the code — the LLM drafts, **you** approve
2. `allium plan` names the obligations; `/propagate` writes the tests

**Nothing checks that the tests stay → scala-allium** — an exact unit test, no LLM, in every build

3. An obligation with no test and no reason **fails the build**
4. Every exception is explicit, with a reason

**Try it** — `git clone https://github.com/sideeffffect/scala-allium-presentation`,
`cd scala-allium-presentation/examples/02-munit-gate && scala-cli test .` → green. Delete one `.tag(…)`, run again → **red**.

---
<!-- _class: title -->

# Thank you

**Allium** — `juxt.github.io/allium` · `allium-lang.org`
**scala-allium** — `github.com/Chili-Piper/scala-allium`
**This talk + runnable examples** — `github.com/sideeffffect/scala-allium-presentation`

<br>

<span class="small">References: Developer Voices, *"What's Worth Knowing In AI Right Now?"* with Henry Garner ·
Dave Farley, *"The Industry Is Catching Up: The Only Way to Generate AI Code That Works"*</span>

---
<!-- _class: section-break -->

# Backup slides
## The demo steps, with the code from `examples/`

---
## The five statuses of an obligation

| Status | Means |
|---|---|
| **covered** | a test that *runs* carries `obligation:<id>` |
| **out of scope** | listed in `out-of-scope.json`, with a reason |
| **superseded** | replaced by a rule in a later spec (`002-…` replaces part of `001-…`) |
| **pending** | a known gap — reported, not fatal; a stale entry fails |
| **missing** | none of the above → **the build fails** |

---
## The spec makes the LLM talk back

> *"…it's a language to help the LLM pin down its own thoughts
> ready for when it talks to us."* — Kris Jenkins, Developer Voices

- `/elicit` asks what you meant: by *customer*, an *account*?
- spec next to code: complicated code for a short spec is a question worth asking
- `allium analyse` finds two rules that fire in the same state and disagree

The spec is the **fixed point** that stops the whack-a-mole doom loop.

---
## The Allium CLI: every command returns JSON

| Command | Output |
|---|---|
| `allium check` | structural diagnostics: errors, warnings, info |
| `allium analyse` | data flow, reachability, conflicting rules |
| `allium plan` | the **test obligations** the spec implies |
| `allium parse` / `model` | AST / domain model |

---
## Spec first or code first: both end in the same loop

```mermaid
flowchart LR
  E["/elicit idea<br/>/distill code"] --> S["spec"]
  S --> P["/propagate<br/>tests: RED"]
  P --> I["implement<br/>GREEN"]
  I --> W["/weed<br/>drift?"]
  W -->|"new requirement: /tend"| S
```

Iterative, not waterfall: one rule at a time. Ask again in a fresh session until *"nothing more to do"*.

---
## Six constructs carry most specs

| Construct | What it says |
|---|---|
| `entity` | domain things: fields, relationships, lifecycle `transitions` |
| `rule` | `when:` trigger · `requires:` preconditions · `ensures:` outcome |
| `invariant` | must hold after **every** state change |
| `config` | named parameters with defaults |
| `surface` | how the outside world reaches the domain (API, UI — unnamed) |
| `open question` | what is *not* decided yet — `allium check` lists it |

<span class="small">Also: temporal triggers (`x.expires_at <= now`), `contract`, `actor`, `given`, `deferred`.</span>


---
## `allium plan`: what the spec obliges us to test

```text
$ scala-cli run examples/01-plan
allium 3.10.0: 7 obligations
  entity-fields.Product        entity_fields
  rule-success.Deliver         rule_success
  rule-failure.Deliver.1       rule_failure    [quantity > 0]
  rule-success.Ship            rule_success
  rule-failure.Ship.1          rule_failure    [quantity > 0]
  rule-failure.Ship.2          rule_failure    [product.stock >= quantity]
  invariant.NonNegativeStock   invariant       [for p in Product: p.stock >= 0]
```

One obligation per behaviour: each rule succeeds; each `requires` clause can reject;
each invariant holds; each transition edge, temporal trigger, surface, config default, …

Ids name the rule; failure ids also count the `requires:` clause (`Ship.2`).

---
## Step 0: the dependency

**sbt**
```scala
libraryDependencies ++= List(
  "com.chilipiper" %% "allium-gate"  % "0.1.1", // + cli, circe, coverage, model
  "com.chilipiper" %% "allium-munit" % "0.1.1",
).map(_ % Test)
```

**scala-cli** (`examples/02-munit-gate/project.scala`)
```scala
//> using scala 3.9.0
//> using test.dep org.scalameta::munit:1.3.6
//> using test.dep com.chilipiper::allium-gate:0.1.1
//> using test.dep com.chilipiper::allium-munit:0.1.1
```

Layout: `specs/001-stock.allium` (+ `specs/plan/*.json`). Nothing else to configure.

---
## Step 1: tag the tests

```scala
class WarehouseSuite extends munit.FunSuite:
  private def obligation(id: String) = new munit.Tag(s"obligation:$id")

  test("a delivery adds to the stock".tag(obligation("rule-success.Deliver"))) {
    assertEquals(Warehouse.deliver(Product(2), 3), Right(Product(5)))
  }

  test("an empty delivery is rejected".tag(obligation("rule-failure.Deliver.1"))) {
    assertEquals(Warehouse.deliver(Product(2), 0), Left(Rejected.NonPositiveQuantity(0)))
  }

  test("we cannot ship more than we have".tag(obligation("rule-failure.Ship.2"))) {
    assertEquals(Warehouse.ship(Product(2), 3), Left(Rejected.NotEnoughStock(2, 3)))
  }
  // … rule-success.Ship, rule-failure.Ship.1
```

Ordinary tests. The tag is the only link to the spec.

---
## Step 2: the gate is a test, too

```scala
class ObligationGateSuite extends munit.FunSuite:
  private lazy val gate =
    val root = ObligationGate.findRoot(Paths.get("")).orThrow
    val cache = Paths.get(sys.props("user.home"), ".cache", "allium-cli")
    // Release.latest = 3.10.0: fixed for each scala-allium version
    ObligationGate(AlliumCli.download(Release.latest, cache).orThrow, root)

  test("every obligation is covered") {
    val suite = new WarehouseSuite
    val markers = MunitCoverage.markers(suite, SpecName("001-stock"))
    val result = gate.run(markers, MunitCoverage.problems(suite)).orThrow
    assert(result.isClean, result.summary)
  }

  test("the specs pass allium check") {
    val problems = gate.lint.orThrow
    assert(problems.isEmpty, Problem.summary(problems))
  }
```

Markers are read from munit's model of the suite: no source scanning, tests don't run twice.

---
## Step 3: say what is deliberately not tested

`specs/plan/out-of-scope.json`
```json
[{ "spec": "001-stock", "obligation": "entity-fields.Product",
   "reason": "the Scala case class has these fields by construction" }]
```

`specs/plan/pending.json`
```json
[{ "spec": "001-stock", "obligation": "invariant.NonNegativeStock",
   "reason": "needs a property test: see example 04" }]
```

```text
$ scala-cli test examples/02-munit-gate
001-stock: 7 obligations, 5 covered, 2 uncovered
           (out of scope: 1, superseded: 0, pending: 1, missing: 0)
```

Unknown fields, empty reasons, duplicates, stale entries → problems. Typos can't hide gaps.

---
## And when a test goes missing…

Remove the tag from *"we cannot ship more than we have"*:

```text
==> X stock.ObligationGateSuite.every obligation is covered
specs/001-stock.allium: rule-failure.Ship.2 — Verify rule Ship is rejected
  when requires clause fails [product.stock >= quantity]:
  no test carries a marker for rule-failure.Ship.2
001-stock: 7 obligations, 4 covered, 3 uncovered
           (out of scope: 1, superseded: 0, pending: 1, missing: 1)
```

The message names the spec, the obligation, **the clause** — and how to fix it.

Same for: a marker that names no obligation, an ignored test, `@wip` scenario, an outline with no examples.

---
## Gherkin: the scenario states the claim

```gherkin
Feature: Shipments

  @obligation:rule-failure.Ship.2
  Scenario: we cannot ship more than we have
    Given a product with 2 in stock
    When 3 are shipped
    Then it is rejected
    And the product has 2 in stock

  @obligation:invariant.NonNegativeStock
  Scenario: the stock is never negative
    Given any sequence of deliveries and shipments, from an empty stock
    Then the stock is never negative, from the start and after every step
```

```scala
val features = Feature.readAll(gate.root)      // features/001-stock/*.feature
gate.run(GherkinCoverage.markers(features), GherkinCoverage.problems(features))
```

<span class="small">`examples/03-gherkin` — Cucumber runs the scenarios, the gate reads the tags: 6 covered, 1 out of scope.</span>

---
## Invariants: one example is not enough

`invariant NonNegativeStock` must hold after **every** rule, in **any** order.

```scala
property("invariant NonNegativeStock".tag(new Tag("obligation:invariant.NonNegativeStock"))) {
  InvariantProperty(ConstructName("NonNegativeStock"))(
    initial   = Gen.const(Product(0)),
    operation = p => Gen.oneOf(Gen.choose(-5, 20).map(Deliver(_)),
                               Gen.choose(-5, p.stock + 5).map(Ship(_))),
    step      = (p, op) => apply(p, op),
  )(_.stock >= 0)
}
```

Forget `requires: product.stock >= quantity` in `ship`, and:

```text
invariant NonNegativeStock broken by step 3 (Ship(6))
  after [Deliver(-4), Deliver(3)]; state: Product(-3)
```

<span class="small">`examples/04-invariant-property` — each operation is generated from the current state, so there is no shrinking; rejected operations stay in the trace.</span>

---
## Which test for which construct?

| Obligation | Test |
|---|---|
| `rule_success`, `rule_failure` (one per `requires`) | example on the real rule |
| `transition_edge`, `transition_rejected` | example per edge; optionally "for any sequence" |
| `invariant` kept by the code | **property**: `InvariantProperty` in memory |
| `invariant` kept only by the database (unique index) | one example on the real store |
| `temporal` | example with a controlled clock ("When 10 minutes pass") |
| surface `@guarantee`, `surface_*` | example at the boundary (HTTP, CLI, UI) |
| contract `@invariant` | Scenario Outline with known answers + format laws |
| `entity_fields`, `sum_type_variant` | the compiler → **out of scope**, if the type and the spec cannot drift |

Prefer Gherkin for all of them: one tag syntax, the claim next to the rule.
The **step** picks the technique (example, property, clock, vectors).

---
## Nine small modules: take only what you need

| Module | What it does |
|---|---|
| `allium-model` | typed data: `Obligation`, `TestPlan`, `Marker`, `Problem`, `Layout`, … |
| `allium-cli` | downloads a pinned CLI release (SHA-256 verified) and runs it |
| `allium-circe` | decodes `allium plan / parse / check` output and the data files |
| `allium-coverage` | reconciles obligations with markers — pure, no I/O |
| `allium-gate` | **the gate**: plans every spec, reads data files, reconciles; `lint` |
| `allium-gherkin` | markers from `.feature` files (`@obligation:<id>`) |
| `allium-munit` / `allium-scalatest` | markers from suites (`obligation:<id>` tags) |
| `allium-scalacheck` | `InvariantProperty`: an invariant after every step of random operation sequences |

Errors are typed values: `Either[E <: Exception, A]`, `.orThrow` in tests.

---
## Lessons from production: one spec per increment, red first

An OAuth authorization server: a dozen specs, hundreds of obligations — the gate checks all of them, in every build.

- **One spec per increment** — `001-…`, `002-…`; a later spec can replace older rules
- **Red first** — a new scenario must fail before the code changes
- **The agent's rules live in `AGENTS.md`**: spec first, see it red, then code
