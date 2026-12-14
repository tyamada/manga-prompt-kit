"""Verify the thinking expression and its eye/face controls in Cubism Core."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(DEV / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import BG, TRACKING, box_crop, face_art, keys, previous, sheet
from compare_bow_art import draw_label

FPS = 30
FACE = (240, 52, 407, 208)
DETAIL = (274, 106, 371, 158)
EYES = {"screen_left": (285, 127, 319, 151), "screen_right": (328, 121, 369, 153)}
BROWS = (285, 110, 370, 130)
ART = ("thinking-50", "thinking-100")
ANGLES = (-8, 0, 8)
# time, face angle, expression, left eye, right eye, gaze X, gaze Y, mouth
PATH = (
    (0.0, 0, 0, 1, 1, 0, 0, 0),
    (.43, 0, .5, 1, 1, 0, 0, 0),
    (.9, 0, 1, 1, 1, 0, 0, 0),
    (1.13, 0, 1, .5, .5, 0, 0, .25),
    (1.27, 0, 1, 0, 0, -.35, .25, .46),
    (1.5, -4, 1, 1, 1, -.42, -.15, .68),
    (1.85, -8, 1, 1, 1, -.75, .35, .18),
    (2.0, -8, 1, 0, 1, -.82, -.24, .35),
    (2.25, -8, 1, 1, 1, .42, -.55, .72),
    (2.65, 0, 1, 1, 1, 0, .33, .46),
    (3.0, 8, 1, 1, 1, .7, -.2, .22),
    (3.17, 8, 1, 1, 0, .72, -.35, .55),
    (3.43, 8, 1, 1, 1, -.44, .45, .76),
    (3.75, 0, 1, 1, 1, 0, 0, .22),
    (4.1, 0, .5, 1, 1, 0, 0, 0),
    (4.5, 0, 0, 1, 1, 0, 0, 0),
)


def make_row(preset, yaw, strength, left=1, right=1, gx=0, gy=0, mouth=0):
    style = {k: v * strength for k, v in preset.items()}
    other = {"ParamAngleX": yaw, "ParamEyeLOpen": left, "ParamEyeROpen": right,
             "ParamEyeBallX": gx, "ParamEyeBallY": style.get("ParamEyeBallY", 0) + gy,
             "ParamMouthOpenY": mouth}
    return previous.row(**(style | other))


def timeline(preset):
    keys = [round(p[0] * FPS) for p in PATH]
    rows = []
    for i in range(keys[-1] + 1):
        k = min(int(np.searchsorted(keys, i, side="right") - 1), len(keys) - 2)
        t = (i - keys[k]) / (keys[k+1] - keys[k])
        t *= t * (3 - 2*t)
        sample = [a + t*(b-a) for a, b in zip(PATH[k][1:], PATH[k+1][1:], strict=True)]
        rows.append(make_row(preset, *sample))
    return rows


def error(a, b, crop):
    x0, y0, x1, y1 = crop
    delta = abs(a[y0:y1,x0:x1].astype(np.int16) - b[y0:y1,x0:x1])
    return round(float(delta.mean()), 3)


def visible_brow_columns(frame):
    """Count dark screen-left brow pixels bracketed by skin in the registered key."""
    rgb = frame.astype(np.int16)
    red, green, blue = np.moveaxis(rgb, -1, 0)
    skin = ((red > 168) & (red-green > 11) & (red-blue > 14)).astype(np.uint8)
    kernel = np.ones((5, 1), dtype=np.uint8)
    above = cv2.dilate(skin, kernel, anchor=(0, 4)).astype(bool)
    below = cv2.dilate(skin, kernel, anchor=(0, 0)).astype(bool)
    # Reject the blue-black fringe where it is bracketed by skin.
    brow = (above & below & (rgb.max(axis=2) < 154) & (blue-red < 20))[118:124, 288:315]
    return (np.flatnonzero(brow.any(axis=0)) + 288).tolist()


def tip_row(frame):
    """Lowest dark blue strand pixel in the registered crop above the eyelashes."""
    crop = frame[123:129, 296:302].astype(np.int16)
    hair = (crop[..., 0] < 120) & (crop[..., 2] - crop[..., 0] > 13)
    return int(np.flatnonzero(hair.any(axis=1))[-1] + 123)


def tip_width_profile(frame):
    """Width in pixels by row from Y124 to Y128 in the registered strand crop."""
    crop = frame[124:129, 295:305].astype(np.int16)
    hair = (crop[..., 0] < 120) & (crop[..., 2] - crop[..., 0] > 13)
    return np.count_nonzero(hair, axis=1).tolist()


def playback(out, clips, rows):
    args = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", "1260x760", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
            "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as video:
        for i, (before, after) in enumerate(zip(*clips, strict=True)):
            row = rows[i]
            canvas = Image.new("RGB", (1260, 760), BG)
            pen = ImageDraw.Draw(canvas)
            draw_label(pen, (27, 18), f"瀬尾凪「少し考える」　{i/FPS:.2f}秒　角度X {row['ParamAngleX']:+.1f}°", 30)
            for j, (frame, title) in enumerate(((before, "v84 修正前"), (after, "v85 修正後"))):
                x = j * 630
                draw_label(pen, (x + 38, 77), title, 23)
                canvas.paste(box_crop(Image.fromarray(frame), FACE, 477), (x + 54, 117))
            draw_label(pen, (26, 639),
                       f"表情 {row['ParamNagiThinking']:.0%}　目の開き 左 {row['ParamEyeLOpen']:.2f}・右 {row['ParamEyeROpen']:.2f}"
                       f"　口の開き {row['ParamMouthOpenY']:.2f}", 21)
            draw_label(pen, (27, 716), "Cubism Core / 瀬尾凪 / こまいろ日和 / CC BY 4.0", 16)
            video.stdin.write(canvas.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("FFmpeg failed")


def main(args):
    cv2.setNumThreads(2)
    args.scratch.mkdir(parents=True, exist_ok=True)
    args.output.mkdir(parents=True, exist_ok=True)
    old, new = [DEV / f"{TRACKING}{v}/runtime" for v in (84, 85)]
    preset = keys(new)["少し考える"]
    if any((old / "motions" / p.name).read_bytes() != p.read_bytes()
           for p in (new / "motions").glob("*.json")):
        raise ValueError("A motion changed")
    front = [make_row(preset, 0, s) for s in (.5, 1)]
    pose_data = [(angle, left, right) for angle in ANGLES
                 for left, right in ((1, 1), (.5, .5), (0, 0), (0, 1), (1, 0))]
    static = [make_row(preset, a, 1, l, r, .4, .3, .42) for a,l,r in pose_data]
    checks = [(a, [["screen_left", "screen_right"], ["screen_right"], ["screen_left"]][i], l, r)
              for a in ANGLES for i, (l,r) in enumerate(((0,0),(0,1),(1,0)))]
    pairs = [make_row(preset, a, 1, l, r, gaze, .24 if gaze>0 else -.16, .48)
             for a,_,l,r in checks for gaze in (-.8,.8)]
    controls = [make_row(preset, a, 0) for a in ANGLES]
    motion = timeline(preset)
    rows = front + static + controls + motion
    old_rows = rows
    a = previous.preview_runtime.render(old, old_rows, args.scratch, args.classes, args.cubism, "thinking-v84")
    b = previous.preview_runtime.render(new, rows + pairs, args.scratch, args.classes, args.cubism, "thinking-v85")
    tiles = []
    report = {"fps": FPS, "moving_frames": len(motion), "angles": ANGLES, "reference_metrics": [],
              "neutral_controls": [], "closed_gaze_checks": [], "timeline": rows[-len(motion):]}
    for j, name in enumerate(ART):
        art = face_art(name)
        ref = np.asarray(art)
        scores = {"strength": [.5,1][j]}
        for version, frames in ((84,a),(85,b)):
            model = Image.fromarray(frames[j])
            tiles.append((f"原画 {scores['strength']:.0%}　v{version}",
                          (art, model, Image.blend(art,model,.5))))
            scores[version] = {"eyes_and_brows": error(ref,frames[j],DETAIL),
                               "brows_band": error(ref,frames[j],BROWS),
                               "screen_left_brow": error(ref,frames[j],(288,116,314,124)),
                               "screen_right_brow": error(ref,frames[j],(332,106,357,116)),
                               **{key:error(ref,frames[j],box) for key,box in EYES.items()}}
        report["reference_metrics"].append(scores)
    full_art = face_art(ART[1])
    report["tip_bottom_y_at_100_percent"] = {
        "reference": tip_row(np.asarray(full_art)),
        "84": tip_row(a[1]),
        "85": tip_row(b[1]),
    }
    report["tip_width_by_row_124_to_128_at_100_percent"] = {
        "reference": tip_width_profile(np.asarray(full_art)),
        "84": tip_width_profile(a[1]),
        "85": tip_width_profile(b[1]),
    }
    report["tip_rgb_mae_at_100_percent"] = {
        "84": error(np.asarray(full_art), a[1], (294,124,305,129)),
        "85": error(np.asarray(full_art), b[1], (294,124,305,129)),
    }
    report["screen_left_visible_brow_columns_at_100_percent"] = {
        "reference": visible_brow_columns(np.asarray(full_art)),
        "84": visible_brow_columns(a[1]),
        "85": visible_brow_columns(b[1]),
    }
    sheet([("原画 100% / v84 / v85", (full_art, Image.fromarray(a[1]), Image.fromarray(b[1])))],
          (279, 100, 322, 135), 203, 1, "画面左　眉にかかる前髪の毛先",
          args.output/"screen-left-brow.jpg", "原画 / v84 / v85")
    sheet(tiles, DETAIL, 227, 1, "少し考える　原画v2 50%・100%", args.output/"thinking-overlays.jpg",
          "原画 / モデル / 重ね合わせ")
    angled = []
    for j, (angle,l,r) in enumerate(pose_data):
        old_pic,new_pic = [Image.fromarray(f[2+j]) for f in (a,b)]
        angled.append((f"{angle:+d}°　左 {l:g} / 右 {r:g}", (old_pic,new_pic,Image.blend(old_pic,new_pic,.5))))
    sheet(angled, FACE, 185, 2, "正面と左右斜め　まばたき・視線・開口",
          args.output/"tracking-combinations.jpg", "v84 / v85 / 重ね合わせ")
    for j, angle in enumerate(ANGLES, start=2+len(static)):
        report["neutral_controls"].append({"angle":angle,
            "face_max_channel_delta":int(abs(a[j,52:208,240:407].astype(np.int16)-b[j,52:208,240:407]).max())})
    for j, (yaw,closed,_,_) in enumerate(checks):
        # Narrower regions at these modest yaw angles avoid including the other eye.
        p,q=b[len(rows)+2*j:len(rows)+2*j+2]
        report["closed_gaze_checks"].append({"angle":yaw,"closed":closed,
                                             "face_rgb_mae":{eye:error(p,q,box) for eye,box in EYES.items()}})
    end=len(rows)
    start=end-len(motion)
    report["screen_right_brow_max_rgb_delta"] = int(abs(
        a[:,108:130,326:373].astype(np.int16) - b[:len(a),108:130,326:373]).max())
    report["restore_neutral"] = bool(np.array_equal(b[start],b[end-1]))
    mouth_a = a[start:end, 165:195, 293:352]
    mouth_b = b[start:end, 165:195, 293:352]
    report["mouth_crop_max_channel_delta"] = int(abs(mouth_a.astype(np.int16) - mouth_b).max())
    if not report["restore_neutral"]:
        raise ValueError("The sweep did not restore the starting pose")
    for item in report["closed_gaze_checks"]:
        if any(item["face_rgb_mae"][eye] != 0 for eye in item["closed"]):
            raise ValueError(f"A closed eye responded to gaze: {item}")
    # Keep the opening of both visible brow sections and their measured
    # length while matching the tip below the brow.
    columns = report["screen_left_visible_brow_columns_at_100_percent"]
    if columns["85"] != columns["84"]:
        raise ValueError(f"The visible brow columns changed: {columns}")
    edge = report["tip_rgb_mae_at_100_percent"]
    if edge["85"] >= edge["84"]:
        raise ValueError(f"The fringe did not get closer to the drawing: {edge}")
    tips = report["tip_bottom_y_at_100_percent"]
    if tips["85"] != tips["84"]:
        raise ValueError(f"The end of the strand changed height: {tips}")
    width = report["tip_width_by_row_124_to_128_at_100_percent"]
    original = np.asarray(width["reference"])
    v84_distance = abs(np.asarray(width["84"])-original).sum()
    v85_distance = abs(np.asarray(width["85"])-original).sum()
    if v85_distance >= v84_distance:
        raise ValueError(f"The strand width did not approach the original drawing: {width}")
    if report["screen_right_brow_max_rgb_delta"] or report["mouth_crop_max_channel_delta"]:
        raise ValueError("A protected crop changed")
    (args.output/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    playback(args.output/"v84-v85-thinking.mp4", (a[start:end],b[start:end]), motion)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for n in ("scratch","classes","cubism","output"):
        parser.add_argument(n,type=Path)
    main(parser.parse_args())
