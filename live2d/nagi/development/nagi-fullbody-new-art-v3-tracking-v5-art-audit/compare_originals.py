"""Compare the v5 render with the authored face and full-body pose drawings."""
import argparse
import math
from bisect import bisect_right
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent
DEV=ROOT.parent
V5=DEV/"nagi-fullbody-new-art-v3-tracking-v5"
BODY=DEV/"nagi-fullbody-new-art-v3"/"art"
FACE=DEV/"nagi-fullbody-new-art-v3-expression-art-v2"/"art"
sys.path.insert(0,str(V5/"source"))
import verify_v5 as v5

tracking=v5.tracking
audit=v5.audit
BG=v5.v4.BG
label=v5.v4.LABEL
GROUPS={"wave":"あいさつ","explain":"説明","bow":"お礼","shift":"左右の重心移動"}
KEYS={
    "explain":(14,25,36,63),
    "bow":(13,24,37,58),
    "shift":(15,28,53,68),
}
WAVE_WINDOWS=((5,17),(18,29),(30,30),(46,72))
BOX=(25,30,490,950)
FACE_BOX=(240,45,405,207)
REGIONS={"silhouette":(25,44,490,925),"sleeves_hands":(25,204,479,567),
         "skirt_legs":(166,387,471,923),"shoe_contact":(220,870,424,930)}


def body_image(name):
    raw=Image.open(BODY/f"{name}.png").convert("RGBA")
    alpha=Image.new("L",(640,960),0)
    art=Image.new("RGBA",(640,960),(*BG,255))
    scaled=raw.resize((600,960),Image.Resampling.LANCZOS)
    art.alpha_composite(scaled,(20,0))
    alpha.paste(scaled.getchannel("A"),(20,0))
    return art.convert("RGB"),np.array(alpha)>127


def model_mask(frame):
    # The renderer uses a solid neutral background. Art on its edge is
    # picked up at the midpoint of skin/fabric colors and that background.
    return np.max(abs(frame.astype(np.int16)-np.asarray(BG,dtype=np.int16)),axis=2)>19


def overlap(a,b,box):
    x0,y0,x1,y1=box
    a,b=a[y0:y1,x0:x1],b[y0:y1,x0:x1]
    union=np.count_nonzero(a|b)
    return round(100*np.count_nonzero(a&b)/union,2) if union else 100.


def crop(image,box,size):
    return image.crop(box).resize(size,Image.Resampling.LANCZOS)


def annotated_body(art,frame,art_mask,current_mask):
    pic=Image.blend(art,frame,.5)
    data=np.asarray(pic,dtype=np.float32).copy()
    for pixels,color in ((art_mask&~current_mask,(0,157,151)),(current_mask&~art_mask,(224,78,48))):
        data[pixels]=data[pixels]*.56+.44*np.asarray(color)
    return Image.fromarray(data.astype(np.uint8))


def wave_times(frames,art):
    return tuple(max(range(start,end+1),key=lambda i:overlap(mask,model_mask(frames[i]),(25,160,318,585)))
                 for (start,end),(_,mask) in zip(WAVE_WINDOWS,art,strict=True))


