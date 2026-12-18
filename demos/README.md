# Live demos

The talk has two live demos. Both use the same tiny warehouse and Claude Code with the Allium plugin.

| Demo | When | Time | What happens |
|---|---|---|---|
| [1. Specify](1-specify.md) | after slide 9 (*Allium does almost everything by itself — even the tests*) | ~4 min | `/allium:elicit` writes the spec from a conversation; `allium check`, `allium plan` |
| [2. Capture](2-capture.md) | after slide 15 (*scala-allium: an obligation with no test and no reason fails the build*) | ~9 min | add the gate (red), `/allium:propagate` writes tagged tests (green), break a test, change the spec (red), let the AI fix it (green) |

The AI does not write the same spec or tests twice. The names of rules and tests change from run to run, and
so do the number of obligations. That is fine: the guides say what to point at, not what the exact text is.
Each step has a fallback that copies a known-good file from [`examples/`](../examples).

In a rehearsal (Claude Code 2.1, CLI 3.10.0), each AI step took 30–90 seconds.

## Prepare (the day before)

1. Update the tools. The Allium skills and the CLI change often.
   ```bash
   claude plugin marketplace update juxt-plugins   # or: /plugin marketplace update juxt-plugins
   claude plugin update allium@juxt-plugins
   brew upgrade allium        # or: cargo install allium-cli --force
   ```
   If you have neither, install the plugin with `/plugin marketplace add juxt/claude-plugins` and `/plugin install allium`.
2. Rehearse both demos once from start to end.

## Prepare (just before the talk)

1. Make a fresh working directory and download everything:
   ```bash
   ./demos/setup.sh            # creates ~/allium-demo from demos/start, git-committed
   ```
   It prints which `allium` is on the `PATH` and which one the gate pins. They should be the same version (3.10.0
   or later). If the one on the `PATH` is older, Claude Code runs the old one: link the pinned one as the script says.
2. Open two terminals in `~/allium-demo`:
   - **left**: `claude` (Claude Code). Use a large font. Allow edits for the session (`shift+tab`, "accept edits")
     so the demo does not stop at each permission prompt.
   - **right**: a shell for `allium` and `scala-cli test .`
3. Open `~/allium-demo` in the editor too, to show files.

## What is in the starting directory

[`demos/start/`](start):

- `Warehouse.scala`: the domain code, already written: `deliver` and `ship` return `Either[Rejected, Product]`
- `project.scala`: Scala 3, munit, ScalaCheck and the scala-allium modules (no download on stage)
- `CLAUDE.md`: the project rules for the AI: where specs live, the tag convention, "do not edit the gate,
  never weaken a test". Show it in demo 2: it is how you keep the agent inside the lines.

There is no spec and no test. The demos write them.

## Reset

`./demos/setup.sh` again. Inside the demo directory, every step can also be undone with git
(`git stash`, `git checkout .`): the guides commit after each step.
