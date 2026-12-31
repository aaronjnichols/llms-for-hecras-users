"""Build the Lesson 1 video: speech, frames, captions, chapters, and the final MP4.

Usage: python build.py <assets folder> <voice model folder> <build folder> <stage>
Stages: speech, frames, final. Run them in that order.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from lesson import Scene, scenes

VOICE, SPEED, RATE = "af_heart", 0.94, 24_000
LEAD_S, BEAT_GAP_S, TAIL_S, FPS = 0.5, 0.6, 1.0, 30
CHROMIUM = "/opt/pw-browsers/chromium"
STAGE = Path(__file__).with_name("stage.html")

# Written form to spoken form. Captions keep the written form.
SPOKEN = [
    (r"HEC-RAS", "heck rass"),
    (r"HECRAS-Course", "heck rass course"),
    (r"\bHEC\b", "heck"),
    (r"FIRST_RUN_RESULTS", "first run results"),
    (r"SETUP COMPLETE", "setup complete"),
    (r"SETUP FAILED", "setup failed"),
    (r"\bPASS\b", "pass"),
    (r"AGENTS dot M D", "agents dot M D"),
    (r"\bLLMs\b", "L L Ms"),
    (r"\bLLM\b", "L L M"),
    (r"GPT-6\.(\d) ", r"G P T six point \1 "),
    (r"GPT-6 ", "G P T six "),
    (r"ChatGPT|chatgpt", "Chat G P T"),
    (r"7\.0\.1", "seven point oh point one"),
    (r"7\.0\.2", "seven point oh point two"),
    (r"Python 3\.13", "Python three point thirteen"),
    (r"river station 5\.41", "river station five point four one"),
    (r"217\.8", "two hundred seventeen point eight"),
    (r"17C", "seventeen C"),
    (r"\bdot venv\b", "dot V env"),
    (r"\bZIP\b", "zip"),
    (r"\bUSGS\b", "U S G S"),
    (r"\bHDF\b", "H D F"),
    (r"\bIT group\b", "I T group"),
    (r"Tangipahoa", "Tanjipahoe"),
    (r"(\d+)-year", r"\1 year"),
    (r"(\d),(\d{3})", r"\1\2"),
]


def spoken(text: str) -> str:
    for pattern, value in SPOKEN:
        text = re.sub(pattern, value, text)
    return text


def speech_path(build: Path, text: str) -> Path:
    key = hashlib.sha256(f"{VOICE}|{SPEED}|{spoken(text)}".encode()).hexdigest()[:16]
    return build / "speech" / f"{key}.wav"


def make_speech(job: tuple[Path, Path, list[str]]) -> int:
    import onnxruntime as ort
    import soundfile as sf
    from kokoro_onnx import Kokoro

    models, build, lines = job
    options = ort.SessionOptions()
    options.intra_op_num_threads = 1
    session = ort.InferenceSession(str(models / "kokoro-v1.0.onnx"), options)
    voice = Kokoro.from_session(session, str(models / "voices-v1.0.bin"))
    for text in lines:
        audio, rate = voice.create(spoken(text), voice=VOICE, speed=SPEED, lang="en-us")
        assert rate == RATE
        sf.write(speech_path(build, text), audio, rate)
    return len(lines)


def timeline(build: Path, all_scenes: list[Scene]) -> list[dict]:
    """Return start times from the recorded speech. Beat times are relative to the scene."""
    import soundfile as sf

    plan, clock = [], 0.0
    for scene in all_scenes:
        t, beats, ends = LEAD_S, [], []
        for text in scene.say:
            length = sf.info(speech_path(build, text)).duration
            beats.append(round(t, 3))
            ends.append(round(t + length, 3))
            t += length + BEAT_GAP_S
        frames = round((t - BEAT_GAP_S + TAIL_S) * FPS)
        plan.append({"id": scene.id, "start": clock, "beats": beats, "ends": ends, "n": frames})
        clock += frames / FPS
    return plan


def page_html(scene: Scene) -> str:
    foot = f'<div class="foot"><span>{scene.chapter}</span><span>Lesson 1</span></div>'
    return scene.html + foot


def make_frames(job: tuple[Path, Path, list[tuple[Scene, dict]]]) -> int:
    """Render one still for each visible change and record how long it stays on screen."""
    from playwright.sync_api import sync_playwright

    _, build, work = job
    count = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROMIUM)
        page = browser.new_page(viewport={"width": 1920, "height": 1080})
        page.on("pageerror", lambda e: print("PAGE ERROR", e))
        page.goto(STAGE.as_uri())
        for scene, plan in work:
            folder = build / "frames" / scene.id
            folder.mkdir(parents=True, exist_ok=True)
            page.evaluate(
                "([h, c, b]) => load(h, c, b)", [page_html(scene), scene.cls, plan["beats"]]
            )
            last, runs = None, []
            for f in range(plan["n"]):
                key = page.evaluate("t => seek(t)", f / FPS)
                if key != last:
                    name = f"{f:05d}.jpg"
                    page.screenshot(path=folder / name, type="jpeg", quality=94)
                    runs.append([name, 0])
                    last = key
                    count += 1
                runs[-1][1] += 1
            lines = "".join(f"file '{folder / n}'\nduration {c / FPS:.6f}\n" for n, c in runs)
            (folder / "list.txt").write_text(lines + f"file '{folder / runs[-1][0]}'\n")
            encode_scene(folder, plan["n"], build / "scenes" / f"{scene.id}.mp4")
        browser.close()
    return count


def encode_scene(folder: Path, frames: int, out: Path) -> None:
    out.parent.mkdir(exist_ok=True)
    run = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0"]
    run += ["-i", str(folder / "list.txt"), "-vf", f"fps={FPS},format=yuv420p"]
    run += ["-frames:v", str(frames), "-c:v", "libx264", "-preset", "medium", "-crf", "20"]
    run += ["-tune", "animation", "-g", "150", "-threads", "1", str(out)]
    subprocess.run(run, check=True)


def split(items: list, weights: list[float], parts: int) -> list[list]:
    """Balance items over workers, longest first."""
    groups: list[list] = [[] for _ in range(parts)]
    loads = [0.0] * parts
    for i in sorted(range(len(items)), key=lambda i: -weights[i]):
        k = loads.index(min(loads))
        groups[k].append(items[i])
        loads[k] += weights[i]
    return [g for g in groups if g]


def stamp(seconds: float, mark: str = ",") -> str:
    ms = round(seconds * 1000)
    h, m, s = ms // 3_600_000, ms // 60_000 % 60, ms // 1000 % 60
    return f"{h:02d}:{m:02d}:{s:02d}{mark}{ms % 1000:03d}"


def caption_parts(text: str, limit: int = 84) -> list[str]:
    parts, line = [], ""
    for word in text.split():
        if line and (len(line) + len(word) + 1 > limit or (line[-1] in ".?!:" and len(line) > 30)):
            parts.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return [*parts, line]


def finish(build: Path, all_scenes: list[Scene], plan: list[dict]) -> None:
    import numpy as np
    import soundfile as sf

    total = plan[-1]["start"] + plan[-1]["n"] / FPS
    audio = np.zeros(round(total * RATE), dtype=np.float32)
    captions, chapters, seen = [], [], None
    for scene, row in zip(all_scenes, plan, strict=True):
        if scene.chapter != seen:
            chapters.append((row["start"], scene.chapter))
            seen = scene.chapter
        for text, start, end in zip(scene.say, row["beats"], row["ends"], strict=True):
            data, _ = sf.read(speech_path(build, text), dtype="float32")
            at = round((row["start"] + start) * RATE)
            audio[at : at + len(data)] += data
            parts = caption_parts(text)
            size, clock = sum(map(len, parts)), row["start"] + start
            for part in parts:
                stop = clock + (end - start) * len(part) / size
                captions.append((clock, stop, part))
                clock = stop
    sf.write(build / "voice.wav", audio, RATE)
    srt = [f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(captions, 1)]
    (build / "lesson01.srt").write_text("\n".join(srt), encoding="utf-8")
    marks = "".join(f"{stamp(a)[3:8]} {name}\n" for a, name in chapters)
    (build / "chapters.txt").write_text(marks)
    meta = ";FFMETADATA1\ntitle=Lesson 1: Set up your computer and meet ChatGPT\n"
    stops = [a for a, _ in chapters[1:]] + [total]
    for (a, name), b in zip(chapters, stops, strict=True):
        meta += (
            f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={a * 1000:.0f}\nEND={b * 1000:.0f}\ntitle={name}\n"
        )
    (build / "meta.txt").write_text(meta)
    (build / "scenes.txt").write_text(
        "".join(f"file '{build / 'scenes' / (s.id + '.mp4')}'\n" for s in all_scenes)
    )
    run = ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0"]
    run += ["-i", str(build / "scenes.txt"), "-i", str(build / "voice.wav")]
    run += ["-i", str(build / "lesson01.srt"), "-i", str(build / "meta.txt")]
    run += ["-map", "0:v", "-map", "1:a", "-map", "2:s", "-map_metadata", "3", "-c:v", "copy"]
    run += ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "128k"]
    run += ["-c:s", "mov_text", "-metadata:s:s:0", "language=eng", "-movflags", "+faststart"]
    subprocess.run([*run, str(build / "lesson01.mp4")], check=True)
    print(marks, f"Total {stamp(total)[:8]}")


def narration(build: Path, all_scenes: list[Scene], plan: list[dict]) -> str:
    """Return the script as Markdown, with times, for review or a new recording."""
    out, seen = ["# Lesson 1 narration", ""], None
    for scene, row in zip(all_scenes, plan, strict=True):
        if scene.chapter != seen:
            out += [f"## {scene.chapter}", ""]
            seen = scene.chapter
        out += [f"### {stamp(row['start'])[3:8]} `{scene.id}`", ""]
        out += [f"{i}. {text}" for i, text in enumerate(scene.say)] + [""]
    return "\n".join(out)


def main() -> None:
    assets, models, build = (Path(a).resolve() for a in sys.argv[1:4])
    stage, only = sys.argv[4], set(sys.argv[5:])
    all_scenes = scenes(assets)
    (build / "speech").mkdir(parents=True, exist_ok=True)
    if stage == "speech":
        lines = [t for s in all_scenes for t in s.say if not speech_path(build, t).exists()]
        jobs = [(models, build, g) for g in split(lines, [len(t) for t in lines], 4)]
        with ProcessPoolExecutor(4) as pool:
            print("Recorded lines:", sum(pool.map(make_speech, jobs)))
    plan = timeline(build, all_scenes)
    (build / "plan.json").write_text(json.dumps(plan))
    if stage == "frames":
        work = [(s, p) for s, p in zip(all_scenes, plan, strict=True) if not only or s.id in only]
        jobs = [(assets, build, g) for g in split(work, [p["n"] for _, p in work], 4)]
        with ProcessPoolExecutor(4) as pool:
            print("Rendered stills:", sum(pool.map(make_frames, jobs)))
    if stage == "final":
        finish(build, all_scenes, plan)
        text = narration(build, all_scenes, plan)
        Path(__file__).with_name("NARRATION.md").write_text(text, encoding="utf-8")
    print("Planned length:", stamp(plan[-1]["start"] + plan[-1]["n"] / FPS)[:8])


if __name__ == "__main__":
    main()
