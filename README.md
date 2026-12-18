# scala-allium-presentation

A 28-minute talk in two parts, each a problem and the tool that solves it:

1. **[Allium](https://juxt.github.io/allium/)**, the behavioural specification language by JUXT.
   Problem: with no precise intent, the tests agree with the code's bugs. Allium writes the intent down
   as a spec, and its skills even write the tests from it.
2. **[scala-allium](https://github.com/Chili-Piper/scala-allium)**. Problem: nothing checks that those tests
   stay. scala-allium fails the build when an obligation of `allium plan` has no test and no written reason.
   It is an ordinary, exact unit test: no LLM, same spec and same tests give the same verdict every time.

In one line: **Allium writes the tests. scala-allium keeps them.**

- Slides: [`SLIDES.md`](SLIDES.md) ([Marp](https://marp.app)); the PDF is an artifact of each CI run
- Live demos: [`demos/`](demos): step-by-step scripts for the two live coding sessions (Claude Code + the Allium
  plugin + scala-allium), a starting project and a setup script
- Runnable examples: [`examples/`](examples), each a self-contained [scala-cli](https://scala-cli.virtuslab.org) project

## Live demos

1. [Specify](demos/1-specify.md) (~4 min): `/allium:elicit` writes the warehouse spec; `allium check`, `allium plan`
2. [Capture](demos/2-capture.md) (~9 min): the scala-allium gate goes red, `/allium:propagate` writes tagged tests,
   green; then the spec grows and the gate goes red again

Prepare with `./demos/setup.sh` (see [demos/README.md](demos/README.md)). The examples below are the known-good
fallbacks for both demos.

## Adopt it in your project

1. Add the test dependencies `com.chilipiper::allium-gate` and `com.chilipiper::allium-munit` (0.1.1;
   see [`examples/02-munit-gate/project.scala`](examples/02-munit-gate/project.scala)).
2. Copy the gate suite from example 02 and tag one existing suite with `obligation:<id>`.
3. List the other gaps in `specs/plan/pending.json`, and close them one by one.

## Examples

All examples use the same spec, a tiny warehouse: [`specs/001-stock.allium`](examples/01-plan/specs/001-stock.allium).

| # | What it shows | Run |
|---|---|---|
| 01 | `allium plan` decoded into typed obligations; the gate with no tests: all missing | `cd examples/01-plan && scala-cli run .` |
| 02 | munit tests tagged `obligation:<id>`, the gate as a test, `out-of-scope.json` and `pending.json` | `cd examples/02-munit-gate && scala-cli test .` |
| 03 | Gherkin scenarios run by Cucumber, tagged `@obligation:<id>`; the invariant as a "for any sequence" step | `cd examples/03-gherkin && scala-cli test .` |
| 04 | `InvariantProperty`: the invariant after every step of random operation sequences; it catches a buggy `ship` | `cd examples/04-invariant-property && scala-cli test .` |

Run each example from its own directory: the gate finds the `specs/` directory by walking up from the working
directory. The first run downloads the pinned `allium` CLI into `~/.cache/allium-cli`.

To see the gate fail, remove one `.tag(obligation(...))` from
[`WarehouseSuite.test.scala`](examples/02-munit-gate/WarehouseSuite.test.scala) and run example 02 again.

## Slides

```bash
npm install -g @mermaid-js/mermaid-cli   # once
scala-cli run render-slides.scala        # writes out/SLIDES.pdf
```

Needs Node (`npx`) and Chrome or Chromium (or set `CHROME_PATH`). Mermaid blocks in `SLIDES.md` become SVG images.

## Video

[`video/`](video) builds the talk as a video: the slides, a recorded terminal demo, and a synthetic voiceover
(Kokoro, a local text-to-speech model). `uv run video/build.py --record`; see [`video/README.md`](video/README.md).

## References

- Allium: https://juxt.github.io/allium/ · https://github.com/juxt/allium
- scala-allium: https://github.com/Chili-Piper/scala-allium
- Developer Voices, [What's Worth Knowing In AI Right Now? (with Henry Garner)](https://www.youtube.com/watch?v=43lsrgkhJ8c)
- Modern Software Engineering, [The Industry Is Catching Up: The Only Way to Generate AI Code That Works](https://www.youtube.com/watch?v=EkH_uoybj8k)
