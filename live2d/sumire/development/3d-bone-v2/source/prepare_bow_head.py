"""Author solid intermediate head drawings from the two new registered studies."""
from pathlib import Path
import csv
import sys

import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
PARTS=ROOT/"source"/"parts"
# Reuse the numerical interpolation routine. Both inputs are new v2 artwork.
sys.path.insert(0,str(ROOT.parent/"3d-bone-v1"/"source"))
sys.dont_write_bytecode=True
from hand_transitions import field, morph, nearest_colors

BOX=(146,0,368,225)
POINTS={
 "HeadFront":[(254,7),(227,18),(282,20),(181,64),(330,64),(164,134),(343,132),
  (184,177),(325,176),(229,109),(279,109),(256,118),(256,156),(256,168),
  (213,130),(302,130),(207,174),(308,171)],
 "HeadBow":[(254,30),(225,40),(286,43),(182,78),(332,78),(168,144),(342,143),
  (189,175),(324,177),(228,164),(278,164),(255,171),(255,186),(256,198),
  (209,162),(299,160),(205,185),(303,187)],
}

def sample(name,row):
    im=Image.new("RGBA",(BOX[2]-BOX[0],BOX[3]-BOX[1]))
    im.paste(Image.open(PARTS/(name+".png")),(int(row[4])-BOX[0],int(row[5])-BOX[1]))
    data=np.asarray(im)
    h,w=data.shape[:2]
    anchors=np.array(POINTS[name],dtype=float)-np.array(BOX[:2])
    pins=np.array([(0,0),(w-1,0),(0,h-1),(w-1,h-1),(0,h/2),(w-1,h/2)])
    return np.vstack((anchors,pins)),nearest_colors(data),field(data[:,:,3]/255)

def generate():
    with (PARTS/"layers.csv").open() as f:
        rows=[r for r in csv.reader(f) if not r[0].startswith("HeadMid")]
    lookup={r[0]:r for r in rows}
    a,b=(sample(name,lookup[name]) for name in ("HeadFront","HeadBow"))
    poses=[(.22,"HeadFront")]
    n=10
    for i in range(1,n):
        t=i/n
        image=morph(a,b,t)
        name=f"HeadMid{i:02}"
        box=image.getchannel("A").getbbox()
        image.crop(box).save(PARTS/(name+".png"))
        coords=(box[0]+BOX[0],box[1]+BOX[1],box[2]+BOX[0],box[3]+BOX[1])
        rows.append([name,"Head",350,"pose",*coords])
        poses.append((.22+.60*t,name))
    poses.append((.82,"HeadBow"))
    for row in rows:
        if row[0] in {"HeadFront","HeadBow"}:
            row[1]="Head";row[3]="pose";row[2]="350"
    with (PARTS/"layers.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    with (PARTS/"bow-head-visibility.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        for i,(center,name) in enumerate(poses):
            lo=(poses[i-1][0]+center)/2 if i else 0
            hi=(poses[i+1][0]+center)/2 if i+1<len(poses) else 1
            writer.writerow((name,f"{lo:.5f}",f"{hi:.5f}"))

if __name__=="__main__":
    generate()
