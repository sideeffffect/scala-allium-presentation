# Video narration

title: Allium + Scala: specs that the build can hold you to

The voiceover of the video, in the order of the video. `build.py` reads this file.

- `<!-- slide: N -->` shows page N of `SLIDES.md` while the text below it is spoken.
- `<!-- demo: NAME -->` plays the terminal clip `tapes/NAME.tape` while the text below it is spoken.
- A blank line is a longer pause. The text is also the subtitle track.

<!-- slide: 1 chapter="Allium + Scala" -->
Specs that the build can hold you to. That is what this talk is about.

Allium is a specification language from Juxt. Scala Allium is a small library that fails your build when the spec says something that no test checks.

<!-- slide: 2 chapter="The problem in one commit" -->
Here is a commit that an AI agent could make today. The message says: make CI green. The change deletes twelve lines of a test suite.

The build is green. But did the code get better? Nothing in the build can tell you.

Has that happened to you? It happens more often now, because agents are very good at making red builds green.

So this talk is about one idea. Write the intent down, as a spec. And make the build fail when the spec says something that no test checks.

All the code is in the repository on the first slide, and every example runs with Scala CLI.

<!-- slide: 3 -->
Here is the plan. First, the problem: AI writes code fast, but knowing that the code is right is still slow.

Then, what Allium is, and how you work with it. Then a first demo, where we specify a tiny warehouse.

Then the gap that Scala Allium closes, and a second demo, where we capture the spec in tests, and let the build enforce it. We finish with lessons from production.

<!-- slide: 4 chapter="1. The problem" -->
Part one. The problem.

<!-- slide: 5 -->
Dave Farley likes to say that programming has always had three hard problems. Specify precisely what we want. Verify that we got it. And make progress in small steps.

AI makes producing code cheap. It does nothing for these three problems. If anything, it makes each of them worse.

A prompt is vaguer than a program. A model happily changes more than you asked for. And a thousand lines a minute tempts you into steps that are far too big.

So verification is now the bottleneck.

<!-- slide: 6 -->
There are two tempting answers, and neither of them works.

The first one: let the AI write the tests too. But a test generated from the code can only confirm that the code does what it already does. The intent has to come from somewhere else.

The second one: write the spec in Markdown. But human language hides contradictions and gaps. And when the code ignores the prose, nothing fails. Nothing goes red. A prose specification is just a prompt with a longer word count.

On top of that, models tend to change the code and the tests together. So there is no fixed point.

<!-- slide: 7 -->
What we want instead is a statement of intent with three properties.

It is separate from the code: it says what, never how. It is precise, so contradictions and gaps become visible. And it is checkable: the build goes red when the code stops honouring it.

Henry Garner from Juxt compares this to a stool with three legs: the spec, the code, and the tests. Change any two of them, and the third one is the fixed point that tells you something broke.

<!-- slide: 8 chapter="2. What is Allium?" -->
Part two. What is Allium?

<!-- slide: 9 -->
Allium is a behavioural specification language for communicating intent. It comes from Juxt.

It is LLM native. As its authors say, there is no runtime except the LLM, and no compiler except the LLM. Humans read it. The LLM writes most of it.

It is more rigorous than prose, and less formal than TLA plus. And a spec is typically five to fifty percent of the size of the code it describes.

And the name? Allium is the onion family, like Cucumber and Gherkin. It may produce tears during the peeling, but never at the table.

<!-- slide: 10 -->
Here is a complete spec for a tiny warehouse.

The entity Product has a stock, which is an integer.

The rule Deliver says: when a delivery of some quantity arrives, the quantity must be positive, and afterwards, the stock grows by that quantity.

The rule Ship is the same in reverse, with one more precondition: we can't ship more than we have.

And the invariant Non Negative Stock says that the stock of every product is never negative.

There is no HTTP here, no tables, no classes. Only behaviour.

<!-- slide: 11 -->
These are the main building blocks.

Entities describe the things of the domain: their fields, and their lifecycle. Rules have a trigger, preconditions, and outcomes. Invariants must hold after every change of state.

Config holds named parameters with defaults. A surface says how the outside world reaches the domain, without naming the technology. A contract gives typed signatures that an implementation must keep.

And you can say what is not specified yet, with deferred items and open questions.

<!-- slide: 12 chapter="3. Working with Allium" -->
Part three. Working with Allium.

<!-- slide: 13 -->
There are two kinds of tools.

The first is a command line tool, written in Rust. Allium check reports structural problems in a spec. Allium analyse looks for problems in the data flow, and for rules that conflict. And allium plan lists the test obligations that the spec implies. We will use that one a lot.

The second is a set of skills for Claude Code. Elicit turns a conversation into a spec. Distill turns existing code into a spec. Tend edits a spec. Propagate turns a spec into tests. Weed finds drift between the spec and the code. And witness checks that a loop has really converged.

<!-- slide: 14 -->
Together, they form a loop.

Spec first: elicit the spec in a conversation, propagate it into tests, see the tests fail, and then implement. Or code first: distill a spec from the code, review it, and propagate.

