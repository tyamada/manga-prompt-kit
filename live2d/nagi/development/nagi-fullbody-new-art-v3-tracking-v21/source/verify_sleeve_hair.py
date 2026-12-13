"""Compare the sleeve and back hair through the v20 and v21 greeting."""
import argparse
import math
import subprocess
import sys
from pathlib import Path
from shutil import copyfile

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DEV = ROOT.parent
V20 = DEV / "nagi-fullbody-new-art-v3-tracking-v20"
sys.path.insert(0,str(V20 / "source"))
from verify_wave import (FPS, MOTIONS, REGIONS, body_image, exterior, hand_center,
                         model_mask, pair_measures, previous, read, sheet)

CROP = (156, 221, 305, 431)
HAIR_ROWS = (350,355,360,365,370,375,380,385,390,395,400,405,410)
INK = np.array([244,245,248],dtype="int16")


def package(work):
    previous.ROOT, previous.V12 = ROOT,V20
    before,after,_ = previous.package(work)
    for part in ("motions","expressions"):
        for path in (before/part).glob("*.json"):
            copyfile(path,after/part/path.name)
    config = after/f"{ROOT.name}.vtube.json"
    vts = read(config)
    vts["Name"] = "瀬尾凪 全身原画v3 表情・追従 v21"
    vts["ParameterSettings"] = [p for p in vts["ParameterSettings"] if p["OutputLive2D"] != "ParamBreath"]
    previous.write(config,vts)
    return before,after


def hair_edge(frame):
    result = []
    for y in HAIR_ROWS:
        colors = frame[y,180:267].astype("int16")
        r,g,b = colors.T
        pixels = np.flatnonzero((r<125)&(b-r>3))
        result.append(int(pixels.min()+180))
    return np.array(result)


def detail(frame,reference):
    ref_edge,edge = map(hair_edge,(reference,frame))
    x0,y0,x1,y1 = (215,274,226,331)
    sleeve = frame[y0:y1,x0:x1].astype("int16")
    art = reference[y0:y1,x0:x1].astype("int16")
    return {"hair_left_edge_px":edge.tolist(),
            "hair_mean_abs_distance_px":round(float(abs(edge-ref_edge).mean()),2),
            "hair_max_abs_distance_px":int(abs(edge-ref_edge).max()),
            "sleeve_interior_mean_abs_rgb":round(float(abs(art-sleeve).mean()),2)}


def encode(old,new,output):
    cmd = ["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1040x654",
           "-r",str(FPS),"-i","-","-c:v","libx264","-crf","18","-pix_fmt","yuv420p",
           "-movflags","+faststart",str(output)]
    font = ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc",21)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as video:
        margin = FPS//2
        for i in range(-margin,len(old)+margin):
            j = int(np.clip(i,0,len(old)-1))
            board = Image.new("RGB",(1040,654),"#182132")
            d = ImageDraw.Draw(board)
            for k,frames in enumerate((old,new)):
                x = k*520
                d.text((x+15,10),f"v{20+k}　全身とひじ下の髪",font=font,fill="white")
                art = Image.fromarray(frames[j])
                board.paste(art.crop((56,34,553,933)).resize((298,539)),(x+9,42))
                board.paste(art.crop((87,154,335,504)).resize((198,279)),(x+312,159))
            d.text((16,610),f"あいさつ　{i/FPS:+.2f} 秒　Cubism Core　無音",font=font,fill="white")
            d.text((630,610),"瀬尾凪 / こまいろ日和　CC BY 4.0",font=font,fill="white")
            video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the playback comparison")


def main(args):
    old,new = package(args.work)
    out = ROOT/"preview"
    out.mkdir(exist_ok=True)
    rows,spans = [],{}
    for motion in MOTIONS:
        start = len(rows)
        data = read(old/"motions"/f"{motion}.motion3.json")
        duration = data["Meta"]["Duration"]
        for i in range(math.ceil(duration*FPS)+2):
            t = min(i/FPS,duration)
            rows.append(previous.row(**{
                c["Id"]:previous.preview_runtime.sample(c,t) for c in data["Curves"]}))
        spans[motion] = slice(start,len(rows))
    render = lambda runtime,name: previous.preview_runtime.render(
        runtime,rows,args.work,args.work,args.cubism,"sleeve-hair-"+name)
    before,after = render(old,"v20"),render(new,"v21")
    wave_old,wave_new = before[spans["wave"]],after[spans["wave"]]
    art,alpha = body_image("wave-03")
    reference = np.asarray(art)
    comparisons,tiles = {},[]
    for i in (29,42,44,46,48,50,51,60):
        originals = (wave_old[i],wave_new[i])
        a,b = [pair_measures(exterior(alpha),exterior(model_mask(frame)),REGIONS["performing_arm_side"])
             for frame in originals]
        comparisons[i] = {"seconds":i/FPS, "pose_id":rows[i]["ParamNagiTrackingFrame"],
                          "v20":a, "v21":b,
                          "median_hand_xy":list(map(hand_center,originals)),
                          "rgb_max_difference":int(abs(originals[0].astype("int16")-originals[1]).max())}
        if i==46:
            comparisons[i]["v20_detail"], comparisons[i]["v21_detail"] = [
                detail(x,reference) for x in originals]
        if i in (44,46,48,50):
            tiles.append((f"原画03と {i/FPS:.2f} 秒", (art,*map(Image.fromarray,originals))))
    peak = comparisons[46]
    assert peak["v21_detail"]["hair_mean_abs_distance_px"] < peak["v20_detail"]["hair_mean_abs_distance_px"]
    assert peak["v21_detail"]["sleeve_interior_mean_abs_rgb"] < peak["v20_detail"]["sleeve_interior_mean_abs_rgb"]
    assert peak["v21"]["edge_mean_px"] < peak["v20"]["edge_mean_px"]
    assert peak["median_hand_xy"][0] == peak["median_hand_xy"][1]
    assert all(comparisons[i]["rgb_max_difference"]<=1 for i in (29,60))
    assert np.array_equal(wave_new[0],wave_new[-1])
    changed,foreign_change = [],0
    for i,(a,b) in enumerate(zip(wave_old,wave_new,strict=True)):
        delta = np.any(abs(a.astype("int16")-b)>1,axis=2)
        if delta.any():
            changed.append(i)
        delta[264:424,175:291] = False
        foreign_change += int(delta.sum())
    smoke = {}
    for k,span in spans.items():
        if k=="wave":
            continue
        smoke[k] = {"frames":len(before[span]),
                    "max_channel_delta":max(int(abs(a.astype("int16")-b).max())
                                             for a,b in zip(before[span],after[span],strict=True))}
    assert max(s["max_channel_delta"] for s in smoke.values()) <= 1
    sheet(tiles,CROP,265,2,"あいさつ03　ひじ下の髪と前腕袖",out/"wave-sleeve-hair-detail.jpg",
          labels="原画 / v20 / v21")
    encode(wave_old,wave_new,out/"wave-v20-v21.mp4")
    previous.write(out/"wave-verification.json",{"comparisons":comparisons,"hair_y_px":HAIR_ROWS,
        "reference_hair_left_edge_px":hair_edge(reference).tolist(),"checked_wave_frames":len(wave_new),
        "changed_frames_over_one_level":changed,"outside_estimated_roi_pixels_over_one_level":foreign_change,
        "other_motion_controls":smoke,"return_equals_idle":True})
    previous.make_zip(new,args.work/f"{ROOT.name}-VTS.zip")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    main(p.parse_args())
