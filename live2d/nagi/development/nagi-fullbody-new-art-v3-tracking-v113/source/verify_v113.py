"""Compare the registered art with two SDK 5.0 exports in the same Core camera."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v109/art-comparison/source"))
sys.path.insert(0,str(DEV/"nagi-fullbody-phase-2-5/source"))
from compare import motion_audit
from prepare_v113 import BODY, FACES, EXPRESSIONS, EXP_PARTS, FACE_PARTS, BG, mask_image
from compare_baseline import previous, exterior

FPS=30
FULL=(63,27,577,938)
FACE=(202,35,443,270)
DETAILS={"wave":(90,176,317,465),"explain":(95,175,326,467),
         "bow":(175,77,467,452),"shift":(145,294,489,558),"turncheck":FACE}
NAMES={"wave":"あいさつ","explain":"説明","bow":"お礼","shift":"左右の重心移動","turncheck":"顔の左右往復"}
SIZE=(1440,864)
INK="#18253a"
PAGE="#f4f6f8"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def font(size):
    return ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc",size)


def past(path):
    return np.memmap(path,mode="r",dtype=np.uint8).reshape(-1,960,640,3)


def crop(image, region, width, height):
    tile=image.crop(region)
    factor=min(width/tile.width,height/tile.height)
    return tile.resize((round(tile.width*factor),round(tile.height*factor)),Image.Resampling.LANCZOS)


def text(board,x,y,caption,size=24):
    ImageDraw.Draw(board).text((x,y),caption,font=font(size),fill=INK)


def make_movie(output, panels):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24",
             "-s",f"{SIZE[0]}x{SIZE[1]}","-r",str(FPS),"-i","-","-an","-c:v","libx264",
             "-crf","19","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for board,hold in panels:
            frame=board.tobytes()
            for _ in range(hold):
                encoder.stdin.write(frame)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f"Could not encode {output.name}")


def panel(name,caption,art,before,after,detail):
    board=Image.new("RGB",SIZE,PAGE)
    text(board,24,10,name,30)
    text(board,24,51,caption,19)
    for col,(label,img) in enumerate(zip(("新規原画","v112 修正前","v113 修正後"),(art,before,after),strict=True)):
        x=22+col*476
        text(board,x,94,label)
        if img is None:
            text(board,x,155,"このフレームの専用原画なし",17)
            continue
        full=crop(img,FULL,252,690)
        board.paste(full,(x+(255-full.width)//2,127))
        zoom=crop(img,detail,192,457)
        board.paste(zoom,(x+260+(192-zoom.width)//2,178))
    text(board,24,831,"瀬尾凪 / こまいろ日和 / CC BY 4.0",17)
    return board


def metric(ref,a,b,boxes):
    region=np.zeros(ref.shape[:2],dtype=bool)
    for x,y,r,t in boxes:
        region[y:t,x:r]=True
    fg=mask_image(ref)[1] | mask_image(a)[1] | mask_image(b)[1]
    region &= fg
    return {name:round(float(np.abs(ref.astype(np.int16)-image)[region].mean()),3)
            for name,image in (("v112",a),("v113",b))}


def overlay_pages(output, art_fit, labels, idle, ref, order):
    a=np.asarray(idle)
    neutral=exterior(mask_image(a)[1])
    for name,ids in order.items():
        stride=440
        sheet=Image.new("RGB",(1320,74+stride*((len(ids)+3)//4)+30),PAGE)
        title={"motions":"動作","expressions":"表情","directions":"顔の向き"}[name]
        text(sheet,15,11,f"凪 v113　待機原画との重ね合わせ　{title}",28)
        text(sheet,15,44,"青＝待機原画　朱＝新規原画　各姿勢の靴底を同じ横線に揃えた",15)
        for i,pose in enumerate(ids):
            reference=ref[pose]
            x=10+i%4*327
            y=76+i//4*stride
            colors=np.broadcast_to(np.asarray(BG),(960,640,3)).copy()
            active=exterior(mask_image(np.asarray(reference))[1])
            colors[neutral&active]=[134,110,167]
            colors[neutral&~active]=[37,120,181]
            colors[active&~neutral]=[210,89,69]
            colors[art_fit["idle_anchors"]["bottom"],60:580]=[49,69,89]
            tile=crop(Image.fromarray(colors),FULL,320,387)
            sheet.paste(tile,(x+(320-tile.width)//2,y+33))
            text(sheet,x+8,y,labels[pose],16)
        text(sheet,15,sheet.height-24,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
        sheet.save(output/f"alignment-{name}.jpg",quality=94,subsampling=0)


def main(base, registered, runtime, scratch, classes, cubism, artwork, output):
    cv2.setNumThreads(2)
    output.mkdir(parents=True,exist_ok=True)
    scratch.mkdir(parents=True,exist_ok=True)
    index=read(base/"frame-index.json")
    old=past(base/"v112-art-audit.rgb")
    alignment=read(registered/"alignment.json")
    chart=read(artwork/"artwork.json")["artwork"]
    labels={item["id"]:item["label"] for item in chart}
    ref={id:Image.open(registered/"registered"/f"{id}.png").convert("RGB") for id in labels}

    # Render all five complete motions, then the four facial inputs and two
    # fixed directions. Recreate the same parameter order used by v112.
    n=sum(index[k]["count"] for k in NAMES)
    csv_array=np.loadtxt(base/"v112-art-audit.csv",delimiter=",")
    columns=("ParamNagiTrackingFrame","ParamAngleX","ParamAngleY","ParamAngleZ","ParamEyeLOpen",
             "ParamEyeROpen","ParamEyeBallX","ParamEyeBallY","ParamBrowLY","ParamBrowRY",
             "ParamEyeLSmile","ParamEyeRSmile","ParamMouthOpenY","ParamMouthForm","ParamMouthSmile",
             "ParamNagiSurprise","ParamNagiThoughtLip","ParamNagiBowEyeClose","ParamNagiThinking")
    locations=[alignment["keys"][name]["baseline_frame"] for name in (*EXPRESSIONS,"angle-minus12","angle-plus12")]
    inputs=[dict(zip(columns,row,strict=True)) for row in csv_array[:n]]
    for offset in locations:
        if offset<len(csv_array):
            inputs.append(dict(zip(columns,csv_array[offset],strict=True)))
        else:
            yaw=next(float(a) for a,i in index["angles"].items() if i==offset)
            inputs.append(dict.fromkeys(columns,0)|{"ParamAngleX":yaw,"ParamEyeLOpen":1,"ParamEyeROpen":1})
    new=previous.preview_runtime.render(runtime,inputs,scratch,classes,cubism,"v113-comparison")
    idle_path=DEV/"nagi-fullbody-new-art-v3/art/idle.png"
    idle=Image.new("RGB",(640,960),tuple(map(int,BG)))
    with Image.open(idle_path) as img:
        plate=img.convert("RGBA").resize((600,960),Image.Resampling.LANCZOS)
        idle.paste(plate,(20,0),plate)
    overlay_pages(output,alignment,labels,idle,ref,{
        "motions":list(BODY),"expressions":list(EXPRESSIONS),"directions":list(FACES)})
    report={"render":"Cubism Core 5.3","fps":FPS,"shots":{},"registration":{}}
    after={name:i+n for i,name in enumerate((*EXPRESSIONS,"angle-minus12","angle-plus12"))}
    for key,name in NAMES.items():
        start=index[key]["start"]
        count=index[key]["count"]
        exact={values[1]:id for id,values in BODY.items() if values[0]==key}
        if key=="turncheck":
            exact={k[1]:id for id,k in FACES.items() if k[0]==key}
        report["shots"][key]=motion_audit(new,index,key)
        foot=np.array_equal(old[start:start+count,835:],new[start:start+count,835:])
        report["shots"][key]["shoe_pixels_equal_to_v112"]=bool(foot)
        for frame,id in exact.items():
            boxes=BODY[id][3] if id in BODY else FACE_PARTS
            report["registration"][id]=metric(np.asarray(ref[id]),old[start+frame],new[start+frame],list(boxes.values()))
        def shots():
            for f in range(count):
                id=exact.get(f)
                caption=f"{f/FPS:.2f}秒 / F{f:03}　"+("同時刻の原画" if id else "修正前後の連続再生")
                i=start+f
                yield panel(name,caption,ref.get(id),Image.fromarray(old[i]),Image.fromarray(new[i]),DETAILS[key]),15 if f in (0,count-1) else 1
            for f,id in sorted(exact.items()):
                i=start+f
                yield panel(name,f"{f/FPS:.2f}秒 / F{f:03}　原画との照合",
                            ref[id],Image.fromarray(old[i]),Image.fromarray(new[i]),DETAILS[key]),45
        make_movie(output/f"{key}.mp4",shots())
    def face_shots():
        for name,i in after.items():
            before=alignment["keys"][name]["baseline_frame"]
            boxes=EXP_PARTS if name in EXPRESSIONS else FACE_PARTS
            report["registration"][name]=metric(np.asarray(ref[name]),old[before],new[i],list(boxes.values()))
            yield panel(labels[name],"待機と同じ足裏基準の全身と顔の拡大",
                        ref[name],Image.fromarray(old[before]),Image.fromarray(new[i]),FACE),70
    make_movie(output/"expressions-and-directions.mp4",face_shots())
    (output/"verification.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("base","registered","runtime","scratch","classes","cubism","artwork","output"):
        parser.add_argument(arg,type=Path)
    main(**vars(parser.parse_args()))
