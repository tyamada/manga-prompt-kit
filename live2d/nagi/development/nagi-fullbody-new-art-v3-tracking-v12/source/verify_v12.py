"""Package and verify v12 with original-plate, isolated-part and motion renders."""
import argparse
import math
import os
from pathlib import Path
import subprocess
import sys
import wave
from shutil import copyfile

import numpy as np
from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
V11=ROOT.with_name(ROOT.name.removesuffix("12")+"11")
V10=ROOT.with_name(ROOT.name.removesuffix("12")+"10")
sys.path.insert(0,str(V10/"source"))
from verify_v10 import presets
from register_expression_art import ANGLES, STEMS, EXPRESSIONS, CAPTIONS, BOX, BG, CREDIT, label, tracking
from compare_expression_originals import tile

OUT=ROOT/"preview"
FPS=30
RATE=24000
ALL_ANGLES=tuple(range(-16,17,4))


def package(work):
    old=V11/"runtime"
    target=ROOT/"runtime"
    meta=tracking.read(old/(V11.name+".model3.json"))
    refs=meta["FileReferences"]
    refs["Moc"]=ROOT.name+".moc3"
    textures=sorted(work.glob("texture_*.png"),key=lambda p:int(p.stem.rsplit("_",1)[1]))
    refs["Textures"]=[p.name for p in textures]
    target.mkdir(exist_ok=True)
    for f in [work/refs["Moc"],*textures]:
        copyfile(f,target/f.name)
    for group in refs["Motions"].values():
        for item in group:
            path=item["File"]
            (target/path).parent.mkdir(exist_ok=True)
            copyfile(old/path,target/path)
    updates={"Think":{"ParamEyeBallY":-.55,"ParamBrowLY":-.38,"ParamBrowRY":.56},
             "Relieved":{"ParamMouthSmile":.77}}
    for item in refs["Expressions"]:
        path=item["File"]
        exp=tracking.read(old/path)
        for parameter in exp["Parameters"]:
            parameter["Value"]=updates.get(Path(path).name.split(".")[0],{}).get(
                parameter["Id"],parameter["Value"])
        tracking.dump(target/path,exp)
    tracking.dump(target/(ROOT.name+".model3.json"),meta)
    return old,target


def art_plate(i,j):
    return Image.open(ROOT/"art"/f"{STEMS[i]}-{EXPRESSIONS[j]}.png").convert("RGB")


def resized(image,width):
    return image.resize((width,round(width*image.height/image.width)),Image.Resampling.LANCZOS)


def direction_sheet(previous,current):
    sheet=Image.new("RGB",(1420,1063),BG)
    draw=ImageDraw.Draw(sheet)
    label(draw,14,8,"瀬尾凪　襟・リボン基準の5方向　原画・v11・v12",28)
    label(draw,14,43,"通常顔。同じ画角で比較し、最下段で原画とv12を重ね合わせ。",17)
    for y,caption in ((87,"原画"),(323,"試作v11"),(559,"試作v12"),(795,"重ね合わせ")):
        label(draw,12,y+4,caption,16)
    for i,angle in enumerate(ANGLES):
        x=111+i*259
        label(draw,x+96,65,f"{angle:+d}°",17)
        ref=art_plate(i,0)
        b=Image.fromarray(previous[i]).crop(BOX)
        a=Image.fromarray(current[i]).crop(BOX)
        overlay=Image.blend(ref,a,.50)
        for y,im in ((87,ref),(323,b),(559,a),(795,overlay)):
            sheet.paste(resized(im,230),(x,y))
    label(draw,14,1033,CREDIT,14)
    sheet.save(OUT/"v12-five-directions-overlay.png",optimize=True)


def expression_sheet(current):
    box=(239,66,408,208)
    relative=tuple(v-BOX[i%2] for i,v in enumerate(box))
    sheet=Image.new("RGB",(1660,784),BG)
    draw=ImageDraw.Draw(sheet)
    label(draw,15,8,"瀬尾凪　5方向・4表情の原画と試作v12",29)
    label(draw,15,45,"各列の左が顔向き原画と正面表情原画を合わせた作画資料、右がCubism Coreの描画。",17)
    for i,angle in enumerate(ANGLES):
        label(draw,149+i*325,75,f"{angle:+d}°",18)
    for j,caption in enumerate(CAPTIONS):
        y=109+j*160
        label(draw,12,y,caption,17)
        for i,angle in enumerate(ANGLES):
            x=14+i*325
            ref=art_plate(i,j).crop(relative)
            model=Image.fromarray(current[j*len(ANGLES)+i]).crop(box)
            sheet.paste(resized(ref,155),(x,y+22))
            sheet.paste(resized(model,155),(x+159,y+22))
    label(draw,15,756,CREDIT,14)
    sheet.save(OUT/"v12-expression-references.png",optimize=True)


