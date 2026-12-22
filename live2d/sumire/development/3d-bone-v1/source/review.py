from pathlib import Path
import csv
import json
import math
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "verification"
FPS = 24
BACKGROUND = (248,246,250)

def load(folder, frame):
    return Image.open(folder/f"frame-{frame:04}.png").convert("RGB")

def count_difference(a,b):
    return int(np.count_nonzero(np.any(a!=b,axis=-1)))

def contact_sheet(folder, frames, box, scaled, columns, name):
    width,height=scaled
    rows=math.ceil(len(frames)/columns)
    sheet=Image.new("RGB",(columns*width,rows*(height+23)),BACKGROUND)
    draw=ImageDraw.Draw(sheet)
    for i,frame in enumerate(frames):
        panel=load(folder,frame).crop(box).resize(scaled,Image.Resampling.LANCZOS)
        x,y=i%columns*width,i//columns*(height+23)
        sheet.paste(panel,(x,y))
        draw.text((x+10,y+height+3),f"{frame/FPS:.3f} s   F{frame}",fill="#393a50")
    sheet.save(VERIFY/name)

def inspect(frames, head):
    first=np.asarray(load(frames,0))
    last=np.asarray(load(frames,108))
    previous=first
    rows=[]
    minimum=first.shape[1]
    for frame in range(109):
        img=np.asarray(load(frames,frame))
        foreground=np.any(img!=BACKGROUND,axis=-1)
        x=np.where(foreground)[1]
        left=int(x.min())
        minimum=min(left,minimum)
        rows.append((frame,f"{frame/FPS:.6f}",left,
                     int(foreground[:,0].sum()),count_difference(first[900:],img[900:]),
                     count_difference(previous[:542,:204],img[:542,:204])))
        previous=img
    with (VERIFY/"palm-frame-check.csv").open("w",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("frame","seconds","leftmost_x","foreground_x0","shoe_diff_pixels","arm_roi_diff_previous"))
        writer.writerows(rows)
    with (VERIFY/"palm-bone-keys.csv").open() as stream:
        keys=list(csv.DictReader(stream))
    bones=[]
    for line in keys:
        x,y,z=(float(line[item]) for item in
               ("wrist_x","wrist_y","wrist_z_relative_to_elbow"))
        elbow_x,elbow_y=(float(line[k]) for k in ("elbow_x","elbow_y"))
        bones.append(math.dist((elbow_x,elbow_y,0),(x,y,z)))
    head_first=np.asarray(load(head,0))
    head_last=np.asarray(load(head,54))
    result={
        "fps":FPS,"palm_frames_including_end":len(rows),
        "palm_start_end_rgb_pixel_diff":count_difference(first,last),
        "shoe_max_rgb_pixel_diff":max(row[4] for row in rows),
        "min_left_margin_px":minimum,
        "max_foreground_at_left_edge":max(row[3] for row in rows),
        "forearm_3d_key_length_px":round(bones[0],4),
        "forearm_3d_key_length_span_px":round(max(bones)-min(bones),8),
        "head_test_start_end_rgb_pixel_diff":count_difference(head_first,head_last),
        "head_test_frame_18_rgb_pixel_diff":count_difference(head_first,np.asarray(load(head,18))),
        "head_test_frame_36_rgb_pixel_diff":count_difference(head_first,np.asarray(load(head,36))),
    }
    (VERIFY/"results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    if result["palm_start_end_rgb_pixel_diff"] or result["shoe_max_rgb_pixel_diff"] or not minimum:
        raise ValueError(result)
    contact_sheet(frames,(0,18,32,45,54,64,76,93,108),(0,14,510,558),(255,272),3,"palm-frames.png")
    contact_sheet(head,(0,18,36,54),(140,8,374,299),(234,291),4,"head-frames.png")
    print(json.dumps(result,ensure_ascii=True))

if __name__=="__main__":
    inspect(Path(sys.argv[1]),Path(sys.argv[2]))
