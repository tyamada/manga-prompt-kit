"""Render and verify the hair edge correction without changing the wave path."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

from prepare_v106 import ROOT, OLD, ART

sys.path.insert(0, str(OLD/"source"))
from verify_v105 import prior

DETAIL = (184,338,264,443)
RETURN_FRAMES = (54,55,56)


def compare_return(before, after, output, detail=DETAIL):
    height = 260
    width = round(height*(detail[2]-detail[0])/(detail[3]-detail[1]))
    page = Image.new("RGB", (3*(width+12)+16, 2*(height+34)+75), prior.BACKGROUND)
    pen = ImageDraw.Draw(page)
    pen.text((12,8),"瀬尾凪「あいさつ」 戻りの後ろ髪", fill=prior.INK, font=prior.font(24))
    for column, frame in enumerate(RETURN_FRAMES):
        x = 12+column*(width+12)
        for row, (version, pictures) in enumerate((("v105",before),("v106",after))):
            y = 49+row*(height+34)
            pen.text((x,y),f"{frame/prior.FPS:.2f}秒  {version}", fill=prior.INK, font=prior.font(17))
            picture = Image.fromarray(pictures[prior.HOLD+frame])
            page.paste(prior.box_crop(picture,detail,height),(x,y+25))
    pen.text((12,page.height-24),"瀬尾凪 / こまいろ日和 / CC BY 4.0", fill=prior.INK, font=prior.font(14))
    page.save(output,quality=96,subsampling=0)


def verify(base, work, classes, cubism):
    output = ROOT/"preview"
    output.mkdir(parents=True,exist_ok=True)
    motions = ROOT/"runtime/motions"
    for path in sorted(motions.glob("*.json")):
        if path.read_bytes() != (OLD/"runtime/motions"/path.name).read_bytes():
            raise ValueError(f"Motion changed: {path.name}")
    motion = prior.read(motions/"wave.motion3.json")
    count = round(motion["Meta"]["Duration"]*prior.FPS)+1
    assert count == prior.FRAME_COUNT
    sample = prior.previous.preview_runtime.sample

    def row(**parameters):
        return prior.previous.row(**({"ParamNagiBowEyeClose":0}|parameters))

    rows = [row() for _ in range(prior.HOLD)]
    rows.extend(row(**{curve["Id"]:sample(curve,min(i/prior.FPS,motion["Meta"]["Duration"]))
                       for curve in motion["Curves"]}) for i in range(count))
    rows.extend(row() for _ in range(prior.HOLD))
    before = np.memmap(base/"v105-wave.rgb",mode="r",dtype=np.uint8).reshape(-1,prior.HEIGHT,prior.WIDTH,3)
    after = prior.previous.preview_runtime.render(ROOT/"runtime",rows,work,classes,cubism,"v106-wave")
    changes = []
    for i,(old,new) in enumerate(zip(before,after,strict=True)):
        y,x = np.where(np.any(old!=new,axis=2))
        if not x.size:
            continue
        outside = (x<232)|(x>261)|(y<404)|(y>425)
        color_delta = np.abs(old[y,x].astype(np.int16)-new[y,x])
        if np.any(color_delta[outside]>1):
            raise ValueError(f"A pixel outside the hair detail changed in frame {i-prior.HOLD}")
        _,center_before,wrist_before = prior.hand(old)
        _,center_after,wrist_after = prior.hand(new)
        changes.append({"frame":i-prior.HOLD,"time_s":round((i-prior.HOLD)/prior.FPS,4),
                        "changed_pixels":int(x.size),
                        "bounds_xyxy":[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)],
                        "hand_center_identical":bool(np.array_equal(center_before,center_after)),
                        "wrist_identical":bool(np.array_equal(wrist_before,wrist_after))})
    peak = prior.HOLD+prior.TARGET
    key_identical = bool(np.array_equal(before[peak],after[peak]))
    idle_restored = all(np.array_equal(before[0],after[i]) for i in (0,prior.HOLD,-prior.HOLD-1,-1))
    feet_match = bool(np.array_equal(before[:,820:],after[:,820:]))
    if [change["frame"] for change in changes] != [54,55] or not (key_identical and idle_restored and feet_match):
        raise ValueError(f"Unexpected affected frames or changes to the key pose: {changes}")
    if not all(c["hand_center_identical"] and c["wrist_identical"] for c in changes):
        raise ValueError(f"Hand path changed: {changes}")
    def boundary_steps(frames):
        # Count pixels switching between dark hair and the light background
        # in a fixed crop below the elbow, for each pair of adjacent poses.
        crops = frames[prior.HOLD+53:prior.HOLD+57,374:429,198:248].astype(np.int16)
        dark = (crops[...,0]<150)&(crops[...,2]-crops[...,0]>10)
        return [int(np.count_nonzero(first^second)) for first,second in zip(dark[:-1],dark[1:])]

    motion_steps = {"frames":[53,54,55,56],"v105":boundary_steps(before),"v106":boundary_steps(after)}
    def gap_widths(frames):
        # The outer, middle and rear locks run left to right on this row.
        widths = []
        for image in frames[prior.HOLD+54:prior.HOLD+57]:
            pixels = image[389,199:244].astype(np.int16)
            dark = (pixels[:,0]<150)&(pixels[:,2]-pixels[:,0]>10)
            edges = np.diff(np.r_[False,dark,False].astype(int))
            runs = [(start,end) for start,end in zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1))
                    if end-start>=2]
            widths.append(int(runs[2][0]-runs[1][1]) if len(runs)>=3 else 0)
        return widths

    gap = {"frames":[54,55,56],"image_row":389,"v105":gap_widths(before),"v106":gap_widths(after)}
    def first_lock_x(frames):
        positions = []
        for image in frames[prior.HOLD+53:prior.HOLD+57]:
            pixels = image[389,199:244].astype(np.int16)
            dark = (pixels[:,0]<150)&(pixels[:,2]-pixels[:,0]>10)
            edges = np.diff(np.r_[False,dark,False].astype(int))
            start,end = next((start,end) for start,end in
                             zip(np.flatnonzero(edges==1),np.flatnonzero(edges==-1)) if end-start>=2)
            positions.append(float(199+(start+end-1)/2))
        return positions

    outer_lock = {"frames":[53,54,55,56],"image_row":389,
                  "v105":first_lock_x(before),"v106":first_lock_x(after)}
    before_step = max(abs(np.diff(outer_lock["v105"])))
    after_step = max(abs(np.diff(outer_lock["v106"])))
    if after_step>before_step:
        raise ValueError(f"The largest sideways step did not decrease: {outer_lock}")
    if gap["v105"]!=gap["v106"]:
        raise ValueError(f"The opening between the locks changed: {gap}")
    def middle_tip_y(frames):
        tips = []
        for frame, bounds in ((54,(218,229)),(55,(213,225)),(56,(210,222))):
            pixels = frames[prior.HOLD+frame,389:416,bounds[0]:bounds[1]].astype(np.int16)
            dark = (pixels[...,0]<150)&(pixels[...,2]-pixels[...,0]>10)
            tips.append(int(389+np.flatnonzero(dark.sum(axis=1)>=2)[-1]))
        return tips

    middle_tip = {"frames":[54,55,56],"v105":middle_tip_y(before),"v106":middle_tip_y(after)}
    if middle_tip["v106"]!=middle_tip["v105"]:
        raise ValueError(f"The middle tip changed: {middle_tip}")
    def rear_edge_x(frames):
        # Use contrast against the adjacent background to include the pale
        # edge of the lower tip, excluding single isolated pixels.
        contour = []
        for frame in (54,55,56):
            pixels = frames[prior.HOLD+frame,416:434,230:265].astype(np.int16)
            bg = frames[prior.HOLD+frame,416:434,223:224].astype(np.int16)
            covered = np.max(np.abs(bg-pixels),axis=2)>=22
            valid = covered[:,:-1]&covered[:,1:]
            if not np.all(valid.any(axis=1)):
                raise ValueError(f"Could not locate the lower rear lock in frame {frame}")
            contour.append((230+np.argmax(valid,axis=1)).tolist())
        return contour

    rear = {"frames":[54,55,56],"image_rows":list(range(416,434)),
            "v105":rear_edge_x(before),"v106":rear_edge_x(after)}
    biggest = {v:int(np.abs(np.diff(rear[v],axis=0)).max()) for v in ("v105","v106")}
    average = {v:round(float(np.abs(np.diff(rear[v],axis=0)).mean()),3) for v in ("v105","v106")}
    if rear["v106"]!=rear["v105"]:
        raise ValueError(f"The rear edge moved: {rear}")
    rear["max_step_px"] = biggest
    rear["mean_step_px"] = average
    def highlight_mean(frames):
        region = frames[prior.HOLD+53:prior.HOLD+57,411:419,249:254]
        return [round(float(value),3) for value in np.mean(region,axis=(1,2,3))]

    highlight = {"frames":[53,54,55,56],"bounds_xyxy":[249,411,254,419],
                 "v105":highlight_mean(before),"v106":highlight_mean(after)}
    largest = {v:round(float(np.abs(np.diff(highlight[v])).max()),3) for v in ("v105","v106")}
    if largest["v106"]>=largest["v105"]:
        raise ValueError(f"The highlight still changes abruptly: {highlight}")
    highlight["max_step_rgb"] = largest
    report = {"highlight":highlight,"rear_lock_contour":rear,"middle_tip_y_px":middle_tip,"outer_lock_center_x_px":outer_lock,"return_gap_width_px":gap,"return_hair_boundary_change_pixels":motion_steps,
              "fps":prior.FPS,"rendered_frames":len(rows),"key_1_77_s_identical":key_identical,
              "idle_restored":idle_restored,"shoe_pixels_equal":feet_match,"motion_curves_identical":True,
              "changed_frames":changes}
    (output/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

    art = np.asarray(Image.open(work/ART).convert("RGB"))
    panel = Image.new("RGB", (3*266+16,420), prior.BACKGROUND)
    pen = ImageDraw.Draw(panel)
    pen.text((12,8),"瀬尾凪「あいさつ」1.77秒　ひじの外縁と後ろ髪", fill=prior.INK, font=prior.font(23))
    reference, old_key, new_key = map(Image.fromarray,(art,before[peak],after[peak]))
    panels = (("位置合わせした原画",reference),("原画 × v105",Image.blend(reference,old_key,.5)),
              ("原画 × v106",Image.blend(reference,new_key,.5)))
    for i,(label,picture) in enumerate(panels):
        x=12+266*i
        pen.text((x,45),label,fill=prior.INK,font=prior.font(17))
        panel.paste(prior.box_crop(picture,(172,304,272,448),320),(x,71))
    pen.text((12,399),"瀬尾凪 / こまいろ日和 / CC BY 4.0",fill=prior.INK,font=prior.font(14))
    panel.save(output/"wave-177-overlays.jpg",quality=95,subsampling=0)
    compare_return(before,after,output/"wave-return-hair.jpg")
    compare_return(before,after,output/"wave-return-highlight.jpg",(228,398,268,429))
    prior.playback(output/"v105-v106-wave.mp4",before,after,"あいさつ",prior.DETAILS["wave"],
                   versions=("v105 修正前","v106 修正後"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","classes","cubism"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    verify(args.base,args.work,args.classes,args.cubism)
