"""Fit v10 face and clothing to the registered v2 drawings without reposing its head."""
import argparse
import csv
from pathlib import Path
from shutil import copyfile
import sys

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
V10 = ROOT.with_name(ROOT.name.removesuffix("11") + "10")
sys.path.insert(0, str(V10 / "source"))
from compare_face_and_uniform import tracking

SCALE = .9375

UNIFORM_DEFORMER = """    record ChestKey(float x,float dx,float stretch,float down,float roll,float influence){}

    static ChestKey chestRow(double[] values,int offset,float influence){
        return new ChestKey((float)values[offset],(float)values[offset+1],
                            (float)values[offset+2],(float)values[offset+3],
                            (float)values[offset+4],influence);
    }

    static ChestKey blendChest(ChestKey a,ChestKey b,float t){
        return new ChestKey(a.x()+(b.x()-a.x())*t, a.dx()+(b.dx()-a.dx())*t,
            a.stretch()+(b.stretch()-a.stretch())*t, a.down()+(b.down()-a.down())*t,
            a.roll()+(b.roll()-a.roll())*t, a.influence()+(b.influence()-a.influence())*t);
    }

    static void uniformFit(float[] xy,int index,double[] key){
        float x=xy[index]*.9375f+20, y=xy[index+1]*.9375f;
        if(y<171||y>323)return;
        var neck=chestRow(key,1,78);
        var collar=chestRow(key,6,82);
        var bow=chestRow(key,11,80);
        ChestKey active;
        float height;
        if(y<200){
            active=neck;
            height=fade((y-186)/14);
        }else if(y<224){
            active=blendChest(neck,collar,fade((y-200)/24));
            height=1;
        }else if(y<239){
            active=blendChest(collar,bow,fade((y-224)/15));
            height=1;
        }else{
            active=bow;
            height=1-fade((y-263)/60);
        }

        // Hold the face above the jaw. At shoulder height, grade from the
        // corrected knot and ribbon to the outer edge of the uniform.
        float across=x-active.x();
        // The strands alongside the neck are part of the painted upper-body
        // cel. Spread their correction vertically while holding the jaw.
        float hair=.48f*fade((Math.abs(across)-22)/62);
        if(y<225){
            float longBlend=fade((y-171)/54);
            height=height+(longBlend-height)*hair;
        }
        float bowLeft=(float)key[18],bowRight=(float)key[19];
        float wing=across<0?bowLeft:bowRight;
        float bowShare=fade((y-223)/16);
        float wingShift=(wing-active.dx())*Math.min(1,Math.abs(across)/31);
        float inner=1-fade((Math.abs(across)-19)/(active.influence()-19));
        float left=(float)key[16], right=(float)key[17];
        float outerL=fade((320-x-43)/40)*(1-fade((223-x)/34));
        float outerR=fade((x-320-43)/40)*(1-fade((x-413)/34));
        float edgeHeight=fade((y-211)/21)*(1-fade((y-257)/54));

        float neckAcross=Math.max(-18,Math.min(18,across));
        float dx=height*(active.dx()+active.stretch()*neckAcross+bowShare*wingShift)*inner
                  +edgeHeight*(left*outerL+right*outerR);
        float dy=height*(active.down()+active.roll()*across)*inner;
        xy[index]+=dx/.9375f;
        xy[index+1]+=dy/.9375f;
    }

"""