Either way, weed checks for drift between the spec and the code. When the requirements change, you tend the spec, and go around again.

It is iterative, not waterfall: one rule at a time. You stop when a fresh session says there is nothing more to do.

<!-- slide: 15 -->
Why does this work? Because the LLM talks back.

Chris Jenkins put it like this on Developer Voices: he thought Allium was a language to drive the LLM. But really, it is a language that helps the LLM pin down its own thoughts, before it talks to us.

Elicit asks sharp questions, like: when you said customer, what did you mean? Distill points at hot spots, where the code is much more complicated than the spec that describes it. And allium analyse finds rules that conflict.

The spec becomes the fixed point that stops the whack-a-mole loop.

<!-- slide: 16 chapter="Live demo 1: specify" -->
Time for the first demo. We specify a tiny warehouse with Allium.

<!-- slide: 17 -->
We use Claude Code with the Allium plugin, in a small Scala project. We ask the elicit skill for a spec. Then we read the spec, check it with the command line tool, and ask for the plan.

The AI writes a slightly different spec every time, and that is fine.

For this recording, I give all the answers in one prompt, and I run Claude Code in headless mode. In the terminal, the command A I is a short shell function for claude dash p, with file edits allowed.

<!-- demo: d1-start -->
Here is the starting point: a small Scala CLI project.

Warehouse dot scala has a product with a stock, and two pure functions, deliver and ship. Each returns either a rejection, or the new product.

There is no spec and no test yet. We start with the intent, not with the code.

<!-- demo: d1-elicit -->
Now we ask the elicit skill for a spec.

We tell it to ignore the Scala code, because this is about intent. We describe the warehouse in plain words. And we ask for the names Deliver and Ship, so that they match the slides.

Claude needs about a minute. The recording skips the wait.

<!-- demo: d1-spec -->
Here is the spec it wrote: the entity, two rules with their preconditions and outcomes, and the invariant.

Your spec will look a bit different. And in an interactive session, elicit asks you questions first.

<!-- demo: d1-check -->
Allium check keeps the spec honest. Its output is JSON; here, we print only the messages. It reports only information: nothing in the spec sends deliveries or shipments yet. That is expected, because we said: no surfaces.

<!-- demo: d1-plan -->
Then allium plan lists the obligations.

One for the fields of the entity. One for each rule that succeeds. One for each precondition that can reject. And one for the invariant.

Each obligation has a stable id. That list is what the tests owe the spec. We commit the spec.

<!-- slide: 18 -->
Here is the same plan, printed by the first example in the repository, through Scala Allium.

Each rule must succeed. Each requires clause must be able to reject. Each invariant must hold. Larger specs also give obligations for transitions, temporal triggers, surfaces, and config defaults.

And every obligation has a stable id.

<!-- slide: 19 chapter="4. The gap scala-allium closes" -->
Part four. The gap that Scala Allium closes.

<!-- slide: 20 -->
The obligations are only a to-do list. Allium plan tells you which tests must exist. Then what?

Propagate writes the tests, once. Next week, someone adds a precondition: a new obligation, with no test. An agent fixes a red build by deleting a test: an obligation without a test. A scenario is marked as work in progress, and skipped forever: it covers nothing.

Nothing fails. The spec and the tests drift apart in silence. It is the same problem as the Markdown spec, one level down.

We need the build to enforce the plan, on every commit.

<!-- slide: 21 -->
That is what Scala Allium does. It is a test that fails when an obligation of allium plan has no test that covers it.

Your tests name the obligation they cover with the tag obligation, colon, and the id. The gate runs the real allium tool, pinned by its checksum, and reads the tags.

Each obligation ends in exactly one status. Covered: a test that runs carries its tag. Out of scope: listed in a data file, with a reason. Superseded: replaced by a rule in a later spec. Pending: a known gap, which is reported, but does not fail the build.

And missing: none of the above. Then the build fails.

<!-- slide: 22 -->
Here is the whole idea in one picture.

The specs go through allium plan, and become obligations. The tagged tests become markers. The data files give the exceptions, each with a reason.

The gate puts the three together. If every obligation is accounted for, the build is green. If one is missing, the build is red.

The library works with Scala 2.13 and Scala 3, and it is on Maven Central.

<!-- slide: 23 chapter="Live demo 2: capture" -->
The second demo. We capture the spec in tests with Scala Allium.

<!-- slide: 24 -->
We add the gate, and the build goes red, because every obligation is missing.

Then the AI writes tagged tests. We register them, and mark one obligation as out of scope. The build goes green.

We delete a test, and see red again. Then the spec grows, and the gate tells us which tests we owe.

<!-- demo: d2-gate -->
First, we copy the gate into the project. It is one test suite, about twenty-five lines.

Find root finds the directory with the specs. Allium CLI dot download gets the pinned command line tool, and checks its SHA 256 sum.

The list of suites is empty for now. The first test runs the plan for every spec, and reconciles it with the tags. The second test runs allium check, as a test.

