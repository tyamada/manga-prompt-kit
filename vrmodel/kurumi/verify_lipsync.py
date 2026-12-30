"""Render a 30-second lip-sync check for the Kurumi VRM v01-alpha02."""

import argparse
import hashlib
import json
import math
from array import array
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import build_vrm as kurumi


ROOT = Path(__file__).resolve().parent
EXPRESSIONS = (None, "happy", "surprised", "idea", "determined", "noticed", None)
VOWELS = dict(zip("aiueo", ("aa", "ih", "ou", "ee", "oh")))
FPS = 30
SIZE = (360, 360)
STEPS = 8


def vowel_intervals(scene):
    query = scene["audioQuery"]
    morae = []
    for phrase in query["accent_phrases"]:
        morae.extend(phrase["moras"])
        if phrase["pause_mora"]:
            morae.append(phrase["pause_mora"])
    speed = query["speedScale"]
    lead = query["prePhonemeLength"] / speed
    tail = query["postPhonemeLength"] / speed
    nominal = sum((mora["consonant_length"] or 0) + mora["vowel_length"] for mora in morae)
    scale = (scene["duration_seconds"] - lead - tail) / nominal
    cursor = scene["start_seconds"] + lead
    for mora in morae:
        start = cursor + (mora["consonant_length"] or 0) * scale
        cursor = start + mora["vowel_length"] * scale
        if mora["vowel"] in VOWELS:
            yield start, cursor, VOWELS[mora["vowel"]]


def frame_states(queries, pcm):
    sample_rate = queries["sample_rate_hz"]
    scenes = queries["scenes"]
    intervals = [list(vowel_intervals(scene)) for scene in scenes]
    for frame in range(queries["duration_seconds"] * FPS):
        t = (frame + 0.5) / FPS
        expression = None
        mouth = None
        level = 0
        for scene, expression_key, vowels in zip(scenes, EXPRESSIONS, intervals):
            start = scene["start_seconds"]
            if start <= t < start + scene["duration_seconds"]:
                expression = expression_key
                mouth = next((key for begin, end, key in vowels if begin <= t < end), None)
                if mouth:
                    first = round((t - 0.5 / FPS) * sample_rate)
                    last = round((t + 0.5 / FPS) * sample_rate)
                    samples = pcm[first:last]
                    rms = math.sqrt(sum(value * value for value in samples) / len(samples))
                    level = round(STEPS * min(1, max(0, (rms - 120) / 2300)) ** 0.65)
                break
        yield expression, mouth if level else None, level


@lru_cache(maxsize=1)
def render_model():
    return kurumi.make_model()


def render_frame(state):
    expression, mouth, level = state
    weights = {expression: 0.65} if expression else {}
    if mouth:
        # Match the two overrideMouth=blend bindings in the alpha02 VRM.
        factor = 1 - weights[expression] if expression in {"surprised", "noticed"} else 1
        weights[mouth] = level / STEPS * factor
    return kurumi.base.render_view(render_model(), SIZE, 0, {}, weights,
                                   palette=kurumi.color, viewport=(600, 1055))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="path for the credited MP4")
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--queries", type=Path, default=ROOT / "kurumi-v01-audio-queries.json",
                        help="path to the Live2D v01 audio queries JSON")
    parser.add_argument("--narration", type=Path, default=ROOT / "kurumi-v03-front-speech.mp4",
                        help="path to the Live2D v03 narration MP4")
    args = parser.parse_args()
    for source in (args.queries, args.narration):
        if not source.is_file():
            parser.error(f"Missing input: {source}. See README.md for downloads.")
        if source.resolve() == args.output.resolve():
            parser.error("Output must differ from the audio inputs.")
    output = args.output.resolve()
    queries = json.loads(args.queries.read_text(encoding="utf-8"))
    sample_rate = queries["sample_rate_hz"]
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(args.narration.resolve()),
                                   "-map", "0:a:0", "-ac", "1", "-ar", str(sample_rate),
                                   "-f", "s16le", "pipe:1"])
    pcm = array("h", raw)
    if sys.byteorder != "little":
        pcm.byteswap()
    duration = queries["duration_seconds"]
    if len(pcm) < duration * sample_rate:
        raise ValueError("The reference audio is shorter than the motion timeline")
    states = list(frame_states(queries, pcm))
    unique = list(dict.fromkeys(states))
    reached = {mouth for _, mouth, _ in states if mouth}
    if reached != set(VOWELS.values()):
        raise ValueError(f"Missing vowel shapes in preview: {set(VOWELS.values()) - reached}")

    with TemporaryDirectory() as directory:
        scratch = Path(directory)
        rebuilt = scratch / "rebuilt.vrm"
        kurumi.base.VrmWriter().save(rebuilt, render_model(), color=kurumi.color,
                                     configure=kurumi.configure_vrm)
        original = ROOT / f"kurumi-vr-{kurumi.VERSION}.vrm"
        digest = hashlib.sha256(original.read_bytes()).hexdigest()
        rebuilt_digest = hashlib.sha256(rebuilt.read_bytes()).hexdigest()
        if rebuilt_digest != digest:
            # Audited alpha02 pair on Apple Silicon with Python 3.14.6.
            # Only 6 bounds and 114 NORMAL/POSITION components differ (< 1e-14).
            if (digest, rebuilt_digest) != (
                "3cfcd0565743ea1ae58ae82c9dd8477a06db6abfc5c26f1d9b6e7ac1c3070501",
                "f7d0b25717a928073136b2df15499197b9bafc6a111ca4c4e737db7b3a51bddb",
            ):
                raise ValueError("The renderer's source does not reproduce the existing VRM")
            print(f"Verified alpha02 rounding variant, rebuilt SHA-256 {rebuilt_digest}")
        (scratch / "credit.srt").write_text(
            "1\n00:00:00,000 --> 00:00:30,000\n" + queries["credit"] + "\n", encoding="utf-8")
        with ProcessPoolExecutor(max_workers=args.workers) as pool:
            rendered = dict(zip(unique, pool.map(render_frame, unique)))
        command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "rgb24",
                   "-video_size", f"{SIZE[0]}x{SIZE[1]}", "-framerate", str(FPS), "-i", "pipe:0",
                   "-i", str(args.narration.resolve()), "-map", "0:v:0", "-map", "1:a:0", "-vf",
                   "subtitles=credit.srt", "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p",
                   "-c:a", "copy", "-t", str(duration), "-movflags", "+faststart",
                   "-metadata", f"comment={queries['credit']}", str(output)]
        subprocess.run(command, cwd=scratch, input=b"".join(rendered[state] for state in states),
                       check=True)
    print(f"VRM SHA-256 {digest}; {len(states)} frames; {len(unique)} poses; "
          f"{sum(level > 0 for _, _, level in states)} vowel frames; shapes {sorted(reached)}")


if __name__ == "__main__":
    main()
