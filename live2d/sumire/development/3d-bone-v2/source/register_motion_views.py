"""Register motion reference artwork and estimate depth constraints from its side views."""
import csv
import json
from math import atan2, degrees, sqrt
from pathlib import Path

from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/"art/motion-views"
VERIFY=ROOT/"verification"
FLOOR=990


def scale(points):
    return 312/(points["floor"][1]-points["knee"][1])


def delta(points,a,b):
    x=(points[b][0]-points[a][0])*points["forward"]*scale(points)
    y=(points[a][1]-points[b][1])*scale(points)
    return x,y


def pitch(points,a,b):
    z,y=delta(points,a,b)
    return degrees(atan2(z,abs(y)))


def bow_reference(name,mark):
    side,other=mark["side"],mark["45"]
    a=pitch(side,"pelvis","neck")
    z,y=delta(other,"pelvis","neck")
    b=degrees(atan2(z*sqrt(2),abs(y)))
    return dict(pose=name,side_torso_deg=a,oblique_torso_deg=b,
                side_arm_back_deg=-pitch(side,"shoulder","wrist"),
                pelvis_depth_from_ankle_px=delta(side,"ankle","pelvis")[0])


def palm_reference(name,mark):
    side,other=mark["side"],mark["45"]
    result={"pose":name}
    for label,a,b in (("upper","shoulder","elbow"),("forearm","elbow","wrist"),("hand","wrist","palm")):
        z,y=delta(side,a,b)
        oz,oy=delta(other,a,b)
        result[label]=dict(side_depth_px=z,side_vertical_px=y,oblique_axis_px=oz,oblique_vertical_px=oy)
    return result


def plate(im,mark,view_id):
    sample_w,sample_h=mark["sample"]
    points=mark[view_id]
    edge=im.width//2 if view_id=="45" else 0
    pane=im.crop((edge,0,im.width if view_id=="45" else im.width//2,im.height))
    s=min(scale(points),960/(points["floor"][1]-18))
    dx=im.width/sample_w
    dy=im.height/sample_h
    x,y=points["floor"]
    return pane.transform((768,1024),Image.Transform.AFFINE,
        (dx/s,0,dx*(x-384/s)-edge,0,dy/s,dy*(y-FLOOR/s)),Image.Resampling.BICUBIC,
        fillcolor=pane.getpixel((5,5)))


def main():
    data=json.loads((ART/"landmarks.json").read_text(encoding="utf-8"))
    out=Image.new("RGB",(len(data)*240,670),"#f6f4f7")
    label=ImageDraw.Draw(out)
    rows=[]
    for i,(name,mark) in enumerate(data.items()):
        raw=Image.open(ART/(name+".png")).convert("RGB")
        for j,view in enumerate(("side","45")):
            points=mark[view]
            for joint,coord in points.items():
                if joint!="forward":
                    rows.append((name,view,joint,*coord,*mark["sample"]))
            image=plate(raw,mark,view)
            image.save(ART/f"{name}-{view}.jpg",quality=94,subsampling=0)
            out.paste(image.resize((240,320),Image.Resampling.LANCZOS),(240*i,j*328+15))
        label.text((240*i+5,2),name.upper(),fill="#2e273a")
    out.save(VERIFY/"motion-view-art.jpg",quality=94,subsampling=0)
    with (VERIFY/"motion-view-landmarks.csv").open("w",newline="",encoding="utf-8") as f:
        writer=csv.writer(f,lineterminator="\n")
        writer.writerow(("pose","view","landmark","x","y","sample_width","sample_height"))
        writer.writerows(rows)
    bows=[bow_reference(name,data[name]) for name in ("bow-rise","bow-entry","bow-deep")]
    palms=[palm_reference(name,data[name]) for name in ("palm-turn","palm-present")]
    # Use the original frontal proportions as a prior because a drawing's
    # shoulder and pelvis centres are only annotated estimates.
    strengths=(.44,.53,1.)
    bow_keys=[[0,0,0,0]]
    for strength,b in zip(strengths,bows):
        prior=41*strength
        measured=.65*b["side_torso_deg"]+.35*b["oblique_torso_deg"]
        torso=.75*prior+.25*measured
        back=.8*(39*strength)+.2*b["side_arm_back_deg"]
        pelvis=.8*(-37*strength)+.2*(b["pelvis_depth_from_ankle_px"]-10)
        bow_keys.append([strength,round(torso,4),round(back,4),round(pelvis,4)])
    shifts=[round(delta(data[name]["side"],"ankle","pelvis")[0]-10,4)
            for name in ("shift-screen-left","shift-screen-right")]
    result=dict(bow_key_columns=["bow","torso_pitch_deg","arm_back_deg","pelvis_depth_px"],
                bow_keys=bow_keys,shift_pelvis_depth_px=shifts,bow_measurements=bows,palm_measurements=palms)
    (ROOT/"source/motion-view-calibration.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__=="__main__":
    main()
