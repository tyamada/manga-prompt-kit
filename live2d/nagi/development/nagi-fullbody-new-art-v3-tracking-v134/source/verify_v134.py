"""Package v134 and verify the greeting under the v133 input and narration."""
import argparse
from pathlib import Path
import subprocess
import sys
import uuid
from zipfile import ZIP_DEFLATED,ZipFile
from shutil import copy2,copytree

import cv2
import numpy as np
from PIL import Image,ImageDraw

from prepare_v134 import ARTS,DEV,rgb,write_json
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v115/source"))
from verify_v115 import previous_video, read, schedule
from verify_v115 import distance
from verify_v114 import BG,INK,font

OLD="nagi-fullbody-new-art-v3-tracking-v133"
NEW="nagi-fullbody-new-art-v3-tracking-v134"
SIZE=(1440,810)
FULL=(67,25,580,935)
ZOOM=(57,193,322,405)
KEYS={
    23:((185,259,290,382),"0.267秒　ひじ脇の修正を確認"),
    66:((205,211,280,316),"1.700秒　手首と袖口の維持"),
    72:((205,211,280,316),"1.900秒　ひじ内側の髪の境目"),
}
ARTS={**ARTS,72:DEV/"nagi-fullbody-new-art-v3-tracking-v115/art-fit/registered/f072.png"}
START=15
END=105


