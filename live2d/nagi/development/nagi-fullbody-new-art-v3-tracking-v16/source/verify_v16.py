"""Compare the reconstructed neck and rounded cheek in the same Core camera."""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

from prepare_v16 import ROOT,V15,contour
sys.path.insert(0,str(V15/"source"))
from verify_v15 import previous

CHECKS=(-16,-11.89,-11.43,-8,0,8,11.43,11.89,16)
FPS=15
FRAMES=76
OUT=ROOT/"preview"
BG=previous.BG


def cheek(frame, angle):
    path,_=contour(frame)
    rows=np.array((153,158,163,168,173,178))
    op=max if angle>0 else min
    xs=np.array([op(path[path[:,1]==y,0]) for y in rows])
    chord=np.interp(rows,rows[[0,-1]],xs[[0,-1]])
    bulge=(xs-chord)*(1 if angle>0 else -1)
    return {"rows":rows.tolist(),"x_px":xs.tolist(),"outward_from_chord_px":bulge.tolist(),
            "max_bulge_px":round(float(bulge.max()),2)}


def image_overlay(data,fonts):
    w,h=205,168
    board=Image.new("RGB",(w*5,4*h+70),BG)
    draw=ImageDraw.Draw(board)
    draw.text((13,8),"瀬尾凪　頬から襟の比較",font=fonts[27],fill="#19263b")
    draw.text((13,45),"各組の上段がv15、下段がv16。同じ角度・画角。",font=fonts[18],fill="#19263b")
    for i,angle in enumerate(CHECKS):
        x=i%5*w
        for k,version in enumerate((15,16)):
            y=69+(2*(i//5)+k)*h
            draw.text((x+8,y+3),f"{angle:+g}°   v{version}",font=fonts[18],fill="#19263b")
            tile=Image.fromarray(data[k][i][137:256,238:412])
            board.paste(tile.resize((198,135),Image.Resampling.LANCZOS),(x+4,y+26))
    board.save(OUT/"v15-v16-cheek-neck-comparison.jpg",quality=93)


def movie(before,after,labels,angles,fonts):
    w,h=914,570
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
         "-framerate",str(FPS),"-i","-","-c:v","libx264","-crf","19","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(OUT/"v15-v16-six-expression-turns.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for i,sides in enumerate(zip(before,after,strict=True)):
            page=Image.new("RGB",(w,h),"#182132")
            draw=ImageDraw.Draw(page)
            draw.text((16,8),"瀬尾凪　v15 / v16　顔の輪郭と首から襟",font=fonts[22],fill="white")
            for j,f in enumerate(sides):
                x=j*454+14
                page.paste(Image.fromarray(f[37:308,203:442]).resize(
                    (426,483),Image.Resampling.LANCZOS),(x,47))
                draw.text((x+13,55),f"v{15+j}",font=fonts[18],fill="#182132")
            draw.text((17,540),f"{labels[i]}　角度X {angles[i]:+.2f}°　瀬尾凪 / こまいろ日和　CC BY 4.0",
                       font=fonts[18],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Video export failed")


def main(args):
    OUT.mkdir(exist_ok=True)
    previous.ROOT=ROOT
    previous.V12=V15
    old,new,expressions=previous.package(args.work)
    fonts=previous.fonts()
    def render(which,rows,tag):
        return previous.preview_runtime.render(which,rows,args.work,args.work,args.cubism,tag)
    row=previous.row
    exact=[render(model,[row(ParamAngleX=a) for a in CHECKS],f"v16-exact-{i}")
           for i,model in enumerate((old,new))]
    image_overlay(exact,fonts)
    curvature={str(angle):{f"v{15+i}":cheek(data[j],angle) for i,data in enumerate(exact)}
               for j,angle in enumerate(CHECKS) if abs(angle) in (11.43,11.89)}

    poses=[(x,y,z) for x in (-16,-8,0,8,16) for y,z in ((0,0),(5,12),(-5,-12))]
    rows=[row(ParamAngleX=x,ParamAngleY=y,ParamAngleZ=z) for x,y,z in poses]
    necks=[render(model,rows,f"v16-neck-{i}") for i,model in enumerate((old,new))]
    same_outline=[]
    # This fixed box tests the base of the collar. The throat above it is
    # intentionally allowed to shift and change its jaw shadow.
    for version,data in zip((15,16),necks,strict=True):
        collar=np.array(data[:,224:246,293:354],dtype=np.int16)
        delta=abs(collar-collar[6])
        same_outline.append({"version":version,"identical_collar_frames":int(np.sum(np.max(delta,axis=(1,2,3))==0)),
            "max_rgb_delta":int(delta.max())})
    if not args.quick:
        checks={}
        returning=render(new,[row(ParamAngleX=a,**p) for p in expressions.values()
                              for a in (0,-16,0,16,0)],"v16-returns")
        for i,name in enumerate(previous.LABELS):
            a,b,c=(returning[i*5+k] for k in (0,2,4))
            checks[name]=[bool(np.array_equal(a,b)),bool(np.array_equal(a,c))]
            assert all(checks[name])
        motion=[]
        labels=[]
        angles=[]
        for name,style in zip(previous.LABELS,expressions.values(),strict=True):
            for i in range(FRAMES):
                t=i/(FRAMES-1)
                wave=math.sin(math.tau*t)
                x=-16*wave if i not in (0,FRAMES//2,FRAMES-1) else 0.
                motion.append(row(**(style|{"ParamAngleX":x,"ParamEyeBallX":.38*wave,
                     "ParamEyeLOpen":1-.97*math.exp(-((t-.21)/.027)**2),
                     "ParamEyeROpen":1-.97*math.exp(-((t-.73)/.027)**2),
                     "ParamMouthOpenY":.59*wave**2*math.sin(t*31)**2})))
                labels.append(name)
                angles.append(x)
        playback=[render(model,motion,f"v16-motion-{i}") for i,model in enumerate((old,new))]
        movie(*playback,labels,angles,fonts)
        previous.write(OUT/"v16-verification.json",{"app":"Cubism Core","curvature":curvature,
            "neck_collar":same_outline,"neck_test_poses":poses,"expression_returns":checks,
            "comparison_frames":len(motion),"mac_vtube_studio":"not tested"})
        previous.make_zip(new,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--quick",action="store_true")
    main(p.parse_args())
