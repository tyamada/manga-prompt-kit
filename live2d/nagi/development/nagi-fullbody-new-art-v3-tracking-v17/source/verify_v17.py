"""Compare Nagi v16/v17 with five originals, and render the full turns."""
import argparse
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw

from prepare_v17 import ROOT,V16,get_art
sys.path.insert(0,str(V16/"source"))
from compare_neck_collar_art import ANGLES,KEYS,NOTES,collar_trace,get_metrics
from verify_v16 import previous

OUT=ROOT/"preview"
BG=previous.BG
BOX=(258,171,389,251)
DETAIL=(290,178,352,227)
LABELS=previous.LABELS
FPS=15
PER=76


def crop(frame,box):
    return Image.fromarray(frame).crop(box)


def key_comparison(arts,old,new,fonts):
    w,h=253,155
    page=Image.new("RGB",(85+w*5,4*h+135),BG)
    d=ImageDraw.Draw(page)
    d.text((13,9),"瀬尾凪　5方向の原画と v16・v17 の首・襟",font=fonts[27],fill="#19263b")
    d.text((13,49),"重ね合わせの線　橙＝原画　青＝v17　　数値は原画 / v16 / v17 の順",
           font=fonts[18],fill="#19263b")
    for j,name in enumerate(("原画","v16","v17","重ね")):
        d.text((10,96+j*h),name,font=fonts[18],fill="#19263b")
    for i,a in enumerate(KEYS):
        x=85+i*w
        d.text((x+8,70),f"{a:+g}°",font=fonts[18],fill="#19263b")
        raw=[arts[a],old[a],new[a]]
        cropped=[crop(image,BOX) for image in raw]
        blend=Image.blend(cropped[0],cropped[2],.5)
        line=ImageDraw.Draw(blend)
        for image,color in ((raw[0],"#c85c24"),(raw[2],"#0878b5")):
            trace=collar_trace(image)
            for j in (1,2):
                line.line([(entry[j]-BOX[0],entry[0]-BOX[1]) for entry in trace],fill=color,width=1)
        for j,image in enumerate([*cropped,blend]):
            page.paste(image.resize((242,145),Image.Resampling.LANCZOS),(x+4,93+j*h))
        ms=[get_metrics(image) for image in raw]
        widths=" / ".join(str(m["rows"]["200"]["width"]) for m in ms)
        d.text((x+4,709),f"首幅　{widths} px",font=fonts[15],fill="#19263b")
        tips=" / ".join(str(m["collar_skin_end_y"]) for m in ms)
        d.text((x+4,731),f"V先端 y　{tips}",font=fonts[15],fill="#19263b")
    page.save(OUT/"v16-v17-five-directions-neck-collar.png",optimize=True)


def seam_comparison(old,new,fonts):
    w,h=333,184
    page=Image.new("RGB",(w*3,2*h+89),BG)
    d=ImageDraw.Draw(page)
    d.text((12,8),"瀬尾凪　途中角度の首脇と襟上",font=fonts[27],fill="#19263b")
    d.text((12,48),"各組の左がv16、右がv17。丸印は同じ位置。画面の左右で表記。",
           font=fonts[18],fill="#19263b")
    for i,(a,(px,py),caption) in enumerate(NOTES):
        x,y=i%3*w,83+i//3*h
        d.text((x+7,y+1),f"{a:+g}°　{caption}",font=fonts[15],fill="#19263b")
        for j,images in enumerate((old,new)):
            tile=crop(images[a],DETAIL).resize((155,122),Image.Resampling.NEAREST)
            marker=ImageDraw.Draw(tile)
            xx=(px-DETAIL[0])*(155/(DETAIL[2]-DETAIL[0]))
            yy=(py-DETAIL[1])*(122/(DETAIL[3]-DETAIL[1]))
            marker.ellipse((xx-11,yy-9,xx+11,yy+9),outline="#f05a4c",width=2)
            page.paste(tile,(x+7+j*161,y+26))
            d.text((x+8+j*161,y+151),f"v{16+j}",font=fonts[15],fill="#19263b")
    page.save(OUT/"v16-v17-neck-seam-details.png",optimize=True)