def package(base,work,out):
    root=out/"runtime"
    copytree(base,root,dirs_exist_ok=True,ignore=lambda _,names:[name for name in names if name.startswith(OLD)])
    model=read(base/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"]=NEW+".moc3"
    write_json(root/f"{NEW}.model3.json",model)
    conf=read(base/f"{OLD}.vtube.json")
    conf["FileReferences"]["Model"]=NEW+".model3.json"
    conf["Name"]="瀬尾凪 全身原画v3 表情・追従 v134"
    conf["ModelID"]=uuid.uuid5(uuid.NAMESPACE_DNS,NEW).hex
    write_json(root/f"{NEW}.vtube.json",conf)
    copy2(work/f"{NEW}.moc3",root)
    for tex in model["FileReferences"]["Textures"]:
        copy2(work/tex,root)
    archive=out/f"{NEW}-VTS.zip"
    with ZipFile(archive,"w",ZIP_DEFLATED,compresslevel=4) as zipped:
        for path in sorted(root.rglob("*")):
            if path.is_file():
                zipped.write(path,Path(NEW)/path.relative_to(root))
    return root


def overlay(art,model):
    a,b=np.asarray(art),np.asarray(model)
    lines=[cv2.Canny(cv2.cvtColor(img,cv2.COLOR_RGB2GRAY),46,110)>0 for img in (a,b)]
    canvas=np.uint8((a.astype(np.float32)+b)*.5)
    canvas[lines[0]&~lines[1]]=[25,146,161]
    canvas[lines[1]&~lines[0]]=[215,63,101]
    return Image.fromarray(canvas)


def crop(img,box,w,h):
    part=img.crop(box)
    scale=min(w/part.width,h/part.height)
    return part.resize((round(part.width*scale),round(part.height*scale)),Image.Resampling.LANCZOS)


def board(old,new,f):
    im=Image.new("RGB",SIZE,BG)
    pen=ImageDraw.Draw(im)
    since=max(0,(f-START)/30)
    pose="待機" if f<START or f>=96 else f"動作 {since:.3f} 秒"
    pen.text((22,14),f"瀬尾凪　あいさつ　{pose}",fill=INK,font=font(30))
    pen.text((24,55),f"通し {f/30:.3f} 秒　同一画角・共通音声",fill=INK,font=font(18))
    for side,(data,label) in enumerate(((old,"v133 修正前"),(new,"v134 修正後"))):
        x=22+side*710
        pen.text((x+11,96),label,fill=INK,font=font(24))
        frame=Image.fromarray(data)
        full=crop(frame,FULL,374,627)
        zoom=crop(frame,ZOOM,325,425)
        im.paste(full,(x+(374-full.width)//2,133))
        im.paste(zoom,(x+374+(325-zoom.width)//2,217))
    pen.line((719,98,719,764),fill="#bcc7d1")
    pen.text((23,779),"瀬尾凪 / こまいろ日和 / CC BY 4.0（映像）　VOICEVOX:波音リツ",fill=INK,font=font(17))
    return im


def video(path,voice,a,b):
    cmd=["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1440x810","-r","30","-i","-",
         "-i",str(voice),"-map","0:v","-map","1:a","-t",str(END/30),"-c:v","libx264","-preset","fast",
         "-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for f in range(END):
            proc.stdin.write(board(a[f],b[f],f).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Could not encode the greeting preview.")


def sheet(out,a,b):
    im=Image.new("RGB",(1370,945),BG)
    pen=ImageDraw.Draw(im)
    pen.text((16,9),"瀬尾凪　あいさつ v134　原画との重ね合わせ",font=font(26),fill=INK)
    for i,title in enumerate(("原画","v133","v134","原画とv133","原画とv134")):
        pen.text((18+270*i,45),title,font=font(20),fill=INK)
    for i,(f,(box,caption)) in enumerate(KEYS.items()):
        art=Image.fromarray(rgb(ARTS[f]))
        before,after=Image.fromarray(a[f]),Image.fromarray(b[f])
        y=82+277*i
        pen.text((18,y),caption,font=font(17),fill=INK)
        for j,pic in enumerate((art,before,after,overlay(art,before),overlay(art,after))):
            tile=crop(pic,box,264,248)
            im.paste(tile,(18+270*j+(264-tile.width)//2,y+25))
    pen.text((16,922),"青緑＝原画　桃＝モデル　瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(14),fill=INK)
    im.save(out/"art-overlay.jpg",quality=95,subsampling=0)


def curves(a,b):
    seq=[]
    for img in (a,b):
        area=img[START:96,176:450:2,119:318:2].astype(np.int16)
        delta=np.abs(np.diff(area,axis=0)).mean(axis=(1,2,3))
        seq.append({"p95":round(float(np.percentile(delta,95)),3),"max":round(float(delta.max()),3),
                    "max_motion_s":round((int(delta.argmax())+1)/30,3)})
    return seq


def transition(path,a,b,frames,box,title):
    image=Image.new("RGB",(1180,515),BG)
    pen=ImageDraw.Draw(image)
    pen.text((18,4),f"{title}の前後コマ　上＝v133　下＝v134",font=font(23),fill=INK)
    for i,f in enumerate(frames):
        x=14+i*193
        pen.text((x,40),f"{(f-START)/30:.3f} 秒",font=font(17),fill=INK)
        for j,buffer in enumerate((a,b)):
            part=crop(Image.fromarray(buffer[f]),box,185,208)
            image.paste(part,(x+(185-part.width)//2,66+j*219))
    image.save(path,quality=94,subsampling=0)


def full_body(preview,a,b):
    from prepare_v122 import ANCHOR, cloth

    f=ANCHOR
    ref=rgb(ARTS[f])
    art=Image.fromarray(ref)
    before,after=Image.fromarray(a[f]),Image.fromarray(b[f])
    panels=(art,before,after,overlay(art,before),overlay(art,after))
    labels=("原画","v133","v134","原画＋v133","原画＋v134")
    out=Image.new("RGB",(1460,845),BG)
    pen=ImageDraw.Draw(out)
    pen.text((15,8),"あいさつ 1.700秒　全身原画と袖の重ね合わせ",font=font(25),fill=INK)
    pen.text((17,43),"全身キャンバスで照合　原画の移動・拡縮なし　青緑＝原画　桃＝モデル",font=font(17),fill=INK)
    for i,(label,photo) in enumerate(zip(labels,panels,strict=True)):
        x=15+i*288
        pen.text((x,77),label,font=font(18),fill=INK)
        whole=crop(photo,FULL,275,465)
        out.paste(whole,(x+(275-whole.width)//2,109))
        detail=crop(photo,(183,278,283,386),270,223)
        out.paste(detail,(x+(275-detail.width)//2,592))
    pen.text((15,823),"瀬尾凪 / こまいろ日和 / CC BY 4.0",font=font(14),fill=INK)
    out.save(preview/"full-body-overlay.jpg",quality=94,subsampling=0)
    measurements={}
    for name,box in {"cuff":(200,310,252,337),"elbow":(214,338,262,373),
                     "whole_forearm":(205,312,263,372)}.items():
        l,t,r,bt=box
        sl=np.s_[t:bt,l:r]
        mask=cloth(ref[sl])
        subjects=[cloth(img[f][sl]) for img in (a,b)]
        overlap=[round(100*float(np.count_nonzero(mask&p))/max(1,np.count_nonzero(mask|p)),2) for p in subjects]
        measurements[name]={"box":box,"edge_distance_px":[distance(data[f],ref,[box]) for data in (a,b)],
                            "forearm_cloth_overlap_pct":overlap}
    return measurements


def tonal_detail(preview,a,b):
    from prepare_v122 import ANCHOR,ELBOW_GUIDE,L,T,R,B,SEAM_GUIDE,stroke,X,Y

    f=ANCHOR
    ref=rgb(ARTS[f])
    region=np.s_[T:B,L:R]
    images=(ref,a[f],b[f])
    gray=[cv2.cvtColor(im[region],cv2.COLOR_RGB2GRAY).astype(np.float32) for im in images]
    ink=[cv2.GaussianBlur(data,(0,0),2)-data for data in gray]
    seam=(stroke(SEAM_GUIDE,6,1)>.56)&(ink[0]>7)&(Y>=311)&(X>=209)&(X<239)
    elbow=stroke(ELBOW_GUIDE,5,.65)>.65

    before,after=Image.fromarray(a[f]),Image.fromarray(b[f])
    art=Image.fromarray(ref)
    pictures=(art,before,after,overlay(art,before),overlay(art,after))
    labels=("原画","v133","v134","原画＋v133","原画＋v134")
    canvas=Image.new("RGB",(1410,395),BG)
    pen=ImageDraw.Draw(canvas)
    pen.text((15,9),"あいさつ 1.700秒　袖口の縫い目とひじ側の外縁",font=font(25),fill=INK)
    for j,(p,label) in enumerate(zip(pictures,labels,strict=True)):
        x=14+278*j
        pen.text((x,53),label,font=font(18),fill=INK)
        tile=crop(p,(193,289,275,378),263,297)
        canvas.paste(tile,(x+(263-tile.width)//2,79))
    canvas.save(preview/"cuff-elbow-detail.jpg",quality=95,subsampling=0)
    close=Image.new("RGB",(835,427),BG)
    labels=("原画","v133","v134")
    pen=ImageDraw.Draw(close)
    pen.text((14,9),"1.700秒　縫い目の中ほど（元の画素を拡大）",font=font(24),fill=INK)
    box=(218,303,238,329)
    for i,(title,im) in enumerate(zip(labels,(art,before,after),strict=True)):
        x=14+i*274
        pen.text((x,47),title,font=font(19),fill=INK)
        close.paste(im.crop(box).resize((260,338),Image.Resampling.NEAREST),(x,76))
    close.save(preview/"seam-pixels.png")

    positions=[]
    for left,right in ((209,215),(215,221),(221,227),(227,233),(233,239)):
        local=seam&(X>=left)&(X<right)
        positions.append({"x":[left,right],
                          "contrast_8bit":[round(float(values[local].mean()),3) for values in ink],
                          "mae_8bit":[round(float(np.abs(values[local]-ink[0][local]).mean()),3) for values in ink[1:]]})
    return {
        "seam_segments":positions,
        "seam_sample_pixels":int(seam.sum()),
        "seam_contrast_8bit":[round(float(values[seam].mean()),3) for values in ink],
        "seam_contrast_error_8bit":[round(float(np.abs(values[seam]-ink[0][seam]).mean()),3) for values in ink[1:]],
        "elbow_luma_error_8bit":[round(float(np.abs(data[elbow]-gray[0][elbow]).mean()),3) for data in gray[1:]],
    }


def run(base,base_work,work,out,voice,cubism):
    cv2.setNumThreads(2)
    runtime=package(base,work,out)
    scratch=work/"compare"
    scratch.mkdir(exist_ok=True)
    a=np.memmap(base_work/"compare/continuity-v133.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    rows=schedule(base)
    assert all((runtime/"motions"/p.name).read_bytes()==p.read_bytes() for p in (base/"motions").glob("*.json"))
    b=previous_video.previous.preview_runtime.render(runtime,rows,scratch,work,cubism,"continuity-v134")
    preview=out/"preview"
    sheet(preview,a,b)
    for f in KEYS:
        board(a[f],b[f],f).save(preview/f"compare-f{f}.jpg",quality=94)
    transition(preview/"elbow-transition.jpg",a,b,range(21,27),(177,229,301,405),"腕の上げ始め")
    transition(preview/"hand-transition.jpg",a,b,range(64,70),(130,207,284,381),"袖と手首")
    path=preview/"v133-v134-wave-ritsu.mp4"
    video(path,voice,a,b)
    check=[]
    for f,box in ((66,(163,221,234,292)),(68,(137,235,207,291))):
        art=rgb(ARTS[f])
        if f==66:
            art=cv2.warpAffine(art,np.float32([[1,0,-2],[0,1,-10]]),(640,960),borderValue=(244,245,248))
        scores=[distance(t[f],art,[box]) for t in (a,b)]
        check.append({"f":f,"motion_s":(f-START)/30,"target_crop":box,
                      "reference_translated_to_wrist":f==66,"edge_distance_px":scores})
    cuffs=[]
    for f in (66,68):
        art=rgb(ARTS[f])
        cuffs.append({"f":f,"edge_distance_px":[distance(t[f],art,[(213,308,277,367)]) for t in (a,b)]})
    wrist_contacts=[]
    for f,(l,t,r,bot) in ((66,(207,295,220,303)),(68,(191,296,205,304))):
        old=a[f,t:bot,l:r]
        new=b[f,t:bot,l:r]
        wrist_contacts.append({"f":f,"box":[l,t,r,bot],"max_rgb_diff":int(np.abs(old.astype(int)-new).max())})
    edited=np.flatnonzero([not np.array_equal(x,y) for x,y in zip(a,b,strict=True)]).tolist()
    from prepare_v131 import skin
    hand_check=[]
    for f in edited:
        old=a[f]
        now=b[f]
        mask=skin(old)
        mask[:191]=False
        mask[470:]=False
        mask[:,273:]=False
        count=int(np.count_nonzero(np.any(old!=now,axis=2)&mask))
        hand_check.append({"f":f,"hand_skin_pixels_changed":count})
    early_crop=(237,290,271,350)
    early=rgb(ARTS[23])
    early_compare={"f":23,"box":early_crop,
        "edge_distance_px":[distance(t[23],early,[early_crop]) for t in (a,b)]}
    result={"hand_pixels":hand_check,"early_boundary":early_compare,"wrist_contact":wrist_contacts,"changed_frames":edited,"frames":len(rows),"preview_frames":END,"fps":30,"motion_inputs_identical":True,
            "feet_identical":all(np.array_equal(x[835:],y[835:]) for x,y in zip(a,b,strict=True)),
            "before_motion_identical":all(np.array_equal(a[f],b[f]) for f in range(START)),
            "after_greeting_identical":all(np.array_equal(a[f],b[f]) for f in range(96,len(b))),
            "motion_adjacent_rgb_difference":curves(a,b),"parts":check,"sleeve":cuffs}
    voice_pcm=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(voice),"-t","3.5","-f","s16le","-"]),"<i2").astype(float)
    clip_pcm=np.frombuffer(subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:a","-f","s16le","-"]),"<i2").astype(float)
    result["audio"]={"starts_at_s":0,"preview_length_s":END/30,
                     "lag_samples":[int(np.correlate(clip_pcm[l-60:l+4800+60],voice_pcm[l:l+4800],mode="valid").argmax())-60
                                    for l in (14400,36000,63000)]}
    result["absolute_canvas_forearm"]=full_body(preview,a,b)
    result["tonal_detail"]=tonal_detail(preview,a,b)
    result["outer_sleeve_unchanged"]=all(np.array_equal(a[f,338:378,204:275],b[f,338:378,204:275]) for f in edited)
    result["elbow_027_unchanged"]=bool(np.array_equal(a[23],b[23]))
    result["elbow_rise_range_unchanged"]=all(np.array_equal(a[f],b[f]) for f in range(20,28))
    write_json(preview/"verification.json",result)


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    for name in ("base","base_work","work","out","voice","cubism"):
        args.add_argument(name,type=Path)
    run(**vars(args.parse_args()))
