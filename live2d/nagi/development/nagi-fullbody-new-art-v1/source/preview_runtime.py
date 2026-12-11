"""Render the old and new SDK models under the same framing and voice cues."""
import argparse
import csv
import json
import math
from pathlib import Path
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from package_runtime import NAME, V17, ROOT, MOTIONS, POSE, motion

FPS = 24
RATE = 24000
SIZE = (640, 960)
NEW = ROOT/"runtime"/NAME
VOICE_ROLES = {"wave":"wave","explain":"present","bow":"thanks","shift":None}
BASE = {"ParamAngleX":0,"ParamAngleY":0,"ParamAngleZ":0,"ParamEyeLOpen":1,"ParamEyeROpen":1,
        "ParamEyeBallX":0,"ParamEyeBallY":0,"ParamBrowLY":0,"ParamBrowRY":0,
        "ParamMouthOpenY":0,"ParamMouthForm":0,"ParamBreath":.5}
V17_EXTRA = ("ParamRigBodyZ","ParamRigShoulderR","ParamRigElbowR","ParamRigWristR","ParamRigPalmTurnR",
             "ParamRigBowHead","ParamRigBowTorso","ParamRigShoulderL")


def sample(curve, t):
    data = curve["Segments"]
    x0,y0 = data[:2]
    index = 2
    while index < len(data):
        kind = int(data[index])
        if kind == 1:
            a,b,c,d,x1,y1 = data[index+1:index+7]
            index += 7
        else:
            x1,y1 = data[index+1:index+3]
            index += 3
        if t <= x1:
            u = min(1,max(0,(t-x0)/(x1-x0)))
            if kind == 1:
                # Both motion sets place the Bézier time handles at thirds.
                if max(abs(a-x0-(x1-x0)/3),abs(c-x0-2*(x1-x0)/3)) > .00001:
                    raise ValueError("Non-uniform Bézier time handles")
                return (1-u)**3*y0+3*(1-u)**2*u*b+3*(1-u)*u*u*d+u**3*y1
            if kind == 2:
                return y0 if u < 1 else y1
            if kind == 3:
                return y1 if u > 0 else y0
            return y0+u*(y1-y0)
        x0,y0 = x1,y1
    return y0


def read_voice(directory, role):
    with wave.open(str(directory/(role+".wav"))) as src:
        if (src.getframerate(),src.getnchannels(),src.getsampwidth()) != (RATE,1,2):
            raise ValueError("Expected 24 kHz mono 16 bit VOICEVOX audio")
        signal = np.frombuffer(src.readframes(src.getnframes()),dtype="<i2")
    item = next(x for x in json.loads((directory/"narration.json").read_text(encoding="utf-8")) if x["role"]==role)
    query = item["query"]
    t = query["prePhonemeLength"]
    schedule = []
    for phrase in query["accent_phrases"]:
        seq = phrase["moras"]+([phrase["pause_mora"]] if phrase["pause_mora"] else [])
        for mora in seq:
            t += (mora["consonant_length"] or 0)/query["speedScale"]
            end = t + mora["vowel_length"]/query["speedScale"]
            schedule.append((t,end,mora["vowel"]))
            t = end
    return signal,schedule


