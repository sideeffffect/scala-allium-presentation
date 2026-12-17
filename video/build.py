# /// script
# requires-python = ">=3.11"
# dependencies = ["kokoro-onnx>=0.4", "soundfile", "numpy"]
# ///
"""Builds out/video/scala-allium.mp4: slides + terminal demo + a synthetic voiceover.

    uv run video/build.py            # uses the recorded clips in out/video/clips, records missing ones
    uv run video/build.py --record   # records the whole terminal demo again (runs Claude Code)

See video/README.md for what it needs.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
VIDEO = ROOT / "video"
OUT = ROOT / "out" / "video"
SLIDES = ROOT / "out" / "slides"
CLIPS = OUT / "clips"
TTS = OUT / "tts"
SEGMENTS = OUT / "segments"
WORK = OUT / "work"
DEMO_DIR = Path("/var/tmp/allium-demo")  # outside $HOME: munit prints absolute paths
MODEL_DIR = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro-onnx"))
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

FPS = 30
SR = 24000  # Kokoro's sample rate
LEAD, TAIL = 0.5, 0.9  # silence around each segment, seconds
SENTENCE_PAUSE, PARAGRAPH_PAUSE = 0.30, 0.65
MAX_SPEEDUP = 1.25  # of a terminal clip

# How to say what is written. Applied to the spoken text only; subtitles keep the written form.
SAY = [
    (r"\bLLM\b", "L L M"),
    (r"\bLLMs\b", "L L Ms"),
    (r"\bA I\b", "A.I."),
    (r"\bAI\b", "A.I."),
    (r"\bCLI\b", "C L I"),
    (r"\bmunit\b", "M unit"),
    (r"\bSHA 256\b", "shaa two fifty-six"),
    (r"\bScala 2\.13\b", "Scala two thirteen"),
    (r"\bTLA plus\b", "T L A plus"),
    (r"\bCLAUDE dot md\b", "Claude dot M D"),
    (r"\bOAuth\b", "oh auth"),
    (r"\bJuxt\b", "Juxt"),
    (r"\bid\b", "I D"),
    (r"\bids\b", "I Ds"),
    (r"\bdistill\b", "distil"),
    (r"\bScala\b", "Skahla"),  # not "Skayla"
    (r"\bscala\b", "skahla"),
]


@dataclass
class Segment:
    kind: str  # "slide" | "demo"
    ref: str  # page number or tape name
    paragraphs: list[list[str]]  # paragraphs of sentences


def run(*cmd, **kw):
    print("+", " ".join(str(c) for c in cmd)[:200], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def parse_narration() -> list[Segment]:
    segments: list[Segment] = []
    text = (VIDEO / "narration.md").read_text()
    for m in re.finditer(r"<!-- (slide|demo): (\S+) -->\n(.*?)(?=<!-- (?:slide|demo):|\Z)", text, re.S):
        paragraphs = []
        for para in re.split(r"\n\s*\n", m.group(3).strip()):
            para = " ".join(para.split())
            if para:
                paragraphs.append([s for s in re.split(r"(?<=[.!?])\s+", para) if s])
        segments.append(Segment(m.group(1), m.group(2), paragraphs))
    return segments


def spoken(sentence: str) -> str:
    for pattern, repl in SAY:
        sentence = re.sub(pattern, repl, sentence)
    return sentence


# ---------- slides ----------


def ensure_slides(segments):
    pages = [int(s.ref) for s in segments if s.kind == "slide"]
    newest = max(p.stat().st_mtime for p in [ROOT / "SLIDES.md", ROOT / "render-slides.scala"])
    pngs = [SLIDES / f"slide.{p:03d}.png" for p in pages]
    if not all(p.exists() and p.stat().st_mtime > newest for p in pngs):
        run("scala-cli", "run", "render-slides.scala", "--", "--png", cwd=ROOT)


# ---------- terminal demo ----------

TAPE_HEADER = """\
Set Shell bash
Set FontSize 21
Set Width 1920
Set Height 1080
Set Padding 36
Set Theme "Catppuccin Mocha"
Set TypingSpeed 35ms
Set Framerate {fps}
Set WindowBar Colorful
Set CursorBlink false
Hide
Type "source {env} && clear"
Enter
Sleep 500ms
Show
Sleep 600ms
"""

DEMO_ENV = """\
cd {demo}
export PATH="$HOME/.cache/allium-cli/3.10.0:$PATH"
export PS1='\\[\\e[1;32m\\]$\\[\\e[0m\\] '
export SNIPPETS={repo}/demos/snippets
# Claude Code, headless, with only the Allium plugin (no personal settings), allowed to edit files and run the
# build and the allium CLI
ai() {{ claude -p "$*" --setting-sources project,local --strict-mcp-config --plugin-dir {plugin} \\
  --permission-mode acceptEdits --allowedTools Read Grep Glob \\
  'Bash(scala-cli *)' 'Bash(allium *)' 'Bash(git diff*)' 'Bash(git status*)' 2>/dev/null; }}
