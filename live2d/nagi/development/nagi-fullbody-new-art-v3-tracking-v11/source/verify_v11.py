"""Verify the v11 rig against the original art and the v10 baseline."""
import argparse
from pathlib import Path
from shutil import copyfile
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
V10=ROOT.with_name(ROOT.name.removesuffix("11")+"10")
sys.path.insert(0,str(V10/"source"))
from verify_v10 import BG, CREDIT, ART_KEYS, audit, label, tile, tracking, presets, sweep
from compare_face_and_uniform import (
    HEAD_AND_SHOULDERS, UNIFORM, FACE, LANDMARKS, FEATURES, SHOULDERS, neck_at_y200, ribbon_bounds,
)

OUT=ROOT/"preview"


def package(work):
    target=ROOT/"runtime"
    old=V10/"runtime"
    data=tracking.read(old/(V10.name+".model3.json"))
    refs=data["FileReferences"]
    refs["Moc"]=ROOT.name+".moc3"
    textures=sorted(work.glob("texture_*.png"),key=lambda f:int(f.stem.split("_")[1]))
    refs["Textures"]=[f.name for f in textures]
    target.mkdir(exist_ok=True)
    for path in (work/refs["Moc"],*textures):
        copyfile(path,target/path.name)
    files=[e["File"] for e in refs["Expressions"]]
    files.extend(e["File"] for group in refs["Motions"].values() for e in group)
    for file in files:
        (target/file).parent.mkdir(exist_ok=True)
        copyfile(old/file,target/file)
    tracking.dump(target/(ROOT.name+".model3.json"),data)
    return target


def sheet(art, before, after):
    page=Image.new("RGB",(1375,1162),BG)
    draw=ImageDraw.Draw(page)
    label(draw,15,8,"瀬尾凪　原画v2と試作v10・v11の5方向",27)
    label(draw,15,44,"原画との重ね合わせは試作v11。全段を同じ画角で比較。",17)
    for y,name in ((93,"原画v2"),(350,"試作v10"),(607,"試作v11"),(864,"重ね合わせ")):
        label(draw,12,y+4,name,16)
    for i,(a,b,c,angle) in enumerate(zip(art,before,after,ART_KEYS,strict=True)):
        x=111+i*250
        label(draw,x+83,68,f"{angle:+d}°",18)
        for y,im in ((93,a),(350,b),(607,c),(864,Image.blend(a,c,.5))):
            page.paste(tile(im,HEAD_AND_SHOULDERS,237),(x,y))
    label(draw,15,1133,CREDIT,14)
    page.save(OUT/"v10-v11-face-uniform-five-angles.png",optimize=True)


def detail(art,before,after):
    page=Image.new("RGB",(1415,942),BG)
    draw=ImageDraw.Draw(page)
    label(draw,15,8,"瀬尾凪　顔と衣装の拡大比較",28)
    label(draw,15,48,"目・鼻・口",17)
    label(draw,15,495,"首・襟・肩・リボン",17)
    for y,name in ((91,"原画v2"),(207,"試作v10"),(323,"試作v11"),
                   (530,"原画v2"),(657,"試作v10"),(784,"試作v11")):
        label(draw,12,y+4,name,16)
    for i,(a,b,c,angle) in enumerate(zip(art,before,after,ART_KEYS,strict=True)):
        x=110+i*260
        label(draw,x+96,68,f"{angle:+d}°",16)
        for y,im,box in ((91,a,FACE),(207,b,FACE),(323,c,FACE),
                         (530,a,UNIFORM),(657,b,UNIFORM),(784,c,UNIFORM)):
            page.paste(tile(im,box,250),(x,y))
    label(draw,15,910,CREDIT,14)
    page.save(OUT/"v10-v11-face-uniform-details.png",optimize=True)


def shoulder_edges(image):
    line=np.asarray(image)[235].astype(int)
    background=np.array([244,245,248])
    left=np.flatnonzero(np.max(np.abs(line[211:257]-background),axis=1)>24)
    right=np.flatnonzero(np.max(np.abs(line[381:435]-background),axis=1)>24)
    return (int(left[0]+211),int(right[-1]+381))