def timeline(voice):
    before,after,blocks,clips = [],[],[],[]
    for key,(title,frames) in MOTIONS.items():
        role = VOICE_ROLES[key]
        new = motion(frames)
        old = json.loads((V17/f"gesture-{role}.motion3.json").read_text()) if role else {"Meta":{"Duration":0},"Curves":[]}
        signal,schedule = read_voice(voice,role) if role else (np.zeros(0,dtype="<i2"),[])
        delay = .43
        lead = .18
        seconds = max(new["Meta"]["Duration"]+delay,old["Meta"]["Duration"]+delay,len(signal)/RATE+lead)+.35
        count = math.ceil(seconds*FPS)
        block = np.zeros(count*(RATE//FPS),dtype="<i2")
        lead_samples = round(lead*RATE)
        block[lead_samples:lead_samples+len(signal)] = signal
        blocks.append(block)
        clips.append({"start_frame":len(before),"frame_count": count,"key":key,"label":title})
        level = np.sqrt(np.mean(signal.astype(np.float32)**2)) if len(signal) else 1
        for i in range(count):
            t = i/FPS
            pulse = lambda center,width:math.exp(-.5*((t-center)/width)**2)
            face = BASE.copy()
            face["ParamAngleX"] = 3.4*math.sin(t*2.25)
            face["ParamEyeLOpen"] = 1-pulse(.77,.058)
            face["ParamEyeROpen"] = 1-pulse(.8,.058)
            face["ParamEyeBallX"] = .25*math.sin(t*2.25)
            face["ParamBreath"] = .5+.25*math.sin(t*1.5)
            ts = t-lead
            if 0 <= ts < len(signal)/RATE:
                j = round(ts*RATE)
                window = signal[max(0,j-420):min(len(signal),j+420)]
                intensity = np.sqrt(np.mean(window.astype(np.float32)**2))/max(1,level)
                for start,end,vowel in schedule:
                    if start<=ts<end:
                        opened = {"a":1,"i":.58,"u":.53,"e":.81,"o":.91,"N":.22}
                        face["ParamMouthOpenY"] = min(1,opened.get(vowel,0)*intensity)
                        face["ParamMouthForm"] = {"a":.2,"i":.36,"u":-.47,"e":.34,"o":-.5}.get(vowel,0)
                        break
            past = {**face,**dict.fromkeys(V17_EXTRA,0)}
            for curve in old["Curves"]:
                if curve["Id"] in V17_EXTRA:
                    past[curve["Id"]] = sample(curve,t-delay)
            before.append(past)
            after.append({**face,POSE:sample(new["Curves"][0],t-delay)})
    return before,after,np.concatenate(blocks),clips


def render(runtime, rows, work, renderer_cp, cubism, name):
    refs = json.loads(next(runtime.glob("*.model3.json")).read_text(encoding="utf-8"))["FileReferences"]
    csv_file = work / (name+".csv")
    with csv_file.open("w",newline="",encoding="ascii") as out:
        csv.writer(out).writerows(r.values() for r in rows)
    raw = work / (name+".rgb")
    cmd = [
        str(cubism/"jre/bin/java.exe"),
        "-Djava.library.path="+str(cubism/"dll64"),
        "-cp",str(renderer_cp)+";"+str(cubism/"lib/Live2DCubismCore.jar"),"RenderComparison",
        str(runtime/refs["Moc"]),",".join(str(runtime/a) for a in refs["Textures"]),
        str(csv_file),",".join(rows[0]),
    ]
    with raw.open("wb") as out:
        subprocess.run(cmd,stdout=out,check=True)
    if raw.stat().st_size != len(rows)*SIZE[0]*SIZE[1]*3:
        raise ValueError(f"{name}: unexpected Core output length")
    return np.memmap(raw, mode="r",dtype=np.uint8,shape=(len(rows),SIZE[1],SIZE[0],3))

def art_bounds(frame):
    # The Core renderer's solid background is RGB 244,245,248.
    y,x = np.where(np.max(abs(frame.astype(np.int16)-[244,245,248]),axis=-1)>15)
    return (x.min(),y.min(),x.max(),y.max())


def match_idle_camera(old,new):
    x0,y0,x1,y1 = art_bounds(old)
    a,b,c,d = art_bounds(new)
    scale = (d-b)/(y1-y0)
    offset_x = (a+c-scale*(x0+x1))/2
    offset_y = d-scale*y1
    return (1/scale,0,-offset_x/scale,0,1/scale,-offset_y/scale)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("work","cubism","voice","font"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    before,after,sound,clips = timeline(args.voice)
    old = render(V17,before,args.work,args.work,args.cubism,"before")
    new = render(NEW,after,args.work,args.work,args.cubism,"after")
    camera = match_idle_camera(old[0],new[0])
    audio = args.work/"comparison.wav"
    with wave.open(str(audio),"wb") as out:
        out.setparams((1,2,RATE,0,"NONE","not compressed"))
        out.writeframes(sound.tobytes())
    output = ROOT/"preview"/"v17-v1-motion-comparison.mp4"
    board = Image.new("RGB",(1280,1080),"#182133")
    draw = ImageDraw.Draw(board)
    header = ImageFont.truetype(str(args.font),30)
    caption = ImageFont.truetype(str(args.font),20)
    command = ["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
               "-s","1280x1080","-r",str(FPS),"-i","-","-i",str(audio),
               "-c:v","libx264","-crf","20","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k",
               "-movflags","+faststart","-shortest",str(output)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
        for clip in clips:
            for frame in range(clip["start_frame"],clip["start_frame"]+clip["frame_count"]):
                draw.rectangle((0,0,1280,76), fill="#182133")
                draw.text((640,16),f"瀬尾凪 | {clip['label']}",font=header,anchor="mt",fill="white")
                draw.text((320,51),"全身トラッキング v17" if clip["key"]!="shift" else "全身トラッキング v17 | 待機",font=caption,anchor="mt",fill="white")
                draw.text((960,51),"新規全身原画 v1 | 開発版",font=caption,anchor="mt",fill="white")
                previous = Image.fromarray(old[frame]).transform(
                    SIZE,Image.Transform.AFFINE,camera,Image.Resampling.BICUBIC,fillcolor=(244,245,248))
                board.paste(previous,(0,76))
                board.paste(Image.fromarray(new[frame]),(640,76))
                draw.text((640,1055),"こまいろ日和 / CC BY 4.0    •    VOICEVOX:波音リツ",font=caption,anchor="mt",fill="#e5eaf4")
                enc.stdin.write(board.tobytes())
        enc.stdin.close()
        if enc.wait() != 0:
            raise RuntimeError("ffmpeg failed")
    (ROOT/"preview"/"comparison-timeline.json").write_text(
        json.dumps({"fps":FPS,"frames":len(before),"voice_credit":"VOICEVOX:波音リツ","clips":clips},ensure_ascii=False,indent=2)+"\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