alias t='scala-cli test . 2>&1 | grep -E "^specs/|^001-stock|==> |finished:"'
"""


def record_demo(segments, force: bool):
    names = [s.ref for s in segments if s.kind == "demo"]
    if not force and all((CLIPS / f"{n}.mp4").exists() for n in names):
        return
    for tool in ["vhs", "ttyd", "claude", "scala-cli", "jq"]:
        if not shutil.which(tool):
            sys.exit(f"`{tool}` is not on PATH (needed to record the demo)")
    CLIPS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    # the demo is one story: every recording starts again from a fresh project
    run(ROOT / "demos" / "setup.sh", DEMO_DIR)
    env = WORK / "demo-env.sh"
    plugins = sorted((Path.home() / ".claude/plugins/cache/juxt-plugins/allium").glob("*"),
                     key=lambda p: [int(x) for x in re.findall(r"\d+", p.name)])
    if not plugins:
        sys.exit("the Allium plugin is not installed: claude plugin install allium@juxt-plugins")
    env.write_text(DEMO_ENV.format(demo=DEMO_DIR, repo=ROOT, plugin=plugins[-1]))
    for n in names:
        tape = WORK / f"{n}.tape"
        tape.write_text(TAPE_HEADER.format(fps=FPS, env=env) + (VIDEO / "tapes" / f"{n}.tape").read_text())
        run("vhs", "-q", tape, "-o", CLIPS / f"{n}.mp4")
    log = subprocess.run(["git", "log", "--oneline"], cwd=DEMO_DIR, capture_output=True, text=True).stdout
    print("demo history:\n" + log)


# ---------- voice ----------

_kokoro = None


def kokoro():
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro

        MODEL_DIR.mkdir(parents=True, exist_ok=True)
        for f in ["kokoro-v1.0.onnx", "voices-v1.0.bin"]:
            if not (MODEL_DIR / f).exists():
                print(f"downloading {f}", flush=True)
                urllib.request.urlretrieve(MODEL_URL + f, MODEL_DIR / f)
        _kokoro = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
    return _kokoro


def say(sentence: str, voice: str, speed: float) -> np.ndarray:
    text = spoken(sentence)
    key = hashlib.sha256(json.dumps([text, voice, speed]).encode()).hexdigest()[:16]
    f = TTS / f"{key}.wav"
    if not f.exists():
        TTS.mkdir(parents=True, exist_ok=True)
        audio, sr = kokoro().create(text, voice=voice, speed=speed, lang="en-us")
        assert sr == SR
        sf.write(f, audio, SR)
    audio, _ = sf.read(f, dtype="float32")
    return audio


def silence(seconds: float) -> np.ndarray:
    return np.zeros(int(seconds * SR), dtype=np.float32)


def narrate(seg: Segment, voice: str, speed: float):
    """Audio of a segment, and (start, end, text) of each sentence, relative to the segment."""
    parts, cues, t = [silence(LEAD)], [], LEAD
    for pi, para in enumerate(seg.paragraphs):
        if pi:
            parts.append(silence(PARAGRAPH_PAUSE - SENTENCE_PAUSE))
            t += PARAGRAPH_PAUSE - SENTENCE_PAUSE
        for si, sentence in enumerate(para):
            if pi or si:
                parts.append(silence(SENTENCE_PAUSE))
                t += SENTENCE_PAUSE
            a = say(sentence, voice, speed)
            cues.append((t, t + len(a) / SR, sentence))
            parts.append(a)
            t += len(a) / SR
    parts.append(silence(TAIL))
    return np.concatenate(parts), cues


# ---------- assembly ----------


def duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout
    return float(out)


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def build_segment(i: int, seg: Segment, audio: np.ndarray) -> tuple[Path, float]:
    SEGMENTS.mkdir(parents=True, exist_ok=True)
    wav = SEGMENTS / f"{i:03d}.wav"
    mp4 = SEGMENTS / f"{i:03d}.mp4"
    a = len(audio) / SR
    if seg.kind == "slide":
        d = a
        sf.write(wav, audio, SR)
        src = SLIDES / f"slide.{int(seg.ref):03d}.png"
        inputs = ["-loop", "1", "-framerate", str(FPS), "-i", src]
        vf = "scale=1920:1080,format=yuv420p"
        extra = ["-tune", "stillimage"]
    else:
        clip = CLIPS / f"{seg.ref}.mp4"
        c = duration(clip)
        # a clip much longer than its narration plays a little faster, so the voice does not stop for long
        speed = min(MAX_SPEEDUP, max(1.0, (c + 0.5) / (a + 1.0)))
        c /= speed
        d = max(a, c + 0.5)
        sf.write(wav, np.concatenate([audio, silence(d - a)]), SR)
        inputs = ["-i", clip]
        vf = (f"setpts=PTS/{speed:.4f},scale=1920:1080,"
              f"tpad=stop_mode=clone:stop_duration={d - c + 1:.3f},format=yuv420p")
        extra = []
    run("ffmpeg", "-y", "-v", "error", *inputs, "-i", wav, "-vf", vf, "-t", f"{d:.3f}",
        "-map", "0:v", "-map", "1:a", *ENC, *extra, mp4)
    return mp4, duration(mp4)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


CHAPTERS = {  # first page of each part
    "1": "Allium + Scala", "3": "1. The problem", "7": "2. What is Allium?", "11": "3. Working with Allium",
    "15": "Live demo 1: specify", "18": "4. The gap scala-allium closes", "22": "Live demo 2: capture",
    "36": "Gherkin and invariants", "24": "5. Lessons from production", "26": "Wrapping up",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true", help="record the terminal demo again")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--only", help="build only segments whose ref matches this regex (for previews)")
    args = ap.parse_args()

    segments = parse_narration()
    if args.only:
        segments = [s for s in segments if re.fullmatch(args.only, s.ref)]
    ensure_slides(segments)
    record_demo(segments, args.record)

    files, cues, chapters, t = [], [], [], 0.0
    for i, seg in enumerate(segments):
        audio, seg_cues = narrate(seg, args.voice, args.speed)
        mp4, d = build_segment(i, seg, audio)
        files.append(mp4)
        cues += [(t + s, t + e, txt) for s, e, txt in seg_cues]
        if seg.kind == "slide" and seg.ref in CHAPTERS:
            chapters.append((t, CHAPTERS[seg.ref]))
        print(f"  {seg.kind} {seg.ref}: {d:.1f}s", flush=True)
        t += d

    name = "scala-allium" if not args.only else "preview"
    (WORK).mkdir(parents=True, exist_ok=True)
    (WORK / "concat.txt").write_text("".join(f"file '{f}'\n" for f in files))
    meta = [";FFMETADATA1", "title=Allium + Scala: specs that the build can hold you to"]
    for k, (start, title) in enumerate(chapters):
        end = chapters[k + 1][0] if k + 1 < len(chapters) else t
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(end * 1000)}", f"title={title}"]
    (WORK / "chapters.txt").write_text("\n".join(meta) + "\n")
    srt = OUT / f"{name}.srt"
    srt.write_text("".join(f"{k}\n{srt_time(s)} --> {srt_time(e)}\n{txt}\n\n" for k, (s, e, txt) in enumerate(cues, 1)))
    raw = WORK / "concat.mp4"
    run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", WORK / "concat.txt", "-c", "copy", raw)
    final = OUT / f"{name}.mp4"
    run("ffmpeg", "-y", "-v", "error", "-i", raw, "-i", WORK / "chapters.txt", "-i", srt,
        "-map", "0:v", "-map", "0:a", "-map", "2:s", "-map_metadata", "1", "-map_chapters", "1",
        "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-movflags", "+faststart", final)
    print(f"wrote {final} ({t / 60:.1f} min) and {srt}")


if __name__ == "__main__":
    main()
