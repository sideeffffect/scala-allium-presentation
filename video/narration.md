# Video narration

title: Allium + Scala: specs that the build can hold you to

The voiceover of the video, in the order of the video. `build.py` reads this file.

- `<!-- slide: N -->` shows page N of `SLIDES.md` while the text below it is spoken.
- `<!-- demo: NAME -->` plays the terminal clip `tapes/NAME.tape` while the text below it is spoken.
- A blank line is a longer pause. The text is also the subtitle track.

<!-- demo: d2-break chapter="Cold open: one deleted test, a red build" -->
Watch. We delete one test from a Scala project. The tests that remain still pass. The build goes red anyway. And the message names the obligation of the spec that just lost its test.

By the end of this talk, you can do this in your own project.

<!-- slide: 1 chapter="Allium + Scala" -->
What stops an AI agent from deleting a test, just to make the build green? This talk is about specs that the build can hold you to.

It has two parts. Each starts with a problem, and then shows the tool that solves it.

<!-- slide: 2 chapter="The problem in one commit" -->
Here is a commit that an AI agent could make today. The message says: make CI green. The change deletes three lines of a test suite.

The build is green. But did the code get better? Two things are missing: what better means, and a build that checks it.

Part one is about Allium, a specification language from Juxt. You write down what better means, and the AI writes the spec, and even the tests.

Part two is about Scala Allium, a small library: a plain unit test, with no LLM in it. It makes the build fail when one of those tests goes missing. In the second demo, you will see this same deletion turn the build red.

<!-- slide: 4 chapter="Part 1. Allium" -->
Part one. Allium. The problem: with no precise intent, the tests agree with the code's bugs.

<!-- slide: 5 -->
Here is the problem, in a small example. It is made up, but you have seen this.

The Markdown spec says: shipping reduces the stock, and we never ship more than we have. The code ships anything. And the AI wrote a test from the code, so the test expects a stock of minus one. And it is green.

The prose said it. Nothing failed when the code ignored it. And the test agrees with the bug, because it came from the code. A prose spec is just a prompt with a longer word count.

AI makes code cheap. Knowing what the code should do, and checking it, is the bottleneck now.

<!-- slide: 6 -->
What we want instead is a statement of intent with three properties.

It is separate from the code: it says what, never how. It is precise, so contradictions and gaps become visible. And it is checkable: it names the tests it needs.

Henry Garner from Juxt names the trap: models update the code and the tests at the same time, so there is no fixed point to check against. He compares the fix to a stool with three legs: the spec, the code, and the tests. Change any two of them, and the third one tells you that something broke.

<!-- slide: 7 -->
That is Allium: an LLM native specification language. As Henry Garner puts it, there is no runtime except the LLM, and no compiler except the LLM. Humans read it. The LLM writes most of it.

<!-- slide: 8 -->
Here is a complete spec for a tiny warehouse.

The rule Deliver says: when a delivery of some quantity arrives, the quantity must be positive, and afterwards, the stock grows by that quantity.

The rule Ship is the same in reverse, with one more precondition: we can't ship more than we have. That is the sentence that the prose lost. Allium plan turns it into an obligation, and that is the test we delete in demo two.

And the invariant Non Negative Stock says that the stock of every product is never negative.

There is no HTTP here, no tables, no classes. Only behaviour.

<!-- slide: 9 -->
And Allium does almost everything by itself.

The elicit skill turns a conversation into a spec. Allium check and allium analyse find problems in the spec. Allium plan lists the tests that the spec needs: the obligations. The propagate skill writes those tests. Weed finds drift between the spec and the code. And after an agent loop, witness checks that the loop did not cheat.

So Allium even writes the tests, from the spec. First, a demo.

<!-- slide: 10 chapter="Live demo 1: specify" -->
Demo one. We specify a tiny warehouse with Allium.

<!-- slide: 11 -->
We use Claude Code with the Allium plugin, in a small Scala project. For this recording, I give all the answers in one prompt, to a headless Claude Code.

<!-- demo: d1-start -->
Here is the starting point: a small Scala CLI project.

Warehouse dot scala has a product with a stock, and two pure functions, deliver and ship. Each returns either a rejection, or the new product.

The comment points at a spec that does not exist yet, and there is no test. We write the spec now, from the intent.

<!-- demo: d1-elicit -->
Now we ask the elicit skill for a spec.

