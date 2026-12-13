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


def package(work, base, target):
    previous.ROOT, previous.V12 = target,base
    before,after,_ = previous.package(work)
    for part in ("motions","expressions"):
        for path in (before/part).glob("*.json"):
            copyfile(path,after/part/path.name)
    config = after/f"{target.name}.vtube.json"
    vts = read(config)
    version = target.name.rsplit("-",1)[-1]
    vts["Name"] = f"瀬尾凪 全身原画v3 表情・追従 {version}"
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


def encode(old,new,output,versions,hand=False,detail_box=None):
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
                detail = "全身と右腕" if detail_box else "全身と右手" if hand else "全身とひじ下の髪"
                d.text((x+15,10),f"{versions[k]}　{detail}",font=font,fill="white")
                art = Image.fromarray(frames[j])
                board.paste(art.crop((56,34,553,933)).resize((298,539)),(x+9,42))
                box=detail_box or ((136,139,294,362) if hand else (87,154,335,504))
                board.paste(art.crop(box).resize((198,279)),(x+312,159))
            d.text((16,610),f"あいさつ　{i/FPS:+.2f} 秒　Cubism Core　無音",font=font,fill="white")
            d.text((630,610),"瀬尾凪 / こまいろ日和　CC BY 4.0",font=font,fill="white")
            video.stdin.write(board.tobytes())
        video.stdin.close()
        if video.wait():
            raise RuntimeError("Could not encode the playback comparison")


