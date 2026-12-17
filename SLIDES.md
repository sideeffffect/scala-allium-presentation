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

**scala-allium** — fail the build when a spec obligation has no test

<br>

`github.com/Chili-Piper/scala-allium` · examples in `github.com/sideeffffect/scala-allium-presentation`

---
## Your agent can make the build green by deleting a test

```text
$ git show --stat HEAD
    fix: make CI green

 src/test/scala/ShippingSuite.scala | 12 ------------
```

The build is green. Did the code get better? **Nothing in the build can tell.**

> **This talk:** write the intent down as a spec —
> and make the build fail when the spec says something that no test checks.

In demo 2, this exact commit turns the build **red**.

---
## Five parts and two live demos in 30 minutes

| | | min |
|---|---|---|
| 1 | **The problem** — AI writes code fast; knowing it is right is slow | 3 |
| 2 | **Allium** — a behavioural specification language | 4 |
| 3 | **Working with Allium** — the CLI, the skills, the loop | 3 |
| ▶ | **Live demo 1** — specify a warehouse with Allium | 4 |
| 4 | **The gap** — and the scala-allium obligation gate | 3 |
| ▶ | **Live demo 2** — capture the spec in tests with scala-allium | 9 |
| 5 | Lessons from production, wrapping up | 2 |
| | *Buffer: questions, switching screens* | 2 |

Demo scripts: `demos/` · all code on the slides runs: `examples/`

---
<!-- _class: section-break -->

# Part 1
## The problem

---
## AI changes the economics of one activity

Programming has always had three hard problems (Dave Farley):

1. **Specify** precisely what we want
2. **Verify** that we got it
3. Make progress in **small steps**

AI makes *producing code* cheap. It does nothing for these three.
If anything, it makes each of them worse:

- a prompt is vaguer than a program
- a model happily changes more than you asked
- 1000 lines a minute tempts you into steps far too big

> *Verification is the bottleneck now.*

---
## AI-written tests and Markdown specs cannot fail the build

**"Let the AI write the tests too."**
A test generated from the code can only confirm that the code does what it already does.
The intent has to come from somewhere else.

**"Write the spec in Markdown."** (SpecKit, Kiro, plan mode, …)
Human language hides contradictions and ambiguities.
Nothing fails when the code ignores the prose. Nothing goes red.

> *A prose specification is a prompt with a longer word count.*

And LLMs tend to change **code and tests together** — no fixed point.

---
## Spec, code and tests: change any two, the third holds

A statement of intent that is

- **separate from the code** — says *what*, never *how*
- **precise** — contradictions and gaps become visible
- **checkable** — the build goes red when the code stops honouring it

> *"Having a completely separate way of specifying what the system should do
> isn't duplication… it's providing the kind of resilience that you get from also
> having tests. It's a bit like three legs of a stool."* — Henry Garner (JUXT)


---
<!-- _class: section-break -->

# Part 2
## What is Allium?

---
## Allium is a spec language that humans read and the LLM writes

> **A behavioural specification language for communicating intent** — by JUXT

- **LLM-native**: *"no runtime except for the LLM, no compiler except for the LLM"*
- more rigorous than prose, less formal than TLA+
- a spec is typically **5–50 % of the size of the code**

<span class="small">Quotes: Henry Garner on Developer Voices.</span>

<span class="small">`juxt.github.io/allium` · named after the onion family, like Cucumber / Gherkin:
*"may produce tears during the peeling, but never at the table"*</span>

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
    requires: product.stock >= quantity  -- !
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
<!-- _class: section-break -->

# Part 3
## Working with Allium

---
## A CLI checks the spec; skills let Claude write it

**CLI** (`allium-tools`, Rust; `brew tap juxt/allium && brew install allium`)

| Command | Output (JSON) |
|---|---|
| `allium check` | structural diagnostics: errors, warnings, info |
| `allium analyse` | data flow, reachability, conflicting rules |
| `allium plan` | the **test obligations** the spec implies |
| `allium parse` / `model` | AST / domain model |

**Skills** for Claude Code (`/plugin install allium` from `juxt/claude-plugins`)

`/elicit` intent → spec · `/distill` code → spec · `/tend` edit the spec
`/propagate` spec → tests · `/weed` find spec ↔ code drift · `/witness` verify convergence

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
## The spec makes the LLM talk back

> *"…it's a language to help the LLM pin down its own thoughts
> ready for when it talks to us."* — Kris Jenkins, Developer Voices

- `/elicit` asks: *"When you said customer, did you mean account?"*
- `/distill` asks: *"why is this code so complicated for such a short spec?"*
- `allium analyse` finds two rules that fire in the same state and disagree

The spec is the **fixed point** that stops the whack-a-mole doom loop.

---
<!-- _class: section-break -->

# ▶ Live demo 1
## Specify a tiny warehouse with Allium

---
## Demo 1: Claude writes the spec, the CLI keeps it honest

