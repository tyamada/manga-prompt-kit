"""Compare the v92 wave to v91 and to the new 1.77 second artwork."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

from prepare_v92 import ROOT, OLD, ART, FOLDS, POSE
DEV = ROOT.parent
sys.path.insert(0, str(DEV/"nagi-fullbody-new-art-v3-tracking-v86/source"))
from verify_v86 import previous, read, HEIGHT, WIDTH, HOLD, FPS, DETAILS, INK, BACKGROUND
PREVIOUS = OLD
sys.path.insert(0, str(DEV/"nagi-fullbody-new-art-v3-tracking-v87/source"))
from wave_playback import playback
from compare_bow_art import font
from compare_baseline import box_crop
sys.path.insert(0, str(DEV/"nagi-fullbody-new-art-v3-tracking-v28/source"))
from verify_wave_upper_sleeve import hand

TARGET = 53
FRAME_COUNT = 82
FINGERS = (134,236,200,287)
CLOTH = (202,312,243,349)
GAPS = ((149,251,185,273),(150,269,176,285),(178,249,195,271))
DETAIL = (132,229,258,368)


def difference(a,b,box):
    x,y,r,d = box
    return round(float(abs(a[y:d,x:r].astype(np.int16)-b[y:d,x:r]).mean()),4)


def skin(frame):
    r,g,b = frame.astype(np.int16).transpose(2,0,1)
    return (r>150) & (r-g>14) & (r-b>24)


def finger_difference(image, art):
    x,y,r,d = FINGERS
    a,b = [skin(f[y:d,x:r]) for f in (image,art)]
    return int(np.count_nonzero(a^b))


def sheet(art, a, b, output):
    reference, before, after = map(Image.fromarray,(art,a,b))
    height = 370
    width = round(height*(DETAIL[2]-DETAIL[0])/(DETAIL[3]-DETAIL[1]))
    panel = Image.new("RGB",(5*(width+10)+20,height+102),BACKGROUND)
    pen = ImageDraw.Draw(panel)
    pen.text((12,8),"瀬尾凪「あいさつ」1.77秒　指先と袖のしわ",fill=INK,font=font(25))
    items = (("位置合わせした原画",reference),("v91",before),
             ("原画 × v91",Image.blend(reference,before,.5)),("v92",after),
             ("原画 × v92",Image.blend(reference,after,.5)))
    for i,(label,picture) in enumerate(items):
        x=12+i*(width+10)
        pen.text((x,46),label,fill=INK,font=font(16))
        panel.paste(box_crop(picture,DETAIL,height),(x,72))
    pen.text((12,height+79),"瀬尾凪 / こまいろ日和 / CC BY 4.0",fill=INK,font=font(14))
    panel.save(output,quality=94,subsampling=0)


def verify(base, work, classes, cubism):
    output = ROOT/"preview"
    output.mkdir(parents=True,exist_ok=True)
    motion = read(ROOT/"runtime/motions/wave.motion3.json")
    originals = PREVIOUS/"runtime/motions"
    if any(path.read_bytes() != (originals/path.name).read_bytes()
           for path in (ROOT/"runtime/motions").glob("*.json")):
        raise ValueError("A motion timeline changed")
    count = round(motion["Meta"]["Duration"]*FPS)+1
    assert count == FRAME_COUNT
    row = lambda **v: previous.row(**({"ParamNagiBowEyeClose":0}|v))
    sample = previous.preview_runtime.sample
    rows = [row() for _ in range(HOLD)]
    rows.extend(row(**{c["Id"]:sample(c,min(i/FPS,motion["Meta"]["Duration"])) for c in motion["Curves"]})
                for i in range(count))
    rows.extend(row() for _ in range(HOLD))
    before = np.memmap(base/"v91-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)[:len(rows)]
    after = previous.preview_runtime.render(ROOT/"runtime",rows,work,classes,cubism,"v92-wave")
    peak = HOLD+TARGET
    art = np.asarray(Image.open(work/ART).convert("RGB"))
    a,b = before[peak],after[peak]
    checks = []
    for i,(old,new) in enumerate(zip(before,after,strict=True)):
        if np.array_equal(old,new):
            continue
        _,hand_a,wrist_a = hand(old)
        _,hand_b,wrist_b = hand(new)
        checks.append({"frame":i-HOLD,"hand_skin_median_delta_px":round(float(np.linalg.norm(np.subtract(hand_a,hand_b))),4),
                       "v91_wrist_xy":wrist_a,"v92_wrist_xy":wrist_b,
                       "wrist_delta_px":round(float(np.linalg.norm(np.subtract(wrist_a,wrist_b))),4)})
    if not checks:
        raise ValueError("There is no visible change")
    start_end = all(np.array_equal(before[0],after[i]) for i in [0,HOLD,-HOLD-1,-1])
    feet_match = bool(np.array_equal(before[:,820:],after[:,820:]))
    a_f,b_f = [finger_difference(m,art) for m in (a,b)]
    a_c,b_c = [difference(m,art,CLOTH) for m in (a,b)]
    gap = np.zeros(art.shape[:2], dtype=bool)
    for x,y,r,d in GAPS:
        gap[y:d,x:r] = True
    a_g,b_g = [int(np.count_nonzero((skin(m)^skin(art))&gap)) for m in (a,b)]
    thumb = np.s_[245:277,187:206]
    a_t,b_t = [int(np.count_nonzero((skin(m)^skin(art))[thumb])) for m in (a,b)]
    region = np.zeros(art.shape[:2],dtype=bool)
    for _, (x0,y0,x1,y1), feather in FOLDS:
        region[y0+feather:y1-feather,x0+feather:x1-feather] = True
    def fold_mae(frame):
        return round(float(abs(frame[region].astype(np.int16)-art[region]).mean()),4)
    for pose in range(POSE-2,POSE+3):
        sprite=f"WaveJoined19_{pose:03}.png"
        with Image.open(base/sprite) as old_cel, Image.open(work/sprite) as new_cel:
            if not np.array_equal(np.asarray(old_cel.getchannel("A")),np.asarray(new_cel.getchannel("A"))):
                raise ValueError(f"Sleeve opacity changed: {sprite}")
    report = {"fps":FPS, "original_frame":TARGET, "finger_crop":FINGERS,"sleeve_crop":CLOTH,
              "thumb_mask_diff_px":{"v91":a_t,"v92":b_t},
              "gap_mask_diff_px":{"v91":a_g,"v92":b_g},
              "fold_rgb_mae":{"v91":fold_mae(a),"v92":fold_mae(b)},
              "source_alpha_preserved":True,
              "finger_mask_diff_px":{"v91":a_f,"v92":b_f}, "sleeve_rgb_mae":{"v91":a_c,"v92":b_c},
              "finger_rgb_mae":{v:difference(m,art,FINGERS) for v,m in (("v91",a),("v92",b))},
              "idle_restored":start_end,"shoe_pixels_equal":feet_match,"changed_frames":checks}
    (output/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    if not start_end or not feet_match or max(r["wrist_delta_px"] for r in checks) > .5:
        raise ValueError(f"Wrist, feet or idle regression: {report}")
    if report["fold_rgb_mae"]["v92"] >= report["fold_rgb_mae"]["v91"] or b_f != a_f or b_g != a_g:
        raise ValueError(f"The hand or sleeve did not approach the artwork: {report}")
    sheet(art,a,b,output/"wave-177-overlays.jpg")
    # Use the same camera and framing as the preceding wave comparison.
    playback(output/"v91-v92-wave.mp4",before,after,"あいさつ",DETAILS["wave"],versions=("v91 修正前","v92 修正後"))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","classes","cubism"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    verify(args.base,args.work,args.classes,args.cubism)
