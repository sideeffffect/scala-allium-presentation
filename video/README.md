# The talk as a video

`build.py` makes `out/video/scala-allium.mp4`: the slides and a recorded terminal demo, with a synthetic
voiceover, subtitles and chapters.

| Part | Made with |
|---|---|
| slides | `render-slides.scala -- --png` (Marp): one 1920×1080 PNG per page |
| terminal demo | [VHS](https://github.com/charmbracelet/vhs) runs [`tapes/*.tape`](tapes) in a real shell: `scala-cli`, the `allium` CLI, and Claude Code (`claude -p`) |
| voiceover | [Kokoro-82M](https://huggingface.co/hexgrad/Kokoro-82M) through `kokoro-onnx`, locally: no text leaves the machine |
| assembly | `ffmpeg`: each slide or clip lasts as long as its narration; loudness normalized; chapters; subtitles |

The script of the voiceover is [`narration.md`](narration.md). It says which slide or clip goes with which text.

## Build

Needs: everything for the slides (see the top-level README), `uv`, `ffmpeg`, and, to record the demo, `vhs`,
`ttyd`, `jq`, and Claude Code with the Allium plugin (`claude plugin install allium@juxt-plugins`).

```bash
uv run video/build.py --record    # first time: records the demo (Claude Code runs 4 times, ~10 min)
uv run video/build.py             # later: reuses the recorded clips, re-synthesizes changed sentences only
```

Options: `--voice af_heart` (any Kokoro voice), `--speed 1.0`, `--only 'd2-.*|23'` (a preview of some segments).

The Kokoro model (~350 MB) is downloaded to `~/.cache/kokoro-onnx` on the first run.

## How the demo is recorded

- Every recording starts from a fresh project: `demos/setup.sh /var/tmp/allium-demo`. The directory is outside
  `$HOME` because munit prints absolute paths.
- The tapes run in order, on the same project: each step builds on the one before, as in the live demo.
- `ai` is a shell function for `claude -p … --permission-mode acceptEdits`. The tape hides the wait while Claude
  works (VHS `Hide` / `Wait` / `Show`); `time` prints how long it really took.
- `t` runs `scala-cli test .` and keeps only the lines of the gate.
- The AI writes different code each time. Look at the result before you publish it, and record again if a step
  went wrong.