def expression_overlays(current):
    box=(234,65,411,209)
    relative=tuple(v-BOX[i%2] for i,v in enumerate(box))
    page=Image.new("RGB",(1260,924),BG)
    draw=ImageDraw.Draw(page)
    label(draw,14,8,"瀬尾凪　5方向・4表情の重ね合わせ",28)
    label(draw,14,46,"原画と試作v12を同じ画角で半分ずつ表示",17)
    for i,angle in enumerate(ANGLES):
        label(draw,141+i*228,74,f"{angle:+d}°",17)
    for j,caption in enumerate(CAPTIONS):
        y=105+j*197
        label(draw,13,y+4,caption,15)
        for i in range(len(ANGLES)):
            ref=art_plate(i,j).crop(relative)
            model=Image.fromarray(current[j*len(ANGLES)+i]).crop(box)
            page.paste(resized(Image.blend(ref,model,.5),216),(113+i*228,y))
    label(draw,14,892,CREDIT,14)
    page.save(OUT/"v12-expression-overlays.png",optimize=True)


def midpoint_sheet(frames):
    page=Image.new("RGB",(1140,920),BG)
    draw=ImageDraw.Draw(page)
    label(draw,14,8,"瀬尾凪　中間4方向の表情と開閉",28)
    labels=("少し考える・視線","驚き・片目閉じ","微笑み・開口","両目閉じ・開口")
    box=(231,61,416,214)
    for i,angle in enumerate((-12,-4,4,12)):
        label(draw,180+i*251,67,f"{angle:+d}°",18)
    for j,caption in enumerate(labels):
        y=99+j*195
        label(draw,15,y,caption,14)
        for i in range(4):
            page.paste(tile(Image.fromarray(frames[j*4+i]),box,237),(132+i*251,y))
    label(draw,15,897,CREDIT,14)
    page.save(OUT/"v12-midpoint-checks.png",optimize=True)


