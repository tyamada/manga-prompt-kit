"""Check foot contact and compare both weight-shift runtimes."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
AUDIT=ROOT.with_name("nagi-fullbody-new-art-v3-shift-comparison")
sys.path.insert(0,str(AUDIT))
from audit_shift import BG, FILES, MODEL, NAMES, art_frame, display_label, render, sample, stats

FPS=60
PRIOR_KEYS=(0,.50,.94,1.76,2.26)
NEW_KEYS=(0,30,56,106,136)
DETAILS=(19,44,89,119,169)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def package(work):
    runtime=ROOT/"runtime"
    runtime.mkdir(exist_ok=True)
    atlases=sorted(work.glob("texture_*.png"),key=lambda item:int(item.stem.split("_")[-1]))
    if not atlases:
        raise ValueError("No texture atlases in the export")
    for file in (*atlases,work/(ROOT.name+".moc3"),work/"shift.motion3.json"):
        shutil.copyfile(file,runtime/file.name)
    refs={"Moc":ROOT.name+".moc3","Textures":[file.name for file in atlases],
          "Motions":{"Shift":[{"File":"shift.motion3.json","FadeInTime":0,"FadeOutTime":0}]}}
    model={"Version":3,"FileReferences":refs,"Groups":[],"HitAreas":[]}
    (runtime/(ROOT.name+".model3.json")).write_text(
        json.dumps(model,indent=2)+"\n",encoding="utf-8")
    return runtime


def video(out,old,new,times):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
             "-pix_fmt","rgb24","-video_size","1440x800","-framerate",str(FPS),"-i","-",
             "-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
             str(out/"shift-before-after.mp4")]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
        for a,b,t in zip(old,new,times):
            canvas=Image.new("RGB",(1440,800),BG)
            draw=ImageDraw.Draw(canvas)
            display_label(draw,18,5,f"瀬尾凪「左右の重心移動」　{t:.3f}秒",22)
            for j,(title,item) in enumerate((("修正前　新規全身モデルv1",a),
                                            ("修正後　原画v3・重心移動試作",b))):
                x=j*720
                display_label(draw,x+16,35,title,18)
                image=Image.fromarray(item)
                full=image.crop((85,0,555,960)).resize((347,708),Image.Resampling.LANCZOS)
                zoom=image.crop((165,345,480,675)).resize((335,351),Image.Resampling.LANCZOS)
                canvas.paste(full,(x+15,61))
                canvas.paste(zoom,(x+367,205))
            draw.line((719,35,719,766),fill=(184,190,204),width=2)
            display_label(draw,16,775,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
            enc.stdin.write(canvas.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("FFmpeg failed")


def key_sheet(out,old,new,art,rows):
    canvas=Image.new("RGB",(1300,1050),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,14,5,"裾・脚と靴の位置　上段＝修正前　中段＝原画v3　下段＝修正後",23)
    for i,(current,updated,source) in enumerate(zip(old,new,art)):
        x=i*260
        display_label(draw,x+12,41,NAMES[i],18)
        for j,(image,key) in enumerate(((Image.fromarray(current),"v1"),(source,"art"),
                                       (Image.fromarray(updated),"revised"))):
            y=68+j*322
            tile=image.crop((178,350,464,936)).resize((151,309),Image.Resampling.LANCZOS)
            canvas.paste(tile,(x+38,y))
            hem_y=rows[i][key]["hem_y"]
            guide=y+round((hem_y-350)*309/586)
            draw.line((x+53,guide,x+181,guide),fill=(193,81,37),width=1)
            display_label(draw,x+188,guide-10,f"裾 {hem_y}",13)
    canvas.save(out/"shift-hem-and-feet.png")


def details(out,old,new):
    canvas=Image.new("RGB",(1500,655),BG)
    draw=ImageDraw.Draw(canvas)
    display_label(draw,15,5,"袖口・手とスカートのひだ　上段＝修正前　下段＝修正後",23)
    for j,frame in enumerate(DETAILS):
        x=j*300
        display_label(draw,x+12,36,f"{frame/FPS:.3f}秒",17)
        for k,sequence in enumerate((old,new)):
            image=Image.fromarray(sequence[frame]).crop((172,348,468,660))
            canvas.paste(image.resize((277,292),Image.Resampling.LANCZOS),(x+10,59+298*k))
    canvas.save(out/"shift-hands-and-pleats.png")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    runtime=package(work)
    prior_runtime=MODEL/"runtime"/MODEL.name
    before_motion=read(prior_runtime/"shift.motion3.json")
    after_motion=read(runtime/"shift.motion3.json")
    manifest=read(work/"frames.json")
    duration=after_motion["Meta"]["Duration"]
    times=[i/FPS for i in range(round(duration*FPS)+1)]
    indices=[int(sample(after_motion["Curves"][0],t)) for t in times]
    if indices != [manifest["frames"][i//2] for i in range(len(times))]:
        raise ValueError("The shipped motion differs from the authored exposure sheet")
    with (work/"shift-selector.txt").open("w",encoding="ascii") as out:
        out.writelines(f"{v}\n" for v in indices)
    cubism=args.cubism
    core=cubism/"lib/Live2DCubismCore.jar"
    result=subprocess.check_output([str(cubism/"jre/bin/java.exe"),
           f"-Djava.library.path={cubism/'dll64'}","-cp",f"{work};{core}","VerifyShift",
           str(runtime/(ROOT.name+".moc3")),str(work/"shift-selector.txt")],text=True)
    previous=[sample(before_motion["Curves"][0],t) for t in times+list(PRIOR_KEYS)]
    old=render(prior_runtime,[{"ParamNagiArtPose":v} for v in previous],work,work,cubism,"shift-before")
    new=render(runtime,[{"ParamNagiShiftFrame":v} for v in indices],work,work,cubism,"shift-after")
    n=len(times)
    art=[art_frame(name) for name in FILES]
    new_keys=[new[i] for i in NEW_KEYS]
    key_rows=[]
    crop=manifest["crop"]
    art_root=ROOT.with_name("nagi-fullbody-new-art-v3")/"art"
    for name,source,i,prior,updated in zip(FILES,art,NEW_KEYS,old[n:],new_keys):
        row={"pose":name,"time_seconds":times[i],"v1":stats(prior),"art":stats(source),"revised":stats(updated)}
        with Image.open(art_root/(name+".png")) as ref:
            ref=np.asarray(ref.convert("RGBA").crop(crop))
        with Image.open(work/f"Shift{indices[i]:03d}.png") as cel:
            if not np.array_equal(ref,np.asarray(cel.convert("RGBA"))):
                raise ValueError(f"Key artwork diverges from v3: {name}")
        if abs(row["art"]["hem_y"]-row["revised"]["hem_y"])>1:
            raise ValueError(f"Hem height differs from the approved key art: {name}")
        if abs(row["art"]["hem_center_x"]-row["revised"]["hem_center_x"])>1:
            raise ValueError(f"Hem center differs from the approved key art: {name}")
        key_rows.append(row)
    frame_stats=[stats(frame) for frame in new]
    soles=np.asarray([row["shoes_xy"] for row in frame_stats])
    if np.ptp(soles[:,:,1])>1 or (np.ptp(soles[:,:,0],axis=0)>1).any():
        raise ValueError("A planted shoe moves too far on the floor")
    if not all(np.array_equal(new[0],frame) for frame in new[186:]):
        raise ValueError("The revised motion does not restore the opening pose at 3.10 s")
    hem=[m["hem_y"] for m in frame_stats]
    if max(hem)-min(hem)>2:
        raise ValueError("Hem height wobbles between drawings")
    report={"core_samples_at_60fps":int(result.strip().splitlines()[-1]),
            "timeline_duration":duration,"one_opaque_cel_per_core_sample":True,
            "key_art_matches_v3_before_rendering":True,"hem_y_range":[min(hem),max(hem)],
            "shoe_min_xy":soles.min(axis=0).tolist(),"shoe_max_xy":soles.max(axis=0).tolist(),
            "idle_matches_from_3_10":True,"keys":key_rows,
            "frames":[{"time":t,"cel":v,**m} for t,v,m in zip(times,indices,frame_stats)]}
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    (out/"shift-verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    key_sheet(out,old[n:],new_keys,art,key_rows)
    details(out,old,new)
    video(out,old[:n],new,times)
    for suffix in (".cmo3",".can3"):
        shutil.copyfile(work/(ROOT.name+suffix),ROOT/(ROOT.name+suffix))


if __name__=="__main__":
    main()