def report(art, before, after):
    directions=[]
    for a,b,c,angle in zip(art,before,after,ART_KEYS,strict=True):
        neck=[neck_at_y200(im) for im in (a,b,c)]
        centers=[sum(edges)/2 for edges in neck]
        widths=[ribbon_bounds(im) for im in (a,b,c)]
        shoulders=np.array([SHOULDERS[angle][0],shoulder_edges(b),shoulder_edges(c)])
        directions.append({"angle_x":angle, "neck_center_x":dict(zip(("art","v10","v11"),centers)),
             "neck_center_delta_vs_art_px":{"v10":centers[1]-centers[0],"v11":centers[2]-centers[0]},
             "shoulder_width_y235_px":dict(zip(("art","v10","v11"),(shoulders[:,1]-shoulders[:,0]).tolist())),
             "ribbon_bbox_common_crop":dict(zip(("art","v10","v11"),widths)),
             "v10_measured_art_and_model_points":dict(zip(FEATURES,zip(*LANDMARKS[angle]))),
             "head_pixels_changed_above_eye":int(np.any(np.asarray(b)[45:125] != np.asarray(c)[45:125],axis=2).sum())})
    tracking.dump(OUT/"v11-measurements.json",directions)


def movie(before,after,trace):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1100x628","-framerate","30","-i","-","-c:v","libx264","-crf","17",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"v10-v11-uniform-comparison.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for b,a,(inputs,text) in zip(before,after,trace,strict=True):
            page=Image.new("RGB",(1100,628),BG)
            draw=ImageDraw.Draw(page)
            label(draw,15,11,text,24)
            label(draw,887,17,f"角度X {inputs['ParamAngleX']:+.1f}°",18)
            for x,name,frame in ((20,"試作v10",b),(566,"試作v11",a)):
                label(draw,x,50,name,21)
                page.paste(tile(Image.fromarray(frame),(196,39,451,315),488),(x,81))
            label(draw,15,603,CREDIT,14)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    OUT.mkdir(exist_ok=True)
    runtime=package(work)

    def render(folder, rows, key):
        return tracking.render(folder,rows,work,work,args.cubism,key)

    rows=[tracking.row(ParamAngleX=x) for x in ART_KEYS]
    old=render(V10/"runtime",rows,"v11-uniform-v10")
    new=render(runtime,rows,"v11-uniform-v11")
    art=[audit.aligned_reference(stem) for stem in audit.STEMS]
    before,after=([Image.fromarray(frame) for frame in group] for group in (old,new))
    sheet(art,before,after)
    detail(art,before,after)
    report(art,before,after)

    if not args.quick:
        trace=sweep(presets(runtime))
        rows=[row for row,_ in trace]
        movie(render(V10/"runtime",rows,"v11-video-v10"),render(runtime,rows,"v11-video-v11"),trace)
        test=[tracking.row(ParamAngleX=x,ParamEyeLOpen=o,ParamEyeROpen=o,ParamEyeBallX=.55,
                           ParamMouthOpenY=.5) for x in range(-16,17,4) for o in (0,.5,1)]
        previous=os.environ.get("JAVA_TOOL_OPTIONS")
        os.environ["JAVA_TOOL_OPTIONS"]=f"{previous or ''} -Dlayer=(Sclera|Iris).*".strip()
        try:
            eyes=render(runtime,test,"v11-eyes-only")
        finally:
            if previous is None:
                os.environ.pop("JAVA_TOOL_OPTIONS",None)
            else:
                os.environ["JAVA_TOOL_OPTIONS"]=previous
        areas=np.array([np.any(frame!=(244,245,248),axis=2).sum() for frame in eyes]).reshape(-1,3)
        if not np.all((areas[:,0]==0) & (areas[:,1]>0) & (areas[:,2]>areas[:,1])):
            raise RuntimeError("Eye clipping or opacity did not pass")
        tracking.dump(OUT/"v11-eye-masking.json",{"angles":list(range(-16,17,4)),
            "isolated_eye_pixels_closed_half_open":areas.tolist()})


if __name__=="__main__":
    main()