<!-- demo: d2-red -->
To keep the output short, the alias T runs the tests, and shows only the lines of the gate.

The build is red. Seven obligations, none covered, seven missing. Each message names the spec, the obligation, and the clause.

We commit the gate, red as it is.

<!-- demo: d2-propagate -->
Now we ask the propagate skill for munit tests: one test per obligation, each tagged with its id. The invariant gets a property test.

We tell it to skip the entity fields obligation, and not to touch the gate. The CLAUDE dot md file of the project repeats the rules: never weaken or delete a test to make the gate pass.

<!-- demo: d2-tests -->
Here are the tests. Ordinary munit tests, one behaviour each, with a name that says which. The tag is the only link to the spec.

The AI drafts the tests. A human approves them.

<!-- demo: d2-green -->
Now we register the two suites with the gate.

And we say why the entity fields obligation is out of scope: the Scala case class has the field by construction. The reason goes into a data file that the gate reads.

We run the tests again.

Green. Six obligations covered, one out of scope, and none missing. The invariant is covered too, by the property test. We commit.

<!-- demo: d2-break -->
Next week, an agent deletes a test to get a build green. Here, we delete the test for the second precondition of Ship.

Red. The gate names the spec, the obligation, and the requires clause that no test checks any more. We restore the file.

<!-- demo: d2-tend -->
Now the requirements change. A single shipment may not be larger than a configurable maximum, one hundred by default.

We ask the tend skill to change only the spec.

<!-- demo: d2-tend-diff -->
The diff shows a new config value, and a new requires clause on Ship.

Look closely: the new clause comes before the stock check. So the stock check is now clause three, and the gate asks for rule failure, Ship, three. The ids of failure obligations are numbered by clause.

Nobody changed a test, and the build is red. The spec says something new, and the gate knows exactly which tests are owed.

<!-- demo: d2-fix -->
Finally, we ask Claude to make the gate green: implement the new behaviour, and cover the new obligations with tagged tests.

It may change the code and the tests, but not the gate.

<!-- demo: d2-fix-result -->
Green again. Claude implemented the limit, tested the new clause and the config default, and moved the old tag from clause two to clause three.

The spec, the code, and the tests: the AI changed two of them, and the third one held. That is the stool with three legs.

<!-- slide: 37 chapter="Gherkin and invariants" -->
The demo used munit tags. Scala Allium also reads Gherkin.

A scenario carries the tag at obligation, colon, id, and states the claim in words, right next to the rule it covers.

Cucumber runs the scenarios, and the gate reads the tags from the feature files. The third example in the repository does exactly this.

<!-- slide: 38 -->
Invariants need more than one example. Non Negative Stock must hold after every rule, in any order.

The Scala Check module gives you Invariant Property. It generates random sequences of operations, each one from the current state, and checks the invariant after every step.

Forget the stock check in ship, and it finds a short sequence that breaks the invariant, and tells you which step did it.

<!-- slide: 25 chapter="5. Lessons from production" -->
Here are some lessons from a production service: an OAuth authorization server, specified and tested this way, with a dozen specs, and hundreds of obligations.

Write one spec per feature increment. A later spec can supersede the rules of an older one.

The spec wins, over prose docs, and over code. Fix the spec first.

See it red first: a new scenario must fail before the code changes, or it tests nothing.

Never narrow a guarantee to match the code. Write an open question instead.

Failure obligations are numbered by clause. So inserting a requires clause renumbers them, and the gate catches the stale tags.

<!-- slide: 26 -->
The rules for the agent live in the repository, in an agents file, next to the specs.

To change behaviour, change the spec first, with tend. List the new obligations, write a scenario for each one, and see it fail. Make it pass. Then check for drift with weed. And an AI reviewer asks: does each scenario really fail on exactly its clause?

The gate checks the mechanical part: every obligation has a running test. Review checks what the gate cannot: that the test really tests the obligation.

<!-- slide: 27 chapter="Wrapping up" -->
Let's wrap up.

<!-- slide: 28 -->
There are trade-offs.

The gate checks that a test exists, not that it is good. A tagged test can be weak. So pair the gate with review, with mutation testing, or with witness.

The obligations are only as good as the spec. A wrong spec gives wrong tests, consistently.

The LLM checks what Allium means. The command line tool checks only the structure.

The tool moves fast. So Scala Allium pins the releases and their checksums, and an upgrade is a version bump.

In return, the spec, the code, and the tests stay three separate legs. And the build tells you the moment one of them is missing.

<!-- slide: 29 -->
Five takeaways.

Specify intent, not implementation, in a language precise enough to argue with.

Let the LLM write the spec, ask the questions, and draft the tests. But you approve them.

Allium plan turns the spec into obligations with stable ids.

Scala Allium turns that list into a failing test. Tag your tests, and add one gate suite.

And make every exception explicit, with a reason.

To try it, clone the repository of this talk, and run the tests of example two. It takes a minute.

Velocity through clarity.

<!-- slide: 30 -->
Thank you.

The links to Allium, to Scala Allium, and to this talk with all its runnable examples are on the slide.
