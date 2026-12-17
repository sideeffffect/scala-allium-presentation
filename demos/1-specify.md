# Demo 1: specify the warehouse with Allium (~6 min)

Goal: show that the spec comes from a conversation, says *what* and not *how*, and that the CLI turns it into
obligations with stable ids.

Start: `~/allium-demo` from `./demos/setup.sh`. Left terminal: `claude`. Right terminal: a shell.

## 1. Show the starting point (30 s)

Right terminal:

```bash
ls
```

> "A tiny warehouse. Products have a stock. Deliveries add to it, shipments take from it. There is some Scala
> code already, but no spec and no tests. We start with the intent."

## 2. Elicit the spec (2–3 min)

Left terminal (Claude Code), type:

```text
/allium:elicit I want an Allium spec for a tiny warehouse, in specs/001-stock.allium.
Do not read the Scala code: this is about intent. Name the rules Deliver and Ship.
```

The skill asks questions, usually one or two at a time. Answer them in your own words. The intent to give:

| It asks about | Answer |
|---|---|
| what a product is | a product has a stock, a whole number |
| deliveries | a delivery adds a quantity to the stock; the quantity must be positive |
| shipments | a shipment takes a quantity from the stock; the quantity must be positive; we never ship more than we have |
| rules that always hold | the stock is never negative |
| anything else (orders, users, UI, how a product is created) | not now: out of scope |

> Point out the questions. "Kris Jenkins put it well: it is a language that helps the LLM pin down its own
> thoughts, ready for when it talks to us. It asks what I meant. A Markdown spec never asks."

Short on time? Give all answers in the first prompt instead:

```text
/allium:elicit I want an Allium spec for a tiny warehouse, in specs/001-stock.allium.
Do not read the Scala code: this is about intent. Name the rules Deliver and Ship. A product has a stock (a whole number).
A delivery adds a quantity to the stock. A shipment takes a quantity from the stock.
A quantity must be positive, for both. We never ship more than we have. The stock is never negative.
Nothing else: no orders, no users, no surfaces. Write the spec, run allium check on it, and stop.
```

## 3. Read the spec (1 min)

Open `specs/001-stock.allium` in the editor. It looks like
[`examples/01-plan/specs/001-stock.allium`](../examples/01-plan/specs/001-stock.allium), with other names
(in a rehearsal: `DeliveryAddsStock`, `ShipmentTakesStock`, an invariant inside `entity Product`, and an
`open question` about the starting stock).

Point at:

- `entity Product { stock: Integer }`: the domain, no classes, no tables
- `rule … { when: … requires: … ensures: … }`: trigger, preconditions, outcome
- `invariant …`: must hold after every change
- an `open question`, if there is one: the AI records what it does not know instead of guessing

## 4. Check it and plan it (1–2 min)

Right terminal:

```bash
allium check specs/
```

- `info allium.rule.unreachableTrigger`: nothing in the spec sends a delivery or a shipment. Expected: we said
  no surfaces.
- `warning allium.collection.pluralName` (if the AI wrote `for p in Products:`): from CLI 3.10, write `Product`.
  Fix it live, or ask Claude: `fix the allium check warning`. It shows the CLI keeps the spec honest.

```bash
allium plan specs/001-stock.allium | jq -r '.obligations[] | "\(.id)\t\(.expression // "")"'
```

```text
entity-fields.Product
rule-success.Deliver
rule-failure.Deliver.1        quantity > 0
rule-success.Ship
rule-failure.Ship.1           quantity > 0
rule-failure.Ship.2           product.stock >= quantity
invariant.NonNegativeStock    for p in Product: p.stock >= 0
```

> "One obligation per behaviour: each rule succeeds, each `requires` clause rejects, each invariant holds.
> Each one has a stable id. That list is what the tests owe the spec. Hold that thought."

No `jq`? `allium plan specs/001-stock.allium | grep '"id"'`.

## 5. Commit (10 s)

```bash
git add -A && git commit -qm "spec"
```

## Fallback

The AI is slow, or the spec is broken beyond a quick fix:

```bash
mkdir -p specs && cp ~/Projects/scala-allium-presentation/examples/01-plan/specs/001-stock.allium specs/
git add -A && git commit -qm "spec"
```

Then go on with step 4.
