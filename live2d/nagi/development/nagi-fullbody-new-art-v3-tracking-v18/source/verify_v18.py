"""Inspect the v18 collar against originals and the v17 reference runtime."""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

from prepare_v18 import ROOT,V17,get_art,fabric,skin,reach
sys.path.insert(0,str(V17/"source"))
from verify_v17 import previous,ANGLES,KEYS,get_metrics,center_is_connected

OUT=ROOT/"preview"
BOX=(273,188,367,242)
INNER=(281,195,360,239)
FPS=24
SECONDS=12
MIDPOINTS=(-12,-4,4,12)
STEP=.125
SAMPLES=tuple(a+i*STEP for a in MIDPOINTS for i in range(-4,5))


def pixels(frame,rect):
    x,y,x1,y1=rect
    return frame[y:y1,x:x1]


def show(frame,rect,size):
    return Image.fromarray(pixels(frame,rect)).resize(size,Image.Resampling.LANCZOS)


def sheet(art,before,after,fonts):
    w,h=244,145
    page=Image.new("RGB",(100+w*5,3*h+99),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((13,9),"瀬尾凪　原画5方向の襟と v17・v18",font=fonts[27],fill="#19263b")
    d.text((13,49),"折り目・襟の内側の陰影を同じ画角で比較",font=fonts[18],fill="#19263b")
    for i,a in enumerate(KEYS):
        x=100+i*w
        d.text((x+8,74),f"{a:+g}°",font=fonts[15],fill="#19263b")
        for j,im in enumerate((art[a],before[a],after[a])):
            page.paste(show(im,BOX,(235,134)),(x+4,97+j*h))
    for i,label in enumerate(("原画","v17","v18")):
        d.text((16,105+i*h),label,font=fonts[18],fill="#19263b")
    page.save(OUT/"v17-v18-collar-five-originals.png",optimize=True)


def middle_sheet(old,new,fonts):
    angles=(-14,-12,-10,-6,-4,-2,2,4,6,10,12,14)
    w,h=181,118
    page=Image.new("RGB",(66+6*w,4*h+73),previous.BG)
    d=ImageDraw.Draw(page)
    d.text((12,8),"瀬尾凪　途中角度の襟",font=fonts[27],fill="#19263b")
    d.text((12,45),"各組の上段がv17、下段がv18",font=fonts[18],fill="#19263b")
    for i,a in enumerate(angles):
        x,y=66+i%6*w,69+i//6*2*h
        d.text((x+5,y),f"{a:+g}°",font=fonts[15],fill="#19263b")
        for j,data in enumerate((old,new)):
            page.paste(show(data[a],BOX,(172,96)),(x+4,y+j*h+20))
            if i%6==0:
                d.text((12,y+j*h+25),f"v{17+j}",font=fonts[15],fill="#19263b")
    page.save(OUT/"v17-v18-collar-intermediate.png",optimize=True)


def comparison_error(raw,a,b):
    src,old,new=[pixels(p,INNER).astype("float32") for p in (raw,a,b)]
    fabrics=[fabric(im/255) for im in (src,old,new)]
    roi=fabrics[0]&fabrics[1]&fabrics[2]
    roi&=~reach(skin(src/255),3)
    # Comparing gradients as well as colors limits the effect of broad palette
    # differences, and makes the crease agreement visible in the figures.
    grad=[]
    for im in (src,old,new):
        gray=cv2.cvtColor(im,cv2.COLOR_RGB2GRAY)
        grad.append(np.hypot(cv2.Sobel(gray,cv2.CV_32F,1,0),
                             cv2.Sobel(gray,cv2.CV_32F,0,1))/4)
    return {"common_cloth_pixels":int(roi.sum()),
            "rgb_mae_v17":round(float(abs(old-src)[roi].mean()),3),
            "rgb_mae_v18":round(float(abs(new-src)[roi].mean()),3),
            "gradient_mae_v17":round(float(abs(grad[1]-grad[0])[roi].mean()),3),
            "gradient_mae_v18":round(float(abs(grad[2]-grad[0])[roi].mean()),3)}


def camera_video(before,after,angles,fonts):
    w,h=892,622
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
         "-video_size",f"{w}x{h}","-framerate",str(FPS),"-i","-",
         "-c:v","libx264","-preset","fast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",
         str(OUT/"v17-v18-collar-turn-comparison.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for i,(old,new) in enumerate(zip(before,after,strict=True)):
            page=Image.new("RGB",(w,h),"#182132")
            d=ImageDraw.Draw(page)
            d.text((14,8),"瀬尾凪　襟の折り目と陰影　v17 / v18",font=fonts[22],fill="white")
            for j,im in enumerate((old,new)):
                x=12+j*441
                portrait=show(im,(191,45,461,309),(394,385))
                detail=show(im,BOX,(284,163))
                page.paste(portrait,(x+25,42))
                page.paste(detail,(x+80,431))
                d.text((x+33,48),f"v{17+j}",font=fonts[18],fill="#182132")
            d.text((16,599),f"顔角度X {angles[i]:+.2f}°　 瀬尾凪 / こまいろ日和　CC BY 4.0",
                   font=fonts[15],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Comparison movie failed")


def finalize_vts(runtime):
    path=runtime/(ROOT.name+".vtube.json")
    model=previous.read(path)
    model["Name"]="瀬尾凪 全身原画v3 表情・追従 v18"
    # This model exposes no ParamBreath. Remove the mapping inherited from
    # the older VTube Studio preset rather than displaying a dead control.
    model["ParameterSettings"]=[p for p in model["ParameterSettings"] if p["OutputLive2D"]!="ParamBreath"]
    previous.write(path,model)


def main(args):
    OUT.mkdir(exist_ok=True)
    previous.ROOT=ROOT
    previous.V12=V17
    old,new,expressions=previous.package(args.work)
    finalize_vts(new)
    if args.package_only:
        previous.make_zip(new,args.work/(ROOT.name+"-VTS.zip"))
        return
    fonts=previous.fonts()
    row=previous.row
    def render(model,rows,tag):
        return previous.preview_runtime.render(model,rows,args.work,args.work,args.cubism,tag)
    fixed=[row(ParamAngleX=a) for a in ANGLES]
    pair=[dict(zip(ANGLES,render(model,fixed,f"v18-still-{i}"),strict=True))
          for i,model in enumerate((old,new))]
    before,after=pair
    source={a:im for a,im,_ in get_art() if a in KEYS}
    sheet(source,before,after,fonts)
    middle_sheet(before,after,fonts)
    measurements={str(a):get_metrics(after[a]) for a in KEYS}
    shape_delta=[a for a in ANGLES if get_metrics(before[a])!=get_metrics(after[a])]
    gaps=center_is_connected(after,198,205)
    checked=sum(1 for a in ANGLES if not np.array_equal(before[a],after[a]))
    near=[render(model,[row(ParamAngleX=a) for a in SAMPLES],f"v18-midpoint-{i}")
          for i,model in enumerate((old,new))]
    offsets={}
    for i,a in enumerate(MIDPOINTS):
        offsets[str(a)]={}
        for version,frames in zip(("v17","v18"),near,strict=True):
            values=np.array([pixels(f,INNER) for f in frames[i*9:i*9+9]],dtype="float32")
            offsets[str(a)][version]=round(float(np.abs(np.diff(values,axis=0)).mean(axis=(1,2,3)).max()),3)
    error={str(a):comparison_error(source[a],before[a],after[a]) for a in KEYS}
    result={"measurements":measurements,"angles_with_neck_measurement_changes":shape_delta,
            "collar_color_and_gradient_errors":error,"views":len(ANGLES),
            "modified_view_count":checked,"center_interruptions":gaps,
            "mid_angle_peak_rgb_change_per_0_125_degree":offsets}
    if args.quick:
        print(result)
        return

    assert not shape_delta, f"Neck measurements changed at {shape_delta}"
    returns=render(new,[row(ParamAngleX=a,**e) for e in expressions.values()
                       for a in (0,-16,0,16,0)],"v18-expression-returns")
    restored={}
    for i,style in enumerate(previous.LABELS):
        k=i*5
        restored[style]=[bool(np.array_equal(returns[k],returns[k+offset])) for offset in (2,4)]
        assert all(restored[style])

    angles=[]
    playback=[]
    for i in range(FPS*SECONDS+1):
        t=i/(FPS*SECONDS)
        a=-16*math.sin(math.tau*t) if i not in (0,FPS*SECONDS//2,FPS*SECONDS) else 0.
        angles.append(a)
        playback.append(row(ParamAngleX=a))
    samples=[render(model,playback,f"v18-video-{i}") for i,model in enumerate((old,new))]
    camera_video(*samples,angles,fonts)
    result.update(app="Cubism Core",normal_return_by_expression=restored,
                  video_frame_count=len(playback),mac_vtube_studio="not tested")
    previous.write(OUT/"v18-verification.json",result)
    previous.make_zip(new,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    options=p.add_mutually_exclusive_group()
    options.add_argument("--quick",action="store_true")
    options.add_argument("--package-only",action="store_true")
    main(p.parse_args())
