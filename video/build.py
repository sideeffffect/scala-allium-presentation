# /// script
# requires-python = ">=3.11"
# dependencies = ["kokoro-onnx>=0.4", "soundfile", "numpy"]
# ///
"""Builds out/video/<name>.mp4 from slide PNGs + VHS terminal clips + a Kokoro voiceover.

Copy to <repo>/video/build.py. Run from anywhere:
    uv run video/build.py                 # records missing clips, reuses the rest
    uv run video/build.py --record        # records every terminal clip again
    uv run video/build.py --only 'd2-.*'  # preview: only matching segments -> out/video/preview.mp4
    uv run video/build.py --voice am_michael --speed 1.05

Project inputs (all under <repo>/video/ unless noted):
    narration.md   voiceover script with markers (see SKILL.md)
    tapes/*.tape   one VHS scene per `demo:` marker (body only; header is added here)
    demo-env.sh    optional: sourced (hidden) before each tape; {demo} and {repo} are substituted
    setup.sh       optional: `setup.sh <demo-dir>` creates a fresh demo project before recording
    say.tsv        optional: `regex<TAB>spoken form` pronunciation fixes, applied to speech only
    ../out/slides/slide.NNN.png   1920x1080 slide images (render-slides.scala -- --png)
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
CLIPS, TTS, SEGMENTS, WORK = OUT / "clips", OUT / "tts", OUT / "segments", OUT / "work"
# Outside $HOME so tools that print absolute paths do not leak the username into the video.
DEMO_DIR = Path(os.environ.get("DEMO_DIR", f"/var/tmp/{ROOT.name}-demo"))
MODEL_DIR = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro-onnx"))
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"

FPS, SR = 30, 24000  # SR = Kokoro's sample rate
LEAD, TAIL = 0.5, 0.9  # silence around each segment, seconds
SENTENCE_PAUSE, PARAGRAPH_PAUSE = 0.30, 0.65
MAX_SPEEDUP = 1.25  # max playback speed-up of a terminal clip longer than its narration

# Generic fixes for Kokoro (espeak) + English tech talk. Project fixes go in video/say.tsv.
SAY = [
    (r"\bLLMs\b", "L L Ms"), (r"\bLLM\b", "L L M"), (r"\bAI\b", "A.I."), (r"\bCLI\b", "C L I"),
    (r"\bAPI\b", "A P I"), (r"\bAPIs\b", "A P Is"), (r"\bOAuth\b", "oh auth"), (r"\bJSON\b", "jay son"),
    (r"\bid\b", "I D"), (r"\bids\b", "I Ds"), (r"\bScala\b", "Skahla"), (r"\bscala\b", "skahla"),
]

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
Type "{source}clear"
Enter
Sleep 500ms
Show
Sleep 600ms
"""


@dataclass
class Segment:
    kind: str  # "slide" | "demo"
    ref: str  # page number or tape name
    chapter: str | None
    paragraphs: list[list[str]]