def parts_sheet():
    groups=(("右目","LashR","EyeLowerR","BlinkR","ScleraR","IrisR"),
            ("左目","LashL","EyeLowerL","BlinkL","ScleraL","IrisL"),
            ("口","Lip","SpeechUpperLip","SpeechInterior","SpeechTongue","SpeechLowerLip"))
    captions=("上まぶた","下まぶた","閉じ線","白目","虹彩")
    mouth=("閉じ口","上唇","口内","舌","下唇")
    sheet=Image.new("RGB",(1000,533),(228,225,222))
    draw=ImageDraw.Draw(sheet)
    label(draw,14,9,"瀬尾凪　開閉用の分割パーツ",28)
    for i,(title,*names) in enumerate(groups):
        y=66+i*141
        label(draw,13,y+42,title,20)
        for j,name in enumerate(names):
            x=94+j*178
            caption=(mouth if i==2 else captions)[j]
            label(draw,x,y,caption,17)
            im=Image.open(ROOT/"parts"/(name+".png")).convert("RGBA")
            z=min(163/im.width,83/im.height)
            im=im.resize((round(im.width*z),round(im.height*z)),Image.Resampling.LANCZOS)
            sheet.paste(im,(x+(163-im.width)//2,y+34+(83-im.height)//2),im)
    label(draw,15,505,CREDIT,14)
    sheet.save(OUT/"v12-blink-mouth-parts.png",optimize=True)


def demo(art_presets,voice_dir):
    fps=FPS
    # A fixed camera shot first checks geometry, then the same voice and tracking
    # inputs are applied to both models, followed by the three expression presets.
    starts=(0,132,276,432)
    signal,schedule=(None,[])
    if voice_dir:
        sys.path.insert(0,str(ROOT.with_name("nagi-fullbody-new-art-v1")/"source"))
        from preview_runtime import read_voice
        signal,schedule=read_voice(voice_dir,"face")
    peaks={"a":.84,"i":.47,"u":.43,"e":.66,"o":.73,"N":.10}
    forms={"a":.20,"i":.46,"u":-.38,"e":.31,"o":-.48,"N":0}
    rows=[]
    for i in range(starts[-1]):
        sliders={}
        if i<starts[1]:
            t=i/(starts[1]-1)
            yaw=-16*math.sin(2*math.pi*t)
            caption="通常顔　正面から左右へ"
        elif i<starts[2]:
            j=i-starts[1]
            t=j/(starts[2]-starts[1]-1)
            yaw=15.4*math.sin(2*math.pi*t)
            eyel=min(1,abs(j-30)/5,abs(j-104)/5)
            eyer=min(1,abs(j-60)/5,abs(j-104)/5)
            mouth,form=0.,0.
            if signal is not None:
                at=j/fps-.26
                for a,b,v in schedule:
                    if a<=at<b:
                        u=(at-a)/(b-a)
                        # Uppercase vowel in the VOICEVOX timing is devoiced.
                        gain=.12 if v.isupper() and v!="N" else 1.
                        mouth=peaks.get(v.lower() if v!="N" else v,0)*gain*min(1,3.1*u,3.5*(1-u))
                        form=forms.get(v.lower(),0.)
                        break
            else:
                mouth=.75*abs(math.sin(8*math.pi*t))
                form=.40*math.sin(6*math.pi*t)
            half_smile=min(1,t*5,(1-t)*5)
            sliders={key:half_smile*value for key,value in art_presets[3].items()}
            sliders.update(ParamEyeLOpen=eyel,ParamEyeROpen=eyer,ParamEyeBallX=.54*math.sin(4*math.pi*t),
                           ParamEyeBallY=.33*math.sin(2*math.pi*t),ParamMouthOpenY=mouth,ParamMouthForm=form)
            caption="左右独立のまばたき・視線・口パク"
        else:
            j=i-starts[2]
            band=j//52
            u=(j%52)/51
            amp=min(1,u*4,(1-u)*4)
            weight=amp*amp*(3-2*amp)
            yaw=13*math.sin(2*math.pi*u)*weight
            sliders={key:weight*value for key,value in art_presets[1+band].items()}
            caption=CAPTIONS[1+band]+"　表情の入りと戻り"
        rows.append((tracking.row(ParamAngleX=yaw,**sliders),caption))
    if signal is None:
        return rows,None
    track=np.zeros(len(rows)*(RATE//FPS),dtype=np.int16)
    start=round((starts[1]/fps+.26)*RATE)
    track[start:start+len(signal)]=signal
    return rows,track


def movie(old,new,rows,audio,work):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1100x620","-framerate","30","-i","-"]
    if audio is not None:
        sound=work/"v12-comparison.wav"
        with wave.open(str(sound),"wb") as f:
            f.setparams((1,2,RATE,0,"NONE","not compressed"))
            f.writeframes(audio.astype("<i2").tobytes())
        command.extend(["-i",str(sound),"-c:a","aac","-b:a","128k"])
    command.extend(["-c:v","libx264","-crf","17","-pix_fmt","yuv420p","-movflags","+faststart",
                    str(OUT/"v11-v12-expression-turn.mp4")])
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for b,a,(inputs,title) in zip(old,new,rows,strict=True):
            page=Image.new("RGB",(1100,620),BG)
            draw=ImageDraw.Draw(page)
            label(draw,15,10,title,24)
            label(draw,893,16,f"角度X {inputs['ParamAngleX']:+.1f}°",17)
            for x,name,frame in ((19,"試作v11",b),(565,"試作v12",a)):
                label(draw,x,50,name,21)
                page.paste(tile(Image.fromarray(frame),(201,42,444,289),495),(x,83))
            label(draw,15,600,CREDIT+("  /  VOICEVOX:波音リツ" if audio is not None else ""),14)
            encoder.stdin.write(page.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError("Could not encode the comparison")


def coverage(samples,box):
    x0,y0,x1,y1=box
    return [int(np.any(f[y0:y1,x0:x1]!=(244,245,248),axis=2).sum()) for f in samples]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--voice",type=Path)
    parser.add_argument("--quick",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    OUT.mkdir(exist_ok=True)
    before,after=package(work)
    old_presets,new_presets=map(presets,(before,after))

    def render(runtime,rows,key,layer=None):
        previous=os.environ.get("JAVA_TOOL_OPTIONS")
        if layer:
            os.environ["JAVA_TOOL_OPTIONS"]=f"{previous or ''} -Dlayer={layer}".strip()
        try:
            return tracking.render(runtime,rows,work,work,args.cubism,key)
        finally:
            if previous is None:
                os.environ.pop("JAVA_TOOL_OPTIONS",None)
            else:
                os.environ["JAVA_TOOL_OPTIONS"]=previous

    direction=render(before,[tracking.row(ParamAngleX=x) for x in ANGLES],"v12-five-v11")
    plates=render(after,[tracking.row(ParamAngleX=x,**e) for e in new_presets for x in ANGLES],"v12-art-plate")
    direction_sheet(direction,plates)
    expression_sheet(plates)
    expression_overlays(plates)
    parts_sheet()
    if args.quick:
        return

    midposes=[
        tracking.row(ParamAngleX=x,**(new_presets[1]|{"ParamEyeBallX":.45}))
        for x in (-12,-4,4,12)
    ]+[
        tracking.row(ParamAngleX=x,**(new_presets[2]|{"ParamEyeROpen":0,"ParamEyeBallX":-.45}))
        for x in (-12,-4,4,12)
    ]+[
        tracking.row(ParamAngleX=x,**(new_presets[3]|{"ParamEyeLOpen":.5,"ParamMouthOpenY":.57}))
        for x in (-12,-4,4,12)
    ]+[
        tracking.row(ParamAngleX=x,ParamEyeROpen=0,ParamEyeLOpen=0,ParamMouthOpenY=.85)
        for x in (-12,-4,4,12)
    ]
    midpoint_sheet(render(after,midposes,"v12-midpoint-combinations"))
    eyes={}
    for side in ("R","L"):
        key=f"ParamEye{side}Open"
        inputs=[tracking.row(ParamAngleX=x,ParamEyeBallX=.58,ParamEyeBallY=-.4,**{key:opn})
                for x in ALL_ANGLES for opn in (0,.5,1)]
        frames=render(after,inputs,f"v12-eyes-{side}",f"(Sclera|Iris){side}")
        counts=np.array(coverage(frames,(245,114,400,160))).reshape(-1,3)
        if not np.all((counts[:,0]==0)&(counts[:,1]>0)&(counts[:,2]>counts[:,1])):
            raise RuntimeError(f"Eye closure or aperture failed on side {side}")
        eyes[side]=counts.tolist()
    mouth_rows=[tracking.row(ParamAngleX=x,ParamMouthOpenY=o)
                for x in ALL_ANGLES for o in (0,.18,.42,1)]
    interior=render(after,mouth_rows,"v12-interior","SpeechInterior")
    with_tongue=render(after,mouth_rows,"v12-tongue","SpeechInterior|SpeechTongue")
    separated=render(after,mouth_rows,"v12-mouth-lips","SpeechUpperLip|SpeechLowerLip|SpeechInterior|SpeechTongue")
    mouth_counts=np.array(coverage(separated,(248,151,386,202))).reshape(-1,4)
    tongue_changed=np.array([int(np.any(b[151:202,248:386]!=a[151:202,248:386],axis=2).sum())
                              for b,a in zip(interior,with_tongue,strict=True)]).reshape(-1,4)
    if not np.all(mouth_counts[:,0]==0) or not np.all(np.diff(mouth_counts,axis=1)>0):
        raise RuntimeError("The speaking mouth does not close or expand correctly")
    if not np.all(tongue_changed[:,-1]>0):
        raise RuntimeError("Could not observe the clipped tongue at maximum opening")

    old_trace,_=demo(old_presets,args.voice)
    new_trace,audio=demo(new_presets,args.voice)
    movie(render(before,[row for row,_ in old_trace],"v12-film-v11"),
          render(after,[row for row,_ in new_trace],"v12-film-v12"),new_trace,audio,work)
    tracking.dump(OUT/"v12-verification.json",{"angles":list(ALL_ANGLES),
          "eyes_closed_half_open":eyes,"mouth_closed_018_042_full":mouth_counts.tolist(),
          "separate_tongue_visible_pixels_changed":tongue_changed.tolist(),
          "comparison_frames":len(new_trace),"voice": "VOICEVOX:波音リツ" if audio is not None else None,
          "same_head_blink_and_speech_timeline": True, "same_external_gaze_in_voiced_segment": True})


if __name__=="__main__":
    main()