We tell it to ignore the Scala code, because this is about intent: the tests will come from the spec, not from the code. We describe the warehouse in plain words. And we ask for the names Deliver and Ship, so that the rule names match the slides.

Claude needs about a minute. The recording skips the wait.

<!-- demo: d1-spec -->
Here is the spec it wrote: the entity, two rules with their preconditions and outcomes, and the invariant.

Your spec will look a bit different. And in an interactive session, elicit asks you questions first.

<!-- demo: d1-check -->
Allium check finds no errors. Two info lines say that nothing in the spec emits the triggers Deliver and Ship. That is fine: they come from outside.

<!-- demo: d1-plan -->
Then allium plan lists the obligations.

One for the fields of the entity. One for each rule that succeeds. One for each precondition that can reject. And one for the invariant.

Each obligation has an id, named after its rule. Look at rule failure Ship 2: you can't ship more than you have. That is the sentence the prose lost on slide five. Now it is an obligation, and its test will come from the spec, not from the code. That list is what the tests owe the spec. We commit the spec.

<!-- slide: 12 -->
Back to Allium's table. Allium has a tool for every row: the spec, its checks, the obligations, even the tests. You will see propagate write them in demo two. Almost perfect.

But witness is itself an LLM agent, and it checks one loop's run. Remember Henry Garner: no compiler except the LLM. So one row is missing: an exact check with no LLM in it, in every build. Are the tests still there?

<!-- slide: 13 chapter="Part 2. scala-allium" -->
Part two. Scala Allium. The problem: nothing checks that the tests stay.

<!-- slide: 14 -->
Propagate wrote one test per obligation. Then, next week, an agent fixes a red build by deleting a test: the commit from the start. Someone adds a precondition: a new obligation, with no test. A test is ignored, and skipped forever: it covers nothing.

Allium checks the tests through an LLM agent, when one runs. A plain commit, an S B T test, a CI run: nothing goes red.

That is the missing piece: an exact check that the machine runs, in every build.

<!-- slide: 15 -->
That is what Scala Allium does. The gate is an ordinary unit test: plain Scala code. It plans the current spec, and reads the tags on your tests.

Back to next week. An agent deletes a test: no tag, so the obligation is missing, and the build is red. Someone adds a precondition: the plan runs again on the current spec, the new obligation is missing, red. A test is ignored: an ignored test covers nothing, so red again.

A gap on purpose needs a written reason.

<!-- slide: 16 -->
And the gate is exact. Allium's own checks run as an LLM agent. The agent decides which test covers which obligation. Witness re-runs tools, but a second run is a new model run.

The gate is plain code in your test suite. Its verdict is a test assertion: pass or fail. Run it twice on the same spec and the same tests, and you get exactly the same result. In every build, for every author, for free. In the demo, the check takes less than a tenth of a second.

No prompt, no model, no fuzziness. An agent cannot talk the gate into green.

<!-- slide: 17 -->
So what does Scala Allium add to the tools Allium already has?

Allium check says the spec is well formed. The gate runs it as a test, in every build. Allium plan says which tests the spec needs. The gate checks that each one has a tagged test that is not skipped. Propagate writes the tests. The gate keeps them. Weed finds drift between the spec and the code. The gate finds drift between the spec and the tests, in every build. And witness checks one agent loop. The gate checks every commit, by anyone.

It drives Allium's own command line tool, so there is no second source of truth. And you keep weed for the code.

<!-- slide: 18 chapter="Live demo 2: capture" -->
Demo two. Allium writes the tests, and Scala Allium keeps them.

<!-- slide: 19 -->
We add the gate, and the build goes red, because every obligation is missing.

Then the AI writes tagged tests. We register them, and mark one obligation as out of scope. The build goes green.

We delete a test, and see red again. Then the spec grows, and the gate tells us which tests we owe.

<!-- demo: d2-gate -->
First, we copy the gate into the project. It is one test suite, under thirty lines.

Find root finds the directory with the specs. A download helper gets the pinned command line tool, and checks its checksum.

The list of suites is empty for now. The first test runs the plan for every spec, and reconciles it with the tags. The second test runs allium check, as a test.

<!-- demo: d2-red -->
To keep the output short, the alias T runs the tests, and shows only the lines of the gate.

The build is red. Seven obligations, none covered, seven missing. Each message names the spec and the obligation, and for a precondition, its clause.

We commit the gate, red as it is.

<!-- demo: d2-propagate -->
Now we ask the propagate skill for munit tests: one test per obligation, each tagged with its id. The invariant gets a property test.