def run(*cmd, **kw):
    print("+", " ".join(str(c) for c in cmd)[:200], flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def parse_narration() -> tuple[str, list[Segment]]:
    text = (VIDEO / "narration.md").read_text()
    title = (re.search(r"^title:\s*(.+)$", text, re.M) or [None, ROOT.name])[1].strip()
    segments = []
    marker = r"<!-- (slide|demo): (\S+)(?: chapter=\"([^\"]+)\")? -->"
    for m in re.finditer(marker + r"\n(.*?)(?=<!-- (?:slide|demo):|\Z)", text, re.S):
        paragraphs = []
        for para in re.split(r"\n\s*\n", m.group(4).strip()):
            para = " ".join(para.split())
            if para:
                paragraphs.append([s for s in re.split(r"(?<=[.!?])\s+", para) if s])
        segments.append(Segment(m.group(1), m.group(2), m.group(3), paragraphs))
    return title, segments


def say_rules():
    rules = list(SAY)
    f = VIDEO / "say.tsv"
    if f.exists():
        for line in f.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                pat, repl = line.split("\t", 1)
                rules.insert(0, (pat, repl))  # project rules win
    return rules


def spoken(sentence: str, rules) -> str:
    for pattern, repl in rules:
        sentence = re.sub(pattern, repl, sentence)
    return sentence


# ---------- slides ----------


def ensure_slides(segments):
    pages = [int(s.ref) for s in segments if s.kind == "slide"]
    if not pages:
        return
    sources = [p for p in [ROOT / "SLIDES.md", ROOT / "render-slides.scala"] if p.exists()]
    newest = max((p.stat().st_mtime for p in sources), default=0)
    pngs = [SLIDES / f"slide.{p:03d}.png" for p in pages]
    if not all(p.exists() and p.stat().st_mtime > newest for p in pngs):
        run("scala-cli", "run", "render-slides.scala", "--", "--png", cwd=ROOT)


# ---------- terminal demo ----------


def record_demo(segments, force: bool):
    names = [s.ref for s in segments if s.kind == "demo"]
    todo = names if force else [n for n in names if not (CLIPS / f"{n}.mp4").exists()]
    if not todo:
        return
    for tool in ["vhs", "ttyd", "ffmpeg"]:
        if not shutil.which(tool):
            sys.exit(f"`{tool}` is not on PATH (needed to record the demo)")
    CLIPS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    if force and (VIDEO / "setup.sh").exists():
        # the demo is one story: a full recording starts again from a fresh project
        run("bash", VIDEO / "setup.sh", DEMO_DIR)
    source = ""
    if (VIDEO / "demo-env.sh").exists():
        env = WORK / "demo-env.sh"
        env.write_text((VIDEO / "demo-env.sh").read_text().replace("{demo}", str(DEMO_DIR)).replace("{repo}", str(ROOT)))
        source = f"source {env} && "
    for n in todo:
        tape = WORK / f"{n}.tape"
        tape.write_text(TAPE_HEADER.format(fps=FPS, source=source) + (VIDEO / "tapes" / f"{n}.tape").read_text())
        run("vhs", "-q", tape, "-o", CLIPS / f"{n}.mp4")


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


def say(sentence: str, voice: str, speed: float, rules=None) -> np.ndarray:
    text = spoken(sentence, rules if rules is not None else say_rules())
    key = hashlib.sha256(json.dumps([text, voice, speed]).encode()).hexdigest()[:16]
    f = TTS / f"{key}.wav"  # cache per sentence: editing one sentence re-synthesises only that one
    if not f.exists():
        TTS.mkdir(parents=True, exist_ok=True)
        audio, sr = kokoro().create(text, voice=voice, speed=speed, lang="en-us")
        assert sr == SR
        sf.write(f, audio, SR)
    audio, _ = sf.read(f, dtype="float32")
    return audio


def silence(seconds: float) -> np.ndarray:
    return np.zeros(int(seconds * SR), dtype=np.float32)


def narrate(seg: Segment, voice: str, speed: float, rules):
    """Audio of a segment, and (start, end, text) of each sentence relative to the segment."""
    parts, cues, t = [silence(LEAD)], [], LEAD
    for pi, para in enumerate(seg.paragraphs):
        for si, sentence in enumerate(para):
            if pi or si:
                gap = PARAGRAPH_PAUSE if si == 0 else SENTENCE_PAUSE
                parts.append(silence(gap))
                t += gap
            a = say(sentence, voice, speed, rules)
            cues.append((t, t + len(a) / SR, sentence))
            parts.append(a)
            t += len(a) / SR
    parts.append(silence(TAIL))
    return np.concatenate(parts), cues


# ---------- assembly ----------


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(out)


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def build_segment(i: int, seg: Segment, audio: np.ndarray) -> tuple[Path, float]:
    SEGMENTS.mkdir(parents=True, exist_ok=True)
    wav, mp4 = SEGMENTS / f"{i:03d}.wav", SEGMENTS / f"{i:03d}.mp4"
    a = len(audio) / SR
    if seg.kind == "slide":
        d = a
        sf.write(wav, audio, SR)
        inputs = ["-loop", "1", "-framerate", str(FPS), "-i", SLIDES / f"slide.{int(seg.ref):03d}.png"]
        vf, extra = "scale=1920:1080,format=yuv420p", ["-tune", "stillimage"]
    else:
        clip = CLIPS / f"{seg.ref}.mp4"
        c = duration(clip)
        speed = min(MAX_SPEEDUP, max(1.0, (c + 0.5) / (a + 1.0)))
        c /= speed
        d = max(a, c + 0.5)  # narration longer than the clip -> freeze the last frame
        sf.write(wav, np.concatenate([audio, silence(d - a)]), SR)
        inputs = ["-i", clip]
        vf = f"setpts=PTS/{speed:.4f},scale=1920:1080,tpad=stop_mode=clone:stop_duration={d - c + 1:.3f},format=yuv420p"
        extra = []
    run("ffmpeg", "-y", "-v", "error", *inputs, "-i", wav, "-vf", vf, "-t", f"{d:.3f}",
        "-map", "0:v", "-map", "1:a", *ENC, *extra, mp4)
    return mp4, duration(mp4)


def srt_time(t: float) -> str:
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--record", action="store_true", help="record every terminal clip again")
    ap.add_argument("--voice", default="af_heart")
    ap.add_argument("--speed", type=float, default=0.9)  # Kokoro at 1.0 speaks ~185 wpm: too fast
    ap.add_argument("--only", help="build only segments whose ref fully matches this regex (preview)")
    ap.add_argument("--name", default=ROOT.name, help="output file name (without .mp4)")
    args = ap.parse_args()

    title, segments = parse_narration()
    if args.only:
        segments = [s for s in segments if re.fullmatch(args.only, s.ref)]
    ensure_slides(segments)
    record_demo(segments, args.record)
    rules = say_rules()

    files, cues, chapters, t = [], [], [], 0.0
    for i, seg in enumerate(segments):
        audio, seg_cues = narrate(seg, args.voice, args.speed, rules)
        mp4, d = build_segment(i, seg, audio)
        files.append(mp4)
        cues += [(t + s, t + e, txt) for s, e, txt in seg_cues]
        if seg.chapter:
            chapters.append((t, seg.chapter))
        print(f"  {i:03d} {seg.kind} {seg.ref}: {d:.1f}s @ {t:.1f}s", flush=True)
        t += d

    name = "preview" if args.only else args.name
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "concat.txt").write_text("".join(f"file '{f}'\n" for f in files))
    meta = [";FFMETADATA1", f"title={title}"]
    for k, (start, ch) in enumerate(chapters):
        end = chapters[k + 1][0] if k + 1 < len(chapters) else t
        meta += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(start * 1000)}", f"END={int(end * 1000)}", f"title={ch}"]
    (WORK / "chapters.txt").write_text("\n".join(meta) + "\n")
    srt = OUT / f"{name}.srt"
    srt.write_text("".join(f"{k}\n{srt_time(s)} --> {srt_time(e)}\n{txt}\n\n" for k, (s, e, txt) in enumerate(cues, 1)))
    raw = WORK / "concat.mp4"
    run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", WORK / "concat.txt", "-c", "copy", raw)
    final = OUT / f"{name}.mp4"
    run("ffmpeg", "-y", "-v", "error", "-i", raw, "-i", WORK / "chapters.txt", "-i", srt,
        "-map", "0:v", "-map", "0:a", "-map", "2:s", "-map_metadata", "1", "-map_chapters", "1",
        "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-movflags", "+faststart", final)
    print(f"wrote {final} ({t / 60:.1f} min) and {srt}")


if __name__ == "__main__":
    main()
