"""Render the v24 introduction with the adopted voice and unchanged motion curves."""
from functools import lru_cache
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import subprocess
import argparse

import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
# https://github.com/tyamada/koyomi-live2d/blob/79a12364f3b2d14fdf6253e7085890a4f116deb3/verification/v38-adoption.json
revision = "79a12364f3b2d14fdf6253e7085890a4f116deb3"
expected_record = "724b9cafb93c76222f6d1e56c83917313683f10d15060b18addfce034f1a49bb"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("voice", type=Path)
parser.add_argument("output", type=Path)
parser.add_argument("--adoption", type=Path, help="Pinned v38-adoption.json from koyomi-live2d")
args = parser.parse_args()
voice, output = args.voice, args.output
if args.adoption is not None:
    record = args.adoption.read_bytes()
else:
    repo = root.parents[4] / "koyomi-live2d"
    try:
        record = subprocess.check_output([
            "git", "-C", str(repo), "show", revision + ":verification/v38-adoption.json"
        ])
    except (FileNotFoundError, subprocess.CalledProcessError):
        parser.error("Fetch the pinned koyomi-live2d revision or pass --adoption FILE")
if sha256(record).hexdigest() != expected_record:
    parser.error("Unexpected v38-adoption.json SHA-256")
approval = json.loads(record)
if sha256(voice.read_bytes()).hexdigest() != approval["wave_sha256"]:
    parser.error("Voice file does not match adopted voice I")
output.mkdir(parents=True, exist_ok=True)
runtime = root / "runtime/koyomi-art-revision-v24"
adapter = root.parent / "art-revision-v1/source/check_core.py"
spec = spec_from_file_location("core", adapter)
core = module_from_spec(spec)
source = adapter.read_text().replace('size,(250,244,238)', 'size,(0,0,0,0)')
source = source.replace('return frame.convert("RGB")','return frame')
exec(compile(source, str(adapter), "exec"), core.__dict__)
model = core.Model(runtime)

size = (1280,720)
fps = 60
duration = 15.7
sections = [
    (0, "introduction", "自己紹介"),
    (9.65, "gesture-present", "手のひら返し"),
    (12.65, "gesture-thanks", "おじぎ"),
]
captions = [
    (.10, .91, "こんにちは！"),
    (1.12, 2.29, "小坂こよみです。"),
    (2.43, 5.66, "今日は、まばたきと口の動きを練習するよ。"),
    (5.91, 6.90, "準備はいい？"),
    (7.02, 9.00, "それじゃあ、いってみよう！"),
]


def motion(name):
    path = runtime / "motions" / (name + ".motion3.json")
    doc = json.loads(path.read_text())
    return doc["Meta"]["Duration"], {curve["Id"]:core.curve(curve["Segments"])
                                     for curve in doc["Curves"] if curve["Target"] == "Parameter"}


timeline = [(start, name, label, *motion(name)) for start,name,label in sections]


def pose(t):
    for start, name, label, length, curves in reversed(timeline):
        if t >= start:
            values = {key:curve(min(t-start,length)) for key,curve in curves.items()}
            return name,label,values
    raise ValueError(t)


@lru_cache
def font(px, weight=5):
    return ImageFont.truetype(f"/System/Library/Fonts/ヒラギノ角ゴシック W{weight}.ttc",px)


ink = "#42272e"
muted = "#75494b"
accent = "#a04053"
base = Image.new("RGB", size, "#fff8f1")
d = ImageDraw.Draw(base)
d.text((55,38), "小坂こよみ", font=font(55,8), fill=ink, anchor="lt")
d.text((57,116), "『ためし部』の発案係", font=font(23,5), fill=muted, anchor="ls")
d.text((1225,56), "Live2D 全身原画修正版 v24", font=font(23,6), fill=ink, anchor="rs")
d.text((1225,98), "VOICEVOX:春日部つむぎ", font=font(20), fill=muted, anchor="rs")
d.line((55,135,1225,135), fill="#e5bfb6", width=2)
d.text((55,697), "© こまいろ日和／校内くらし試作部", font=font(16), fill=muted, anchor="ls")
d.text((1225,697), "映像 CC BY 4.0  ／  音声は個別規約", font=font(16), fill=muted, anchor="rs")

panels = [
    ((55,157,545,446), (272,221), 141, "全身", "#f7e6dd"),
    ((620,157,605,446), (301,388), 242, "表情と手元", "#f2dfdc"),
]
backdrops = []
for (_,_,width,height),_,_,_,color in panels:
    bg = Image.new("RGB",(width,height),color)
    marks = ImageDraw.Draw(bg)
    for row in range(20,height,28):
        for col in range(20,width,28):
            marks.ellipse((col,row,col+2,row+2), fill="#fff6ee")
    backdrops.append(bg)


