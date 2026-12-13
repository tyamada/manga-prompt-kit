"""Render each motion registered by the v85 SDK model in a fixed camera."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import BG, box_crop, previous, read
from compare_bow_art import font

FPS = 30
HOLD = 12
SIZE = (1152, 864)
FULL = (85, 12, 555, 945)
UPPER = (36, 26, 560, 537)
HEAD = (222, 45, 426, 270)


def write_clip(dest, frames, name, detail, length, duration):
    command = [
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{SIZE[0]}x{SIZE[1]}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(dest),
    ]
    board = Image.new("RGB", SIZE, BG)
    draw = ImageDraw.Draw(board)
    title_font, head_font, note_font = (font(n) for n in (31, 20, 15))
    ink = "#182b3d"
    draw.text((24, 12), f"瀬尾凪 v85　{name}", fill=ink, font=title_font)
    draw.line((24, 62, 1128, 62), fill="#c5ceda", width=1)
    draw.text((24, 72), "全身", fill=ink, font=head_font)
    draw.text((474, 72), "顔の拡大" if detail == HEAD else "上半身の拡大",
              fill=ink, font=head_font)
    draw.line((448, 74, 448, 810), fill="#c5ceda", width=1)
    draw.text((24, 832), "瀬尾凪 / こまいろ日和 / CC BY 4.0",
              fill=ink, font=note_font)
    draw.text((1128, 832), "Cubism Core・無音", fill=ink, font=note_font, anchor="ra")
    with subprocess.Popen(command, stdin=subprocess.PIPE) as video:
        for i, raw in enumerate(frames):
            picture = Image.fromarray(raw)
            board.paste(box_crop(picture, FULL, 708), (47, 103))
            board.paste(box_crop(picture, detail, 550 if detail == HEAD else 625), (474, 103))
            draw.rectangle((474, 763, 1128, 813), fill=BG)
            t = (i - HOLD) / FPS
            status = "開始前" if i < HOLD else "終了後" if i >= HOLD + length else f"{min(t, duration):.2f} 秒"
            draw.text((474, 778), status, fill=ink, font=head_font)
            video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait() != 0:
            raise RuntimeError(f"FFmpeg failed for {name}")


def sample_turn(curve, t):
    """Evaluate the unrestricted Bézier time handles in the face turn."""
    def cubic(a, b, c, d, u):
        v = 1-u
        return a*v**3 + 3*b*v*v*u + 3*c*v*u*u + d*u**3

    x0, y0, *segments = curve["Segments"]
    for j in range(0, len(segments), 7):
        kind, x1, y1, x2, y2, x3, y3 = segments[j:j+7]
        if kind != 1:
            raise ValueError("The unrestricted face turn must contain cubic segments")
        if t <= x0:
            return y0
        if t == x3:
            return y3
        if t < x3:
            lo, hi = 0., 1.
            for _ in range(32):
                u = (lo+hi)*.5
                if cubic(x0, x1, x2, x3, u) < t:
                    lo = u
                else:
                    hi = u
            return cubic(y0, y1, y2, y3, (lo+hi)*.5)
        x0, y0 = x3, y3
    return y0


def preview(scratch, classes, cubism):
    runtime = ROOT / "runtime"
    refs = read(next(runtime.glob("*.model3.json")))["FileReferences"]
    out = ROOT / "preview/motions"
    out.mkdir(parents=True, exist_ok=True)
    scratch.mkdir(parents=True, exist_ok=True)
    def row(**values):
        return previous.row(**({"ParamNagiBowEyeClose": 0} | values))
    timeline, clips = [row()], []
    for name, items in refs["Motions"].items():
        for item in items:
            path = runtime / item["File"]
            key = path.name.removesuffix(".motion3.json")
            motion = read(path)
            sample = previous.preview_runtime.sample if motion["Meta"]["AreBeziersRestricted"] else sample_turn
            duration = motion["Meta"]["Duration"]
            last_frame = round(duration * FPS)
            first = len(timeline)
            length = last_frame + 1
            timeline.extend(row() for _ in range(HOLD))
            timeline.extend(row(**{
                curve["Id"]: sample(curve, min(i/FPS, duration))
                for curve in motion["Curves"] if curve["Target"] == "Parameter"
            }) for i in range(length))
            timeline.extend(row() for _ in range(HOLD))
            clips.append((name, key, duration, first, length))

    frames = previous.preview_runtime.render(runtime, timeline, scratch, classes, cubism, "v85-motion-preview")
    summary = []
    for name, key, duration, first, length in clips:
        block = frames[first:first + length + 2*HOLD]
        active = block[HOLD:HOLD + length]
        if all(np.array_equal(frame, frames[0]) for frame in active):
            raise ValueError(f"No visible movement in {name}")
        in_idle = bool(np.array_equal(active[0], frames[0]))
        out_idle = bool(np.array_equal(active[-1], frames[0]))
        dest = out / f"nagi-v85-{key.lower()}.mp4"
        write_clip(dest, block, name, HEAD if key == "TurnCheck" else UPPER, length, duration)
        summary.append({"name": name, "file": dest.name, "motion_seconds": round(duration, 3),
                        "video_frames": len(block), "starts_at_idle": in_idle,
                        "motion_ends_at_idle": out_idle})
    (out / "verification.json").write_text(json.dumps({
        "fps": FPS, "idle_frames_before_and_after": HOLD, "motions": summary,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("scratch", "classes", "cubism"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    preview(args.scratch, args.classes, args.cubism)