def write_keys(work):
    original = tracking.read(V10 / "preview" / "face-uniform-position-measurements.json")["directions"]
    angles = [record["angle_x"] for record in original]
    chest_rows = []
    face_rows = []
    neutral=original[2]
    base_neck=sum(neutral["neck_y200"]["v10"])/2
    base_collar=neutral["points"]["collar_v"]["v10"][0]
    base_knot=neutral["points"]["ribbon_knot"]["v10"][0]
    rolls=(-.12,-.02,0,.02,.14)
    for index,data in enumerate(original):
        points=data["points"]
        old_neck=data["neck_y200"]["v10"]
        new_neck=data["neck_y200"]["art"]
        stretch=(new_neck[1]-new_neck[0])/(old_neck[1]-old_neck[0])-1
        neck=[base_neck,-data["neck_center_delta_x_px"],stretch,0,0]
        dx,dy=points["collar_v"]["delta_xy_px"]
        collar=[base_collar,-dx,stretch*.3,-dy,rolls[index]*.4]
        dx,dy=points["ribbon_knot"]["delta_xy_px"]
        bow=[base_knot,-dx,0,-dy,rolls[index]]
        a,b=data["shoulders_y235"]["art"],data["shoulders_y235"]["v10"]
        ribbons=data["ribbon_y224_to269"]
        wings=[ribbons["art"][side]-ribbons["v10"][side] for side in ("left_x","right_x")]
        chest_rows.append(neck+collar+bow+[a[0]-b[0],a[1]-b[1],*wings])
        face_rows.append([
            *(-x/SCALE for x in points["eye_screen_left"]["delta_xy_px"]),
            *(-x/SCALE for x in points["eye_screen_right"]["delta_xy_px"]),
            *(-x/SCALE for x in points["mouth"]["delta_xy_px"]),
            *((m-n)/SCALE for m,n in zip(points["mouth"]["delta_xy_px"], points["nose"]["delta_xy_px"])),
        ])

    def values(rows, angle):
        return np.array([np.interp(angle,angles,col) for col in np.array(rows).T])

    with (work / "uniform-keys.csv").open("w", encoding="ascii", newline="") as out:
        writer=csv.writer(out)
        for angle in (-16,-8,0,8,10,12,14,16):
            writer.writerow([angle, *values(chest_rows,angle)])

    file=work/"art-face-keys.csv"
    corrected=[]
    for row in np.loadtxt(file,delimiter=","):
        angle=row[0]
        facial=values(face_rows,angle)
        row[1:5] += facial[:4]
        row[6] += facial[1]*.55
        row[8] += facial[3]*.55
        row[9:11] += facial[4:6]
        row[17:19] += facial[6:8]
        far_left=max(0,min(1,-angle/16))
        far_right=max(0,min(1,angle/16))
        row[11:13] *= [1+.14*far_left,1+.14*far_right]
        row[13:15] *= [1+.065+.12*far_left,1+.065+.12*far_right]
        corrected.append(row)
    np.savetxt(file, corrected, delimiter=",")


def improve_stroke(path, gain):
    im=Image.open(path).convert("RGBA")
    alpha=np.asarray(im.getchannel("A"),dtype=float)
    im.putalpha(Image.fromarray(np.uint8(np.rint(np.minimum(alpha*gain,255)))))
    im.save(path)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v10_work",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    args.work.mkdir(exist_ok=True,parents=True)
    sheets=("sprites.csv","placements.csv","head-landmarks.csv","head-warp.csv","ear-keys.csv",
            "art-face-keys.csv","manifest.json","wave.motion3.json","explain.motion3.json","bow.motion3.json",
            "shift.motion3.json")
    names={row[0] for row in csv.reader((args.v10_work/"sprites.csv").read_text().splitlines())}
    names.update(("Lip","Mouth","EarL","EarR","EarOpening","ArtRound",
                  *(f"ArtNose{i}" for i in range(5))))
    names.update(f"{part}{side}" for part in ("Sclera","Lash","Blink","Iris","Brow") for side in ("L","R"))
    for name in (*sheets,*(stem+".png" for stem in names)):
        copyfile(args.v10_work/name,args.work/name)
    write_keys(args.work)
    improve_stroke(args.work/"Lip.png",1.30)
    improve_stroke(args.work/"ArtNose0.png",1.21)
    code=(args.v10_work/"TrackingModel.java").read_text(encoding="utf-8")
    code=code.replace("tracking-v10","tracking-v11").replace("表情・追従 v10","表情・追従 v11")
    marker='        var head=warp("PaintedHeadTurn",BuildNagi.ROOT,headKeys,64,55,'
    if code.count(marker)!=1:
        raise RuntimeError("Could not locate the v10 head warp")
    code=code.replace("    void run() throws Exception {",UNIFORM_DEFORMER+"    void run() throws Exception {")
    code=code.replace("    final Map<Float,double[]> artKeys = new HashMap<>();",
        "    final Map<Float,double[]> artKeys = new HashMap<>();\n"
        "    final Map<Float,double[]> uniformKeys = new HashMap<>();")
    code=code.replace(marker, """        for(double[] key:csv("uniform-keys.csv"))uniformKeys.put((float)key[0],key);
""" + marker)
    code=code.replace("body(poses,head,withValues(x,0,8,10,12,14,16));",
        "body(poses,head,withValues(x,-16,-8,0,8,10,12,14,16));")
    code=code.replace("for(int i=0;i<points.length;i+=2)jawSides(points,i,angle);",
        """for(int i=0;i<points.length;i+=2){
                jawSides(points,i,angle);
                uniformFit(points,i,uniformKeys.get(angle));
            }""")
    (args.work/"TrackingModel.java").write_text(code,encoding="utf-8")


if __name__=="__main__":
    main()