def frame(t, label, values):
    image = base.copy()
    for panel, bg in zip(panels,backdrops,strict=True):
        (x,y,width,height),center,scale,label_text,_ = panel
        image.paste(bg,(x,y))
        art = model.draw(values,(width,height),center,scale)
        image.paste(art,(x,y),art.getchannel("A"))
        ImageDraw.Draw(image).text((x+19,y+35),label_text,font=font(16,6),fill=muted,anchor="ls")
    marker = next((line for start,end,line in captions if start <= t < end),"")
    d = ImageDraw.Draw(image)
    d.rounded_rectangle((55,618,1225,661), radius=11, fill="#f2dfda")
    d.rounded_rectangle((55,618,225,661), radius=11, fill=accent)
    d.text((140,642),label,font=font(18,6),fill="#fff9f3",anchor="mm")
    if marker:
        d.text((713,642),marker,font=font(25,6),fill=ink,anchor="mm")
    return image


file = output / "koyomi-v24-introduction-voice-i.mp4"
cmd = ["ffmpeg","-v","error","-n","-f","rawvideo","-pix_fmt","rgb24",
       "-s",f"{size[0]}x{size[1]}","-r",str(fps),"-i","pipe:0","-i",str(voice),
       "-map","0:v:0","-map","1:a:0","-af","apad","-shortest",
       "-c:v","libx264","-preset","fast","-crf","17","-pix_fmt","yuv420p",
       "-c:a","aac","-b:a","192k","-movflags","+faststart",str(file)]
mouth = []
bow = []
idx = {part:model.names.index(part) for part in ("MouthOpen","ForeSleeveR","ForeSleeveL","HandR","HandL","Torso")}
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
    for i in range(round(duration*fps)):
        t = i/fps
        name,label,values = pose(t)
        encoder.stdin.write(frame(t,label,values).tobytes())
        if name == "introduction":
            points = np.asarray(model.positions[idx["MouthOpen"]][:2*model.sizes[idx["MouthOpen"]]])
            height = np.linalg.norm(points.reshape(-1,2)[-5]-points.reshape(-1,2)[0])*512
            mouth.append((t,values["ParamMouthOpenY"],float(height)))
        if name == "gesture-thanks" and values["ParamRigBowTorso"] > 1:
            assert all(model.opac[idx[p]]>.99 and model.orders[idx[p]]>model.orders[idx["Torso"]]
                       for p in ("ForeSleeveR","ForeSleeveL","HandR","HandL"))
            bow.append(t)
    encoder.stdin.close()
    assert encoder.wait()==0

rate=12000
def pcm(path):
    return np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(path),
        "-map","0:a:0","-ar",str(rate),"-ac","1","-f","f32le","-"]),dtype="<f4").astype(float)

ref,actual = pcm(voice),pcm(file)
checks = []
for a,b in ((.25,1.85),(3.40,4.85),(6.0,7.65)):
    i,j = round(a*rate),round(b*rate)
    limit = round(.018*rate)
    wave = ref[i:j]
    shifts = np.lib.stride_tricks.sliding_window_view(actual[i-limit:j+limit],j-i)
    scores = (shifts @ wave)/np.sqrt((wave @ wave)*np.einsum("ij,ij->i",shifts,shifts))
    best = int(np.argmax(scores))
    shift_ms = (best-limit)*1000/rate
    assert abs(shift_ms)<=.5 and scores[best]>.99
    checks.append({"windowSec":[a,b],"shiftMs":shift_ms,"correlation":float(scores[best])})
mouth=np.array(mouth)
closed_height = float(np.median(mouth[mouth[:,1]==0,2]))
assert mouth[:,1].max()>.9 and mouth[:,2].max()-closed_height>5
lag=np.arange(-4,5)
index=np.arange(5,len(mouth)-5)
scores = [float(np.corrcoef(mouth[index,1],mouth[index+l,2])[0,1]) for l in lag]
assert int(lag[np.argmax(scores)])==0
data=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
    "stream=codec_type,start_time,nb_frames,width,height:format=duration","-of","json",str(file)]))
assert all(abs(float(stream["start_time"]))<.001 for stream in data["streams"])
assert abs(float(data["format"]["duration"])-duration)<.025
subprocess.run(["ffmpeg","-v","error","-i",str(file),"-f","null","-"],check=True)
(output/"verification.json").write_text(json.dumps({
    "baseCommit":"2211796b132cb0fd81a9b266e74dfa9991908464","renderer":"Cubism Core",
    "originalVoiceSha256":approval["wave_sha256"],"voiceCredit":"VOICEVOX:春日部つむぎ",
    "audioOffsetApplied":False,"encodedAudioOffsetChecks":checks,
    "mouthInputToRenderedMeshBestLagFrames":int(lag[np.argmax(scores)]),
    "mouthInputToRenderedMeshSameFrameCorrelation":scores[4],
    "bowFrontDrawOrderFramesChecked":len(bow),"videoSha256":sha256(file.read_bytes()).hexdigest(),
    "probe":data},ensure_ascii=False,indent=2)+"\n")