**Goal: from one conversation to a checked spec and its 7 test obligations.**

Claude Code + the Allium plugin, in a small Scala project (`demos/start`)

1. `/allium:elicit` — *"I want an Allium spec for a tiny warehouse…"*
   - answer its questions: stock, deliveries, shipments, positive quantities, never negative
2. read the spec: `entity`, `rule`, `requires`, `ensures`, `invariant`, `open question`
3. `allium check specs/` — the CLI keeps the spec honest
4. `allium plan specs/001-stock.allium` — the obligations

<span class="small">Script: `demos/1-specify.md`. The AI writes a different spec each time — that's fine.</span>

---
<!-- _class: section-break -->

# Part 4
## The gap scala-allium closes

---
## Obligations are only a to-do list

`allium plan` tells you *which* tests must exist. Then what?

- `/propagate` writes them — once
- next week someone adds a `requires:` clause → a new obligation, no test
- an agent "fixes" a red build by deleting a test → an obligation, no test
- a scenario gets `@wip` and is skipped forever → it covers nothing

Nothing **fails**. The spec and the tests drift apart silently —
the same problem as the Markdown spec, one level down.

> We need the plan to be **enforced by the build**, on every commit.

---
## scala-allium: an obligation with no test fails the build

> **The gate is a test.** It runs `allium plan` (a pinned, checksummed CLI) and reads the tags `obligation:<id>` on your tests — the *markers*.

| Status | Means |
|---|---|
| **covered** | a test that *runs* carries `obligation:<id>` |
| **out of scope** | listed in `out-of-scope.json`, with a reason |
| **superseded** | replaced by a rule in a later spec (`002-…` replaces part of `001-…`) |
| **pending** | a known gap — reported, not fatal; a stale entry fails |
| **missing** | none of the above → **the build fails** |

---
## Every obligation is accounted for, or the build is red

```mermaid
flowchart LR
  specs["specs/*.allium"] -->|"allium plan"| O["obligations"]
  tests["tests tagged<br/>obligation:id"] --> M["markers"]
  data["specs/plan/*.json"] --> X["exceptions"]
  O --> G{"gate"}
  M --> G
  X --> G
  G -->|"all accounted for"| ok["GREEN"]
  G -->|"missing"| red["RED"]
```

Scala 2.13 and 3 · published on Maven Central as `com.chilipiper::allium-*` (0.1.1)

---
<!-- _class: section-break -->

# ▶ Live demo 2
## Capture the spec in tests with scala-allium

---
## Demo 2: red, green, red, green — the build holds the spec

**Goal: the build stays red until every obligation has a running test.**

1. add the gate — `ObligationGateSuite.test.scala`, 25 lines → **red**: every obligation missing
2. `/allium:propagate` — the AI writes munit tests tagged `obligation:<id>`
3. register the suites, mark `entity-fields` out of scope → **green**
4. delete a test → **red**, the message names the obligation and its clause
5. `/allium:tend` — *"a shipment may not exceed a configurable maximum"* → **red**: 2 new obligations
6. *"make the gate green"* → the AI implements and tests → **green**

<span class="small">Script: `demos/2-capture.md`. If the demo fails: the backup slides show the code of each step.</span>

---
## In production, the spec wins over the docs and the code

An OAuth authorization server: a dozen specs, hundreds of obligations.

- **One spec per increment** — `001-…`, `002-…`; a later spec *supersedes* rules
- **Spec > prose docs > code.** Fix the spec first; the rest is derived
- **Red first** — a new scenario must fail before the code changes
- **Never narrow a guarantee to match the code** — write an `open question`
- **The agent's rules live in `AGENTS.md`**: spec first, see it red, then code

---
<!-- _class: section-break -->

# Wrapping up

---
## The gate checks that tests exist, not that they are good

- **A tagged test can be weak** — review, mutation testing or `/witness` judge it
- **Wrong spec → consistently wrong tests**
- **The LLM checks meaning**; the CLI checks only structure
- **An agent can add a `pending` entry** — but now it is a visible diff; guard `specs/**` with CODEOWNERS
- **Failure ids count clauses**: insert a `requires:` and `Ship.2` becomes `Ship.3`; an old tag may now sit on the wrong clause
- **The CLI moves fast** (3.x) — scala-allium pins it

In return: spec, code and tests stay **three separate legs**.

---
## Takeaways: intent in a spec, obligations in the build

1. Specify **intent**, not implementation — precise enough to argue with
2. The LLM drafts the spec and the tests — **you** approve them
3. `allium plan` turns the spec into **obligations**, named after the rules
4. **scala-allium** fails the build when an obligation has no test
5. Every exception is explicit, with a reason

**Try it** — `git clone https://github.com/sideeffffect/scala-allium-presentation`
then `cd examples/02-munit-gate && scala-cli test .`
**Adopt it** — add the 2 test deps, tag one suite, list the other gaps in `pending.json`

> *Velocity through clarity.*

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
