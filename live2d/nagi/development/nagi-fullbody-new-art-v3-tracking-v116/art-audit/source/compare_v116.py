"""Compare the v116 continuity run, static face directions and face controls to their originals."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DEV=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(DEV/"nagi-fullbody-phase-2-5/source"))
from compare_baseline import body_image, face_art, foot, get_art, keys, previous
from audit_expressions_v77 import expression_inputs

FPS=30
P=DEV/"nagi-fullbody-new-art-v3-tracking-v116"
V115=DEV/"nagi-fullbody-new-art-v3-tracking-v115"
MAIN_ART=DEV/"nagi-fullbody-new-art-v3/art"
KEY_ART=DEV/"nagi-fullbody-new-art-v3-tracking-v113/art-fit/registered"
TIMED_ART=DEV/"nagi-fullbody-new-art-v3-tracking-v85/motion-art"
BODY=(65,30,570,936)
HEAD=(205,40,438,269)
BG="#f4f6f8"
INK="#192b3b"
SIZE=(1280,720)
STAGES={
    "wave":("あいさつ",15,(70,174,337,453),(8,29,46,51)),
    "explain":("説明",105,(77,174,342,486),(14,25,36,63)),
    "bow":("お礼",198,(177,72,458,461),(13,24,37,58)),
    "shift":("左右の重心移動",287,(154,335,481,569),(15,28,53,68)),
    "turn":("顔の左右往復",398,HEAD,()),
}
PARTS={
    "wave":{"肩・上腕":(225,174,323,333),"ひじ・髪":(132,222,301,410),"袖口・手":(74,185,247,468)},
    "explain":{"袖・髪":(153,215,304,435),"袖口・手":(105,195,242,485)},
    "bow":{"髪・肩":(181,130,459,377),"襟・リボン":(259,177,399,324),
           "袖口・手":(202,304,442,461),"裾":(192,435,454,563)},
    "shift":{"画面左の袖と手":(154,337,260,542),"画面右の袖と手":(361,337,481,542),
             "ひだと裾":(190,376,457,565),"靴":(221,844,420,933)},
    "turn":{"髪の外縁":(216,53,425,198),"前髪・眉":(254,90,380,140),
            "目・頬・耳":(243,116,401,189),"顎・首・襟":(252,152,394,243)},
    "features":{"眉・目":(266,102,377,156),"鼻・口":(286,148,354,191)},
}
MOTION_NAMES={"turn":"TurnCheck"}
MAIN_EXTRAS={"wave":(8,36,53),"explain":(25,),"bow":(37,50),"shift":(17,37),"turn":()}
SELECT={"wave":(23,51,66,68,90),"explain":(128,130,132,150,180),
        "bow":(207,235,242,248,263),"shift":(302,304,324,355,361),
        "turn":(406,415,423,432,445,455,470,479,494)}
FONT={}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path,data):
    path.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def text(draw,at,label,size):
    if size not in FONT:
        FONT[size]=ImageFont.truetype("C:/Windows/Fonts/YuGothM.ttc",size)
    draw.text(at,label,fill=INK,font=FONT[size])


def load(path):
    with Image.open(path) as source:
        return source.convert("RGB")


def masks(a):
    a=np.asarray(a,dtype=np.int16)
    bg=np.median(np.concatenate((a[:,:12],a[:,-12:]),axis=1),axis=1)
    return (np.max(np.abs(a-bg[:,None]),axis=2)>25).astype(np.uint8)


def edge(mask):
    return mask.astype(bool) ^ cv2.erode(mask,np.ones((3,3),np.uint8)).astype(bool)


def overlay(art, model, detail=False):
    a,b=np.asarray(art),np.asarray(model)
    result=((a.astype(np.float32)+b)*.5).astype(np.uint8)
    if detail:
        e=[cv2.Canny(cv2.cvtColor(x,cv2.COLOR_RGB2GRAY),46,110)>0 for x in (a,b)]
    else:
        e=[edge(masks(x)) for x in (a,b)]
    result[e[0]&~e[1]]=(25,146,161)
    result[e[1]&~e[0]]=(215,63,101)
    return Image.fromarray(result)


def fit(im,box,w,h):
    im=im.crop(box)
    scale=min(w/im.width,h/im.height)
    return im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)


def refs_for(key,timed_registration):
    name,start,_,main=STAGES[key]
    refs=[]
    registered=V115/"art-fit"
    if key!="turn":
        refs.append((start,"待機原画",body_image("idle")[0],str((MAIN_ART/"idle.png").relative_to(DEV)),0))
    for i,f in enumerate(main,1):
        name=f"{key}-{i:02}"
        refs.append((start+f,f"全身原画v3 {i:02}",body_image(name)[0],str((MAIN_ART/(name+".png")).relative_to(DEV)),1))
    for info in read(registered/"alignment.json")["poses"]:
        f=info["frame"]
        if info["motion"]==("face" if key=="turn" else key) and (start<=f or key=="wave"):
            path=registered/"registered"/f"f{f:03}.png"
            refs.append((f,"途中原画41枚",load(path),str(path.relative_to(DEV)),4))
    for f in MAIN_EXTRAS[key]:
        path=KEY_ART/f"{key}-f{f:03}.png"
        refs.append((start+f,"姿勢指定原画16枚",load(path),str(path.relative_to(DEV)),3))
    if key!="turn":
        for item in read(TIMED_ART/"frames.json")["frames"]:
            if item["key"]!=key:
                continue
            f=item["frame"]
            path=timed_registration/f"{key}-{f:03}-registered.png"
            refs.append((start+f,"時刻指定原画14枚",load(path),str((TIMED_ART/item["illustration"]).relative_to(DEV)),2))
    return sorted(refs,key=lambda row:(row[0],-row[-1]))


def diff(a,b,regions):
    edges=[cv2.Canny(cv2.cvtColor(np.asarray(img),cv2.COLOR_RGB2GRAY),46,110)>0 for img in (a,b)]
    dist=[cv2.distanceTransform(np.uint8(~m),cv2.DIST_L2,cv2.DIST_MASK_PRECISE) for m in edges]
    m1,m2=map(masks,(a,b))
    region={}
    for name,(l,t,r,d) in regions.items():
        z=np.s_[t:d,l:r]
        sample=np.concatenate((dist[0][z][edges[1][z]],dist[1][z][edges[0][z]]))
        mask=np.logical_or(m1[z],m2[z])
        region[name]={
            "edge_mean_px":round(float(sample.mean()),3) if len(sample) else None,
            "edge_p95_px":round(float(np.percentile(sample,95)),3) if len(sample) else None,
            "silhouette_iou_pct":round(float(np.logical_and(m1[z],m2[z]).sum()/mask.sum()*100),2) if mask.any() else None,
        }
    return region


def panel(title,sub,art,model,detail,face,exact):
    page=Image.new("RGB",SIZE,BG)
    draw=ImageDraw.Draw(page)
    text(draw,(24,11),title,28)
    text(draw,(25,51),sub,18)
    boxes=(detail,detail,detail) if face else (BODY,BODY,detail)
    third=overlay(art,model,detail=True) if exact else model
    for x,pic,box,head in zip((24,437,850),(art,model,third),boxes,
                               ("原画","v116","重ね合わせ" if exact else "現在の拡大"),strict=True):
        text(draw,(x,86),head,20)
        picture=fit(pic,box,398,555)
        page.paste(picture,(x+(398-picture.width)//2,118+(555-picture.height)//2))
    text(draw,(24,687),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    return page


def movie(path,frames):
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1280x720","-r","30",
         "-i","-","-an","-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p",
         "-movflags","+faststart",str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for page,hold in frames:
            data=page.tobytes()
            for _ in range(hold):
                proc.stdin.write(data)
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError(f"Failed to encode {path.name}")


def sheet(path,title,items,detail):
    cols=2
    width,height=1340,52+230*((len(items)+cols-1)//cols)+27
    page=Image.new("RGB",(width,height),BG)
    draw=ImageDraw.Draw(page)
    text(draw,(11,4),title,25)
    text(draw,(11,34),"各欄  左＝原画　中央＝v116　右＝重ね合わせ（青緑＝原画、桃＝モデル）",14)
    for i,(label,art,model) in enumerate(items):
        x,y=14+(i%cols)*670,56+(i//cols)*230
        text(draw,(x,y),label,16)
        for j,im in enumerate((art,model,overlay(art,model,True))):
            tile=fit(im,detail,209,198)
            page.paste(tile,(x+216*j+(209-tile.width)//2,y+28))
    text(draw,(14,height-24),"瀬尾凪 / こまいろ日和 / CC BY 4.0",13)
    page.save(path,quality=92,subsampling=0)


def motion(raw,params,refs,key,out):
    title,start,detail,_=STAGES[key]
    name=MOTION_NAMES.get(key,key)
    clip=read(P/"runtime/motions"/f"{name}.motion3.json")
    last=start+round(clip["Meta"]["Duration"]*FPS)
    references=[ref for ref in refs if start<=ref[0]<=last]
    comparisons=[]
    for f,label,art,path,priority in references:
        model=Image.fromarray(raw[f])
        comparisons.append({"frame":f,"motion_s":round((f-start)/30,3),"continuity_s":round(f/30,3),
                            "angle_x":round(params[f,1],3),"reference":path,"label":label,
                            "metrics":diff(art,model,PARTS[key])})
    selected=[]
    for f in SELECT[key]:
        candidates=[ref for ref in references if ref[0]==f]
        if candidates:
            ref=candidates[0]
            selected.append((f"{f/30:.3f} 秒  F{f}  {ref[1]}",ref[2],Image.fromarray(raw[f])))
    if selected:
        sheet(out/f"{key}-details.jpg",f"瀬尾凪 v116　{title}",selected,detail)
    def frames():
        for f in range(start,last+1):
            ref=min(references,key=lambda v:(abs(v[0]-f),-v[-1]))
            exact=ref[0]==f
            tag="同時刻の照合" if exact else f"参照原画 {ref[0]/30:.3f} 秒"
            angle=f"　X {params[f,1]:+.1f}°" if key=="turn" else ""
            yield panel(f"{title}　動作 {(f-start)/30:.3f} 秒 ／ 通し {f/30:.3f} 秒{angle}",
                        f"{ref[1]}　{tag}",ref[2],Image.fromarray(raw[f]),detail,key=="turn",exact),1
    movie(out/f"{key}-v116.mp4",frames())
    feet=np.array([[foot(masks(f),213,320),foot(masks(f),320,433)] for f in raw[start:last+1]])
    cropped=raw[start:last+1,detail[1]:detail[3]:2,detail[0]:detail[2]:2].astype(np.int16)
    change=np.abs(np.diff(cropped,axis=0)).mean(axis=(1,2,3))
    largest=[{"frame":int(at)+start+1,"motion_s":round((int(at)+1)/30,3),"delta":round(float(change[at]),3)}
             for at in np.argsort(change)[-4:][::-1]]
    return {"range":[start,last],"samples":comparisons,
            "foot_range_px":np.ptp(feet,axis=0).tolist(),"largest_changes":largest}


def static_face(scratch,classes,cubism,out):
    dirs=sorted(get_art(),key=lambda item:item[0])
    spec=expression_inputs(keys(P/"runtime"))
    rows=[previous.row(ParamAngleX=angle) for angle,*_ in dirs]
    rows.extend(previous.row(**overrides) for _,_,overrides in spec)
    order=dict.fromkeys(key for row in rows for key in row)
    defaults=previous.row()
    rows=[{key:row.get(key,defaults.get(key,0)) for key in order} for row in rows]
    frames=previous.preview_runtime.render(P/"runtime",rows,scratch,classes,cubism,"angles-expressions-v116")
    directions=[]
    expressions=[]
    analysis=[]
    for i,(angle,ref,_) in enumerate(dirs):
        art=Image.fromarray(ref)
        rend=Image.fromarray(frames[i])
        label=f"顔の角度X {angle:+.0f}°"
        directions.append((label,art,rend))
        analysis.append({"angle_x":angle,"parts":diff(art,rend,PARTS["turn"])})
    for i,(name,label,_) in enumerate(spec,len(dirs)):
        if name:
            expressions.append((label,face_art(name),Image.fromarray(frames[i])))
    sheet(out/"fixed-angles.jpg","瀬尾凪 v116　角度原画9方向",directions,HEAD)
    sheet(out/"expressions.jpg","瀬尾凪 v116　表情・まばたき・視線・口",expressions,(255,92,388,191))
    def scenes():
        for label,art,model in directions:
            yield panel(label,"原画と同じ角度",art,model,HEAD,True,True),42
        for label,art,model in expressions:
            yield panel(label,"表情原画v2と同じ入力",art,model,(253,93,393,195),True,True),33
    movie(out/"face-reference-v116.mp4",scenes())
    return {"angles":analysis,"face_shapes":[{"label":s,"parts":diff(a,b,PARTS["features"])}
                                           for s,a,b in expressions]}


def run(build,timed_registration,scratch,cubism,out):
    cv2.setNumThreads(2)
    out.mkdir(parents=True,exist_ok=True)
    scratch.mkdir(parents=True,exist_ok=True)
    raw=np.memmap(build/"compare/continuity-v116.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    params=np.loadtxt(build/"compare/continuity-v116.csv",delimiter=",")
    measurements={"model":"v116","model_commit":"eaf95be","fps":30,"camera":[640,960],"motions":{}}
    for key in STAGES:
        measurements["motions"][key]=motion(raw,params,refs_for(key,timed_registration),key,out)
        print(f"{key} finished",flush=True)
    measurements.update(static_face(scratch,build,cubism,out))
    write(out/"measurements.json",measurements)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("build","timed_registration","scratch","cubism","out"):
        parser.add_argument(field,type=Path)
    run(**vars(parser.parse_args()))
