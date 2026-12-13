"""Package v20 and check the local wave edit from entry through idle return."""
import argparse
import math
import subprocess
import sys
from pathlib import Path
from shutil import copyfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "nagi-fullbody-phase-2-5/source"))
from compare_baseline import (BG, FPS, MOTIONS, RUNTIME, REGIONS, body_image,
                              exterior, model_mask, pair_measures, previous, read, sheet)


def runtime_package(work):
    previous.ROOT = ROOT
    previous.V12 = RUNTIME.parent
    before, after, _ = previous.package(work)
    config = after / f"{ROOT.name}.vtube.json"
    vts = read(config)
    vts["Name"] = "瀬尾凪 全身原画v3 表情・追従 v20"
    vts["ParameterSettings"] = [p for p in vts["ParameterSettings"] if p["OutputLive2D"] != "ParamBreath"]
    previous.write(config, vts)
    for filename in (before / "expressions").glob("*.json"):
        copyfile(filename, after / "expressions" / filename.name)
    for filename in (before / "motions").glob("*.json"):
        assert filename.read_bytes() == (after / "motions" / filename.name).read_bytes()
    return before, after


def movie(before, after, out):
    ffmpeg = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1000x650",
              "-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
              "-movflags","+faststart",str(out)]
    font = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc", 23)
    margin = round(.5*FPS)
    with subprocess.Popen(ffmpeg,stdin=subprocess.PIPE) as ff:
        for i in range(-margin,len(before)+margin):
            j = int(np.clip(i,0,len(before)-1))
            board = Image.new("RGB",(1000,650),"#182234")
            d = ImageDraw.Draw(board)
            for k, frames in enumerate((before,after)):
                x = k*500
                d.text((x+17,12),f"v{19+k}　全身・右腕",font=font,fill="white")
                art = Image.fromarray(frames[j])
                board.paste(art.crop((58,30,542,933)).resize((288,537),Image.Resampling.LANCZOS),(x+11,47))
                board.paste(art.crop((87,157,332,500)).resize((180,252),Image.Resampling.LANCZOS),(x+306,159))
            d.text((16,609),f"あいさつ　{i/FPS:+.2f} 秒　Cubism Core　無音",font=font,fill="white")
            d.text((603,609),"瀬尾凪 / こまいろ日和　CC BY 4.0",font=font,fill="white")
            ff.stdin.write(board.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Comparison encoding failed")


def hand_center(frame):
    r,g,b = frame.astype("int16").transpose(2,0,1)
    y,x = np.where((r[145:430,:248]>140)&(r[145:430,:248]-g[145:430,:248]>14)&
                   (r[145:430,:248]-b[145:430,:248]>19))
    return [float(np.median(x)),float(np.median(y))+145] if len(x) else None


def main(args):
    old,new = runtime_package(args.work)
    preview = ROOT / "preview"
    preview.mkdir(exist_ok=True)
    all_rows, spans = [], {}
    for motion in MOTIONS:
        animation = read(old / "motions" / f"{motion}.motion3.json")
        start = len(all_rows)
        duration = animation["Meta"]["Duration"]
        for i in range(math.ceil(duration * FPS)+2):
            clock = min(duration, i/FPS)
            all_rows.append(previous.row(**{
                c["Id"]: previous.preview_runtime.sample(c,clock) for c in animation["Curves"]}))
        spans[motion] = slice(start,len(all_rows))
    compare = lambda runtime,name: previous.preview_runtime.render(
        runtime,all_rows,args.work,args.work,args.cubism,"wave20-"+name)
    before,after = compare(old,"v19"),compare(new,"v20")
    wave1,wave2 = [f[spans["wave"]] for f in (before,after)]
    art,alpha = body_image("wave-03")
    reports = {}
    tiles = []
    for i in (29,30,42,44,46,48,50,60):
        comparisons = []
        for frames in (wave1,wave2):
            frame = frames[i]
            comparisons.append(pair_measures(exterior(alpha), exterior(model_mask(frame)),
                                             REGIONS["performing_arm_side"]))
        p,q = [Image.fromarray(frames[i]) for frames in (wave1,wave2)]
        reports[i] = {"time": i/FPS,"pose": all_rows[i]["ParamNagiTrackingFrame"],
                      "v19_arm_region": comparisons[0], "v20_arm_region": comparisons[1],
                      "hand_center_before": hand_center(wave1[i]), "hand_center_after": hand_center(wave2[i]),
                      "peak_rgb_difference": int(np.abs(wave1[i].astype("int16")-wave2[i]).max())}
        if i in (42,44,46,48):
            tiles.append((f"原画03と {i/FPS:.2f} 秒", (art,p,q)))
    after_move = np.abs(wave1.astype("int16")-wave2.astype("int16")).max(axis=3)
    changed = np.flatnonzero((after_move>1).any(axis=(1,2))).tolist()
    assert reports[46]["v20_arm_region"]["edge_mean_px"] < reports[46]["v19_arm_region"]["edge_mean_px"]
    assert all(reports[i]["peak_rgb_difference"] <= 1 for i in (29,30,60))
    assert np.array_equal(wave2[0],wave2[-1])
    smoke = {}
    for k in MOTIONS:
        if k=="wave":
            continue
        a,b = [f[spans[k]] for f in (before,after)]
        peak = max(int(np.abs(x.astype("int16")-y.astype("int16")).max()) for x,y in zip(a,b,strict=True))
        smoke[k] = {"frames":len(a), "max_channel_delta":peak}
    assert max(x["max_channel_delta"] for x in smoke.values()) <= 1
    sheet(tiles,(91,100,369,462),220,2,"あいさつ03　原画 / v19 / v20",preview/"wave-03-v19-v20.jpg",
          labels="原画 / v19 / v20")
    movie(wave1,wave2,preview/"wave-v19-v20.mp4")
    previous.write(preview/"wave-verification.json", {"wave_frames":len(wave2),
        "checked_frames":reports,"changed_frames_over_one_level":changed,
        "other_motions":smoke,"returns_to_identical_idle":True})
    previous.make_zip(new,args.work/f"{ROOT.name}-VTS.zip")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    main(parser.parse_args())