def make_video(before,after,angles,labels,fonts):
    w,h=914,570
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}",
         "-framerate",str(FPS),"-i","-","-c:v","libx264","-crf","19","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(OUT/"v16-v17-six-expression-turns.mp4")]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as ff:
        for i,sides in enumerate(zip(before,after,strict=True)):
            page=Image.new("RGB",(w,h),"#182132")
            d=ImageDraw.Draw(page)
            d.text((16,8),"瀬尾凪　首と襟　v16 / v17 同じ画角で左右往復",font=fonts[22],fill="white")
            for j,f in enumerate(sides):
                x=j*454+14
                tile=crop(f,(203,37,442,308)).resize((426,483),Image.Resampling.LANCZOS)
                page.paste(tile,(x,47))
                d.text((x+13,55),f"v{16+j}",font=fonts[18],fill="#182132")
            d.text((17,540),f"{labels[i]}　角度X {angles[i]:+.2f}°　瀬尾凪 / こまいろ日和　CC BY 4.0",
                   font=fonts[18],fill="white")
            ff.stdin.write(page.tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("Video export failed")


def center_is_connected(data,y0,y1):
    gaps=[]
    for angle,image in data.items():
        stem=image[y0:y1,316:329].astype("int16")
        r,g,b=stem.transpose(2,0,1)
        valid=(r>=164)&(r-g>10)&(r-b>20)
        if not np.all(valid):
            gaps.append(angle)
    return gaps


def main(args):
    OUT.mkdir(exist_ok=True)
    previous.ROOT=ROOT
    previous.V12=V16
    old,new,expr=previous.package(args.work)
    fonts=previous.fonts()
    def render(model,rows,tag):
        return previous.preview_runtime.render(model,rows,args.work,args.work,args.cubism,tag)
    row=previous.row
    sample_rows=[row(ParamAngleX=a) for a in ANGLES]
    base,test=[dict(zip(ANGLES,render(model,sample_rows,f"v17-neutral-{i}"),strict=True))
               for i,model in enumerate((old,new))]
    art={a:im for a,im,_ in get_art() if a in KEYS}
    key_comparison(art,base,test,fonts)
    seam_comparison(base,test,fonts)

    guide={}
    for a in KEYS:
        guide[str(a)]={version:get_metrics(im) for version,im in
             (("art",art[a]),("v16",base[a]),("v17",test[a]))}
    no_gap=center_is_connected(test,198,205)
    yaw_metrics={str(a):get_metrics(im) for a,im in test.items()}
    unchanged_faces=all(np.array_equal(base[a][:163],test[a][:163]) for a in ANGLES)
    if args.quick:
        print([(a,[guide[a][version]["rows"]["200"]["width"] for version in ("art","v16","v17")],
                  [guide[a][version]["collar_skin_end_y"] for version in ("art","v16","v17")]) for a in guide])
        print("Center interruptions:",no_gap,"upper face unchanged:",unchanged_faces)
        return

    poses=[(x,y,z) for x in KEYS for y,z in ((0,0),(5,12),(-5,-12))]
    tilt=render(new,[row(ParamAngleX=x,ParamAngleY=y,ParamAngleZ=z) for x,y,z in poses],"v17-tilts")
    tilt_gaps=center_is_connected(dict(zip(poses,tilt,strict=True)),198,205)
    returning=render(new,[row(ParamAngleX=a,**p) for p in expr.values()
                          for a in (0,-16,0,16,0)],"v17-returns")
    returns={}
    for i,name in enumerate(LABELS):
        start,left,right=(returning[i*5+j] for j in (0,2,4))
        returns[name]=[bool(np.array_equal(start,left)),bool(np.array_equal(start,right))]
        assert all(returns[name])

    motion=[]
    titles=[]
    angles=[]
    for label,style in zip(LABELS,expr.values(),strict=True):
        for i in range(PER):
            t=i/(PER-1)
            wave=math.sin(math.tau*t)
            angle=-16*wave if i not in (0,PER//2,PER-1) else 0.
            motion.append(row(**(style|{"ParamAngleX":angle,"ParamEyeBallX":.38*wave,
                 "ParamEyeLOpen":1-.97*math.exp(-((t-.21)/.027)**2),
                 "ParamEyeROpen":1-.97*math.exp(-((t-.73)/.027)**2),
                 "ParamMouthOpenY":.59*wave**2*math.sin(t*31)**2})))
            titles.append(label)
            angles.append(angle)
    records=[render(model,motion,f"v17-playback-{i}") for i,model in enumerate((old,new))]
    make_video(*records,angles,titles,fonts)
    owner=subprocess.check_output([str(args.cubism/"jre/bin/java.exe"),
        "-Djava.library.path="+str(args.cubism/"dll64"),"-cp",
        str(args.work)+";"+str(args.cubism/"lib/Live2DCubismCore.jar"),"VerifyTurn",
        str(new/(ROOT.name+".moc3"))],text=True)
    previous.write(OUT/"v17-verification.json",{
        "app":"Cubism Core","method":"640 x 960, visible skin color bounds. Width is right x minus left x.",
        "five_angles":guide,"intermediate_v17":yaw_metrics,"interrupted_center_neck":no_gap,
        "tilts_checked":poses,"interrupted_center_neck_tilt_poses":tilt_gaps,
        "upper_face_pixels_above_y163_equal":unchanged_faces,"expression_returns":returns,
        "draw_ownership_conditions":int(owner.strip().splitlines()[-1]),"comparison_frames":len(motion),
        "mac_vtube_studio":"not tested"})
    previous.make_zip(new,args.work/(ROOT.name+"-VTS.zip"))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("cubism",type=Path)
    p.add_argument("--quick",action="store_true")
    main(p.parse_args())
