"""Make a single opaque silhouette between the two registered hand drawings."""
import csv
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from palm_gesture import PalmPose, angle, basis, bind_arm

ROOT = Path(__file__).resolve().parents[1]
PARTS = ROOT / "source/parts"
BOX = (56, 441, 130, 579)
START, END, STEPS = .32, .89, 24
# Shared wrist first, then the visible silhouette on the thumb and finger
# sides. Hidden fingertips correspond to regions of the visible contour.
MARKS = {
    "HandR": [(94,453),(112,460),(103,456),(79,485),(72,502),(73,520),
              (80,535),(87,545),(92,544),(97,541),(100,533),(104,525),
              (107,503),(110,478)],
    "HandRPresent": [(94,454),(112,460),(103,457),(75,469),(70,485),(78,479),
                     (77,500),(78,513),(80,516),(86,513),(92,506),(98,497),
                     (103,484),(105,471)],
}
sys.path.insert(0,str(ROOT.parent/"3d-bone-v1"/"source"))
sys.dont_write_bytecode=True
from hand_transitions import field, morph, nearest_colors


def load(name,row):
    canvas=Image.new("RGBA",(BOX[2]-BOX[0],BOX[3]-BOX[1]))
    with Image.open(PARTS/(name+".png")) as im:
        canvas.paste(im,(int(row[4])-BOX[0],int(row[5])-BOX[1]))
    data=np.asarray(canvas)
    h,w=data.shape[:2]
    points=np.asarray(MARKS[name],float)
    if name=="HandRPresent":
        # The authored landmarks were marked on the original registered
        # palm. Carry them into the current inverse-projected texture.
        bind=bind_arm()
        wrist=bind[2]
        rest=angle(bind[3]-wrist)
        old_width=1-.49*math.exp(-((1-.62)/.19)**2)
        old=basis(math.radians(171))@np.diag([1,old_width])@basis(-rest)
        current=PalmPose(bind,1).hand
        points=wrist+(np.linalg.solve(current,old)@(points-wrist).T).T
    points=points-BOX[:2]
    pins=[(0,0),(w-1,0),(0,h-1),(w-1,h-1),(0,h/2),(w-1,h/2)]
    return np.vstack((points,pins)),nearest_colors(data),field(data[:,:,3]/255)


def definition(image):
    # Keep a dark warm edge independent of interior alpha and exempt the
    # three-pixel band deliberately tucked inside the cuff.
    data=np.asarray(image).copy()
    signed=field(data[:,:,3]/255)
    y=np.arange(data.shape[0])[:,None]+BOX[1]
    weight=np.clip((2.25-signed)/1.35,0,1)*np.clip((y-458)/21,0,1)*.89
    weight=np.where((signed>-.55)&(data[:,:,3]>0),weight,0)[:,:,None]
    data[:,:,:3]=np.rint(data[:,:,:3]*(1-weight)+np.array([105,70,61])*weight)
    return Image.fromarray(data)


def generate():
    with (PARTS/"layers.csv").open() as f:
        rows=[r for r in csv.reader(f) if not r[0].startswith("HandRTurn")]
    lookup={r[0]:r for r in rows}
    rest,palm=(load(name,lookup[name]) for name in ("HandR","HandRPresent"))
    centers=[(START,"HandR")]
    for i in range(1,STEPS):
        t=i/STEPS
        image=definition(morph(rest,palm,t))
        name=f"HandRTurn{i:02}"
        box=image.getchannel("A").getbbox()
        image.crop(box).save(PARTS/(name+".png"))
        absolute=tuple(value+offset for value,offset in zip(box,(*BOX[:2],*BOX[:2])))
        rows.append([name,"HandR",252,"palm",*absolute])
        centers.append((START+(END-START)*t,name))
    # Match the last interpolated contour to the final source drawing.
    image=definition(morph(rest,palm,1))
    box=image.getchannel("A").getbbox()
    image.crop(box).save(PARTS/"HandRPresent.png")
    lookup["HandRPresent"][4:]=[value+offset for value,offset in zip(box,(*BOX[:2],*BOX[:2]))]
    centers.append((END,"HandRPresent"))
    boundaries=[(a[0]+b[0])/2 for a,b in zip(centers,centers[1:])]
    # Enter the first broader palm cel slightly earlier at the edge-on turn.
    # The 1.417 s motion sample then uses a single drawing at full opacity.
    boundaries[14]-=.0035
    with (PARTS/"layers.csv").open("w",newline="") as f:
        csv.writer(f,lineterminator="\n").writerows(rows)
    with (PARTS/"palm-visibility.csv").open("w",newline="") as f:
        writer=csv.writer(f,lineterminator="\n")
        for i,(_,name) in enumerate(centers):
            lo=boundaries[i-1] if i else 0
            hi=boundaries[i] if i<len(boundaries) else 1
            writer.writerow((name,f"{lo:.6f}",f"{hi:.6f}"))


if __name__=="__main__":
    generate()