We tell it to skip the entity fields obligation, and not to touch the gate.

Claude reports six obligations, six covered. That is Allium checking itself, inside the agent. The gate still says zero covered, because we have not registered the suites. The gate does not take the agent's word. It counts the tags it can see. That is the table from slide sixteen, live: the agent's report says six, the gate's assertion says zero.

<!-- demo: d2-tests -->
Here are the tests. Ordinary munit tests, one behaviour each, with a name that says which. The tag is the only link to the spec. Look at rule failure Ship 2: shipping six from a stock of five is rejected. That is the test slide five was missing, written from the spec.

The AI drafts the tests. A human approves them.

<!-- demo: d2-green -->
Now we register the two suites with the gate.

And we say why the entity fields obligation is out of scope: the Scala case class has the field by construction. The reason goes into a data file that the gate reads.

We run the tests again.

Green. Six obligations covered, one out of scope, and none missing. The invariant is covered too, by the property test. We commit.

<!-- demo: d2-break -->
Remember the commit from the start: an agent deletes a test to get a build green. Here, we delete the test for the second precondition of Ship.

Red. The gate names the spec, the obligation, and the requires clause that no test checks any more. Look higher up: the warehouse suite still passes, four tests, zero failed. Without the gate, this change is green, like the commit on slide two. Only the gate goes red. We restore the file.

<!-- demo: d2-tend -->
Now the requirements change. A single shipment may not be larger than a configurable maximum, one hundred by default.

We ask the tend skill to change only the spec, and to add the new clause after the existing ones. Failure ids count the clauses, so a clause in the middle would renumber the old ones.

<!-- demo: d2-tend-diff -->
The diff shows a new config value, and a third requires clause on Ship.

Nobody changed a test, and the build is red. Two obligations are missing: the default of the new config value, and the third failure case of Ship, the new limit. The spec says something new, and the gate names exactly the tests that are owed.

We commit the spec change on its own.

<!-- demo: d2-fix -->
Finally, we ask Claude to make the gate green: implement the new behaviour, and cover the new obligations with tagged tests.

It may change the code and the tests, but not the gate.

<!-- demo: d2-fix-result -->
Green again. Claude implemented the limit, and added two tagged tests: one for the new clause, one for the config default. The diff touches only the code and the tests.

Allium writes the tests. Scala Allium keeps them. The spec, the code, and the tests: the AI changed two of them, and the third one held. That is the stool with three legs.

<!-- slide: 20 chapter="Lessons from production" -->
Some lessons from a production service: an OAuth authorization server, specified and tested this way, with a dozen specs, and hundreds of obligations. The gate checks all of them, in every build.

Write one spec per feature increment. A later spec can supersede older rules.

See it red first: a new scenario must fail before the code changes, or it tests nothing.

And the rules for the agent live in the repository, in an agents file: change the spec first, see the new scenario fail, then change the code.

<!-- slide: 21 chapter="Wrapping up" -->
Let's wrap up.

<!-- slide: 22 -->
An agent cannot talk the gate into green. But can it still cheat, by editing files? Yes, but deleting a test is no longer enough.

To get green again, a cheat has to name the obligation: an empty test with the right tag, or a line in the pending file. That is a line a reviewer can spot.

So guard the guard. Put code owners on the spec folder and on the gate suite, and make the gate a required check.

<!-- slide: 23 -->
The gate checks that a test exists, not that it is good. Review, mutation testing, or the witness skill judge the test.

Failure ids count the clauses. Add new clauses at the end, or re-tag, or an old tag can sit on the wrong clause.

And a wrong spec gives wrong tests, consistently.

In return, the spec, the code, and the tests stay three separate legs. And the build tells you the moment one of them is missing.

<!-- slide: 24 -->
Two problems, two tools.

Allium does almost everything: the spec, its checks, the obligations, and even the tests. The LLM drafts them, and you approve them.

Scala Allium is the missing piece: an exact unit test, with no LLM in it. An agent cannot talk it into green. An obligation with no test and no reason fails the build. And every exception is explicit, with a reason.

Allium writes the tests. Scala Allium keeps them.

To try it, clone the repository of this talk, and run the tests of example two. It is green. Then delete one tag, and run it again. Red.

<!-- slide: 25 -->
Thank you.

The links are on the slide. To find this talk with all its runnable examples, search GitHub for scala allium presentation.