def main(args):
    old,new = package(args.work,args.base,args.target)
    out = args.target/"preview"
    old_version,new_version = (path.name.rsplit("-",1)[-1] for path in (args.base,args.target))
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
    before,after = render(old,old_version),render(new,new_version)
    wave_old,wave_new = before[spans["wave"]],after[spans["wave"]]
    art,alpha = body_image("wave-03")
    reference = np.asarray(art)
    reference_mask = exterior(alpha)
    display_mask = exterior(model_mask(reference))
    comparisons,tiles = {},[]
    for i in (29,42,44,46,48,50,51,60):
        originals = (wave_old[i],wave_new[i])
        masks = [exterior(model_mask(frame)) for frame in originals]
        a,b = [pair_measures(reference_mask,mask,REGIONS["performing_arm_side"]) for mask in masks]
        comparisons[i] = {"seconds":i/FPS, "pose_id":rows[i]["ParamNagiTrackingFrame"],
                          old_version:a, new_version:b,
                          "median_hand_xy":list(map(hand_center,originals)),
                          "rgb_max_difference":int(abs(originals[0].astype("int16")-originals[1]).max())}
        if args.fingers:
            aligned = {version: {
                "arm_side":pair_measures(display_mask,mask,REGIONS["performing_arm_side"]),
                "fingers_and_palm":pair_measures(display_mask,mask,(175,156,248,238)),
                "hair_separation":pair_measures(display_mask,mask,(220,352,250,433)),
            } for version,mask in zip((old_version,new_version),masks,strict=True)}
            comparisons[i]["same_rgb_threshold"] = aligned
        if i==46:
            for version,frame,mask in zip((old_version,new_version),originals,masks,strict=True):
                part = detail(frame,reference)
                part["elbow_and_hair_root_boundary"] = pair_measures(reference_mask,mask,(185,326,258,363))
                part["back_hair_tip_boundary"] = pair_measures(reference_mask,mask,(194,386,264,429))
                if args.tips:
                    for region,box in {
                        "hair_separation":(220,352,250,433),
                        "skirt_outer_edge":(226,437,256,500),
                    }.items():
                        part[region]=pair_measures(reference_mask,mask,box)
                comparisons[i][version+"_detail"] = part
        if i in (44,46,48,50):
            tiles.append((f"原画03と {i/FPS:.2f} 秒", (art,*map(Image.fromarray,originals))))
    peak = comparisons[46]
    old_detail,new_detail = (peak[version+"_detail"] for version in (old_version,new_version))
    if args.fingers:
        base, revised = (peak["same_rgb_threshold"][v] for v in (old_version,new_version))
        assert revised["fingers_and_palm"]["edge_max_px"] < base["fingers_and_palm"]["edge_max_px"]
        assert revised["fingers_and_palm"]["edge_mean_px"] < base["fingers_and_palm"]["edge_mean_px"]
        assert revised["hair_separation"] == base["hair_separation"]
        wrist=(slice(239,251),slice(196,226))
        wrist_old,wrist_new=(frames[46][wrist] for frames in (wave_old,wave_new))
        peak["wrist_max_rgb_delta"] = int(abs(wrist_old.astype("int16")-wrist_new).max())
        assert peak["wrist_max_rgb_delta"] <= 3
    else:
        assert new_detail["hair_mean_abs_distance_px"] < old_detail["hair_mean_abs_distance_px"]
        if args.tips:
            assert new_detail["hair_max_abs_distance_px"] < old_detail["hair_max_abs_distance_px"]
            for region in ("hair_separation","skirt_outer_edge"):
                assert new_detail[region]["edge_mean_px"] < old_detail[region]["edge_mean_px"]
            assert new_detail["elbow_and_hair_root_boundary"]["edge_max_px"] <= 5
        elif args.target == ROOT:
            assert new_detail["sleeve_interior_mean_abs_rgb"] < old_detail["sleeve_interior_mean_abs_rgb"]
        else:
            for region in ("elbow_and_hair_root_boundary","back_hair_tip_boundary"):
                assert new_detail[region]["edge_mean_px"] < old_detail[region]["edge_mean_px"]
        assert peak[new_version]["edge_mean_px"] < peak[old_version]["edge_mean_px"]
        assert peak["median_hand_xy"][0] == peak["median_hand_xy"][1]
    assert all(comparisons[i]["rgb_max_difference"]<=1 for i in (29,60))
    assert np.array_equal(wave_new[0],wave_new[-1])
    changed,foreign_change = [],0
    for i,(a,b) in enumerate(zip(wave_old,wave_new,strict=True)):
        delta = np.any(abs(a.astype("int16")-b)>1,axis=2)
        if delta.any():
            changed.append(i)
        if args.fingers:
            delta[140:274,156:256] = False
        elif args.tips:
            delta[345:538,209:278] = False
        elif args.target == ROOT:
            delta[264:424,175:291] = False
        else:
            delta[248:453,165:271] = False
        foreign_change += int(delta.sum())
    smoke = {}
    for k,span in spans.items():
        if k=="wave":
            continue
        smoke[k] = {"frames":len(before[span]),
                    "max_channel_delta":max(int(abs(a.astype("int16")-b).max())
                                             for a,b in zip(before[span],after[span],strict=True))}
    assert max(s["max_channel_delta"] for s in smoke.values()) <= 1
    if args.fingers:
        title,crop = "あいさつ03　指先と袖口",(168,147,273,285)
    else:
        title,crop = "あいさつ03　ひじ下の髪と衣装",((182,258,309,540) if args.tips else CROP)
    filename="wave-fingers-detail.jpg" if args.fingers else "wave-sleeve-hair-detail.jpg"
    sheet(tiles,crop,265,2,title,out/filename,
          labels=f"原画 / {old_version} / {new_version}")
    encode(wave_old,wave_new,out/f"wave-{old_version}-{new_version}.mp4",
           (old_version,new_version),hand=args.fingers)
    previous.write(out/"wave-verification.json",{"comparisons":comparisons,"hair_y_px":HAIR_ROWS,
        "reference_hair_left_edge_px":hair_edge(reference).tolist(),"checked_wave_frames":len(wave_new),
        "changed_frames_over_one_level":changed,"outside_estimated_roi_pixels_over_one_level":foreign_change,
        "other_motion_controls":smoke,"return_equals_idle":True})
    previous.make_zip(new,args.work/f"{args.target.name}-VTS.zip")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--base",type=Path,default=V20)
    p.add_argument("--target",type=Path,default=ROOT)
    p.add_argument("--tips",action="store_true",help="Check the restored hair tips and skirt edge")
    p.add_argument("--fingers",action="store_true",help="Compare the fingers under the same RGB threshold")
    main(p.parse_args())