def body_sheet(art,frames,picks,out):
    width,height=500,425
    sheet=Image.new("RGB",(5*width,4*height+63),BG)
    draw=ImageDraw.Draw(sheet)
    label(draw,14,8,"瀬尾凪　全身原画v3と試作v5の17姿勢",24)
    report=[]
    def add(index,title,key,at,reference_frame,model):
        x,y=(index%5)*width,(index//5)*height+45
        label(draw,x+7,y+3,title,17)
        label(draw,x+7,y+29,"原画／v5／重ね合わせ",13)
        model_pic=Image.fromarray(model)
        ref,mask=reference_frame
        current=model_mask(model)
        for offset,im in enumerate((ref,model_pic,annotated_body(ref,model_pic,mask,current))):
            sheet.paste(crop(im,BOX,(163,322)),(x+2+offset*166,y+52))
        report.append({"motion":key,"frame":at,"time":round(at/30,3),
                       "overlap_pct":{name:overlap(mask,current,box) for name,box in REGIONS.items()}})
    add(4,"待機","idle",0,art["idle"],frames["wave"][0])
    for row,key in enumerate(GROUPS):
        for i,at in enumerate(picks[key]):
            add(row*5+i,f"{GROUPS[key]} {i+1:02d}  {at/30:.2f}秒",key,at,art[f"{key}-{i+1:02d}"],frames[key][at])
        if row==0:
            continue
        x,y=4*width,row*height+65
        label(draw,x+20,y,"待機復帰",17)
        label(draw,x+20,y+32,f"{(len(frames[key])-1)/30:.2f}秒",14)
        sheet.paste(crop(Image.fromarray(frames[key][-1]),BOX,(163,322)),(x+75,y+56))
    label(draw,15,sheet.height-32,"青緑　原画にだけあるシルエット　　朱　試作にだけあるシルエット　　瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
    sheet.save(out/"body-key-poses.png",optimize=True)
    return report


def face_inputs():
    result=[("neutral","通常顔",{})]
    for folder,title,key in (("thinking","少し考える","Think"),("surprise","静かに驚く","Surprised"),
                             ("relieved","安心して笑う","Relieved")):
        for pct in (50,100):
            result.append((f"{folder}-{pct}",f"{title} {pct}%",tracking.expression(key,pct/100)))
    result.append(("relieved-speaking","安心して発話",{
        **tracking.expression("Relieved",1),"ParamMouthOpenY":.48,"ParamMouthForm":.18}))
    for suffix in (0,18,42,70,100):
        result.append((f"mouth-{suffix:03d}",f"開口 {suffix/100:.2f}",
                       {"ParamMouthOpenY":suffix/100,"ParamMouthSmile":.60}))
    result.extend([
        ("blink-half","半目",{"ParamEyeLOpen":.5,"ParamEyeROpen":.5}),
        ("blink-both","両目閉じ",{"ParamEyeLOpen":0,"ParamEyeROpen":0}),
        ("blink-left","左目閉じ",{"ParamEyeLOpen":0}),
        ("blink-right","右目閉じ",{"ParamEyeROpen":0}),
        ("gaze-left","画面左へ視線",{"ParamEyeBallX":-1}),
        ("gaze-right","画面右へ視線",{"ParamEyeBallX":1}),
        ("gaze-up","上へ視線",{"ParamEyeBallY":-1}),
        ("gaze-down","下へ視線",{"ParamEyeBallY":1}),
    ])
    return result


def face_art(source):
    with Image.open(FACE/f"{source}.png") as img:
        scale=(190-48)/(300-18)
        x0=322-260*scale
        y0=48-18*scale
        return img.convert("RGB").transform((640,960),Image.Transform.AFFINE,
            (1/scale,0,-x0/scale,0,1/scale,-y0/scale),resample=Image.Resampling.BICUBIC,fillcolor=BG)


def face_sheet(spec,frames,out):
    cols,width,height=4,298,194
    page=Image.new("RGB",(cols*width,math.ceil(len(spec)/cols)*height+72),BG)
    draw=ImageDraw.Draw(page)
    label(draw,13,8,"瀬尾凪　表情・まばたき・視線・口の原画v2と試作v5",24)
    for i,((name,caption,_),frame) in enumerate(zip(spec,frames,strict=True)):
        x,y=i%cols*width,43+i//cols*height
        label(draw,x+6,y+1,caption,15)
        label(draw,x+6,y+26,"原画v2",12)
        label(draw,x+152,y+26,"試作v5",12)
        page.paste(crop(face_art(name),FACE_BOX,(145,143)),(x+2,y+44))
        page.paste(crop(Image.fromarray(frame),FACE_BOX,(145,143)),(x+149,y+44))
    label(draw,14,page.height-22,"瀬尾凪 / こまいろ日和 / CC BY 4.0",13)
    page.save(out/"face-expression-reference.png",optimize=True)


def movie(art,frames,picks,out):
    command=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1150x660","-framerate","30","-i","-",
             "-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",
             str(out/"body-originals-v5-full-run.mp4")]
    tiles={name:crop(pic,BOX,(282,558)) for name,(pic,_) in art.items()}
    with subprocess.Popen(command,stdin=subprocess.PIPE) as enc:
        for key,sequence in frames.items():
            timestamps=(0,*picks[key],len(sequence)-1)
            names=("idle",*(f"{key}-{i:02d}" for i in range(1,5)),"idle")
            for at,frame in enumerate(sequence):
                phase=min(bisect_right(timestamps,at)-1,len(timestamps)-2)
                page=Image.new("RGB",(1150,660),BG)
                draw=ImageDraw.Draw(page)
                label(draw,18,8,f"瀬尾凪　{GROUPS[key]}　{at/30:.2f}秒",25)
                sources=(names[phase],names[phase+1])
                for x,text,source in ((35,"前の原画",sources[0]),(844,"次の原画",sources[1])):
                    title="待機" if source=="idle" else GROUPS[key]+" "+source[-2:]
                    label(draw,x,48,f"{text}　{title}",17)
                    page.paste(tiles[source],(x,77))
                label(draw,385,48,"試作v5　Cubism Core",17)
                model=Image.fromarray(frame)
                page.paste(crop(model,BOX,(282,558)),(385,77))
                page.paste(crop(model,(200,100,417,315),(146,146)),(690,99))
                label(draw,18,638,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
                enc.stdin.write(page.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("Could not encode original art comparison")


def details(art,frames,picks,face,samples,out):
    panels=(
        (f"あいさつ02　{picks['wave'][1]/30:.2f}秒　手と袖", "wave-02","wave",picks["wave"][1],(48,200,355,540)),
        ("あいさつの戻り　2.00秒", "wave-04","wave",60,(24,190,355,537)),
        ("説明03　1.20秒　上腕と反対側の袖", "explain-03","explain",36,(116,250,470,555)),
        ("お礼01　0.43秒　頭・髪と肩", "bow-01","bow",13,(216,40,424,333)),
    )
    page=Image.new("RGB",(1296,852),BG)
    draw=ImageDraw.Draw(page)
    label(draw,13,8,"瀬尾凪　原画から差が残る部位",24)
    for i,(name,source,key,at,box) in enumerate(panels):
        x,y=i%4*324,49
        label(draw,x+5,y,name,15)
        ratio=(box[2]-box[0])/(box[3]-box[1])
        width=min(153,int(220*ratio))
        height=int(width/ratio)
        for j,im in enumerate((art[source][0],Image.fromarray(frames[key][at]))):
            label(draw,x+5+j*157,y+25,("原画v3 04" if at==60 else "原画v3") if j==0 else "試作v5",13)
            page.paste(crop(im,box,(width,height)),(x+5+j*157,y+46))
    tests=(("静かに驚く　開口の形", "surprise-100"),
           ("安心して笑う　閉口の口角","relieved-100"),
           ("安心して発話　口角と開口","relieved-speaking"),
           ("最大開口　縦の開き","mouth-100"))
    box=(273,111,371,202)
    for i,(caption,name) in enumerate(tests):
        x,y=i*324,365
        label(draw,x+5,y,caption,16)
        k=next(j for j,item in enumerate(face) if item[0]==name)
        for j,im in enumerate((face_art(name),Image.fromarray(samples[k]))):
            label(draw,x+5+j*157,y+26,"原画v2" if j==0 else "試作v5",13)
            page.paste(crop(im,box,(153,142)),(x+5+j*157,y+48))
    page=page.crop((0,0,1296,588))
    label(ImageDraw.Draw(page),15,564,"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
    page.save(out/"remaining-differences.png",optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    parser.add_argument("--quick",action="store_true")
    parser.add_argument("--reuse-renders",action="store_true")
    args=parser.parse_args()
    work=args.work.resolve()
    out=ROOT/"preview"
    out.mkdir(exist_ok=True)
    runtime=V5/"runtime"
    manifest=tracking.read(work/"manifest.json")
    frames={}
    art={path.stem:body_image(path.stem) for path in BODY.glob("*.png")}
    for key in GROUPS:
        rows=[tracking.row(ParamNagiTrackingFrame=cel) for cel in manifest["clips"][key]]
        name=f"original-audit-{key}"
        frames[key]=(np.memmap(work/(name+".rgb"),mode="r",dtype=np.uint8,shape=(len(rows),960,640,3))
                     if args.reuse_renders else tracking.render(runtime,rows,work,work,args.cubism,name))
    picks={**KEYS,"wave":wave_times(frames["wave"],[art[f"wave-{i:02d}"] for i in range(1,5)])}
    report=body_sheet(art,frames,picks,out)
    face=face_inputs()
    rendered=(np.memmap(work/"original-audit-face.rgb",mode="r",dtype=np.uint8,shape=(len(face),960,640,3))
              if args.reuse_renders else tracking.render(runtime,[tracking.row(**controls) for _,_,controls in face],work,work,args.cubism,"original-audit-face"))
    face_sheet(face,rendered,out)
    details(art,frames,picks,face,rendered,out)
    tracking.dump(out/"comparison.json",{"pose_samples":report,"frame_counts":{k:len(v) for k,v in frames.items()},
         "wave_window_frames":WAVE_WINDOWS,"wave_matches":picks["wave"],"face_samples":len(face),
         "idle_return_exact":{k:bool(np.array_equal(v[0],v[-1])) for k,v in frames.items()}})
    if not args.quick:
        movie(art,frames,picks,out)


if __name__=="__main__":
    main()
