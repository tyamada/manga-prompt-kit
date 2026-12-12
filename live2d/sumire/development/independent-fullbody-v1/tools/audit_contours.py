"""Compare the same 631-frame input and copy the previously approved audio stream."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE=Path(__file__).resolve().parents[1]
FPS=24
COUNT=631
SECTIONS=[
    ("wave_enter",3.33,4.69,(85,80,310,540)),
    ("wave_return",6.07,6.79,(95,95,315,535)),
    ("palm_enter",7.28,8.48,(66,180,330,535)),
    ("palm_return",10.13,11.07,(68,171,330,555)),
    ("bow_rise",16.28,16.98,(149,18,485,540)),
    ("weight_transfer",18.73,19.80,(149,14,493,540)),
    ("face_right_to_center",24.35,25.42,(190,18,450,244)),
]
RECOVERY_SECTIONS=[
    ("palm_enter",7.28,8.80,(66,180,330,535)),
    ("bow_rise",15.55,17.04,(90,18,550,810)),
]
TITLES=[(0,3.32,"名乗り"),(3.32,7.28,"あいさつ  /  指先・袖"),(7.28,11.06,"説明  /  掌と袖口"),
        (11.06,17.12,"おじぎ  /  起き上がりの髪・袖"),(17.12,21.55,"重心移動  /  輪郭と接地"),
        (21.55,26.30,"顔向き  /  髪と眼鏡")]
BG=np.array([248,246,250],dtype=np.uint8)

def read(folder,i):
    return np.asarray(Image.open(folder/f"frame-{i:04d}.png").convert("RGB"))

def edge_info(a,b,rect):
    l,t,r,down=rect
    pa=a[t:down,l:r]
    pb=b[t:down,l:r]
    delta=np.max(np.abs(pa.astype(np.int16)-pb),axis=2)
    edge_a=cv2.Canny(cv2.cvtColor(pa,cv2.COLOR_RGB2GRAY),35,85)
    edge_b=cv2.Canny(cv2.cvtColor(pb,cv2.COLOR_RGB2GRAY),35,85)
    halo=cv2.dilate(edge_a|edge_b,np.ones((5,5),np.uint8))
    bilateral=int(((delta>20)&(halo>0)).sum())
    fg_a=np.max(np.abs(pa.astype(np.int16)-BG),axis=2)>35
    fg_b=np.max(np.abs(pb.astype(np.int16)-BG),axis=2)>35
    return bilateral,int(np.logical_xor(fg_a,fg_b).sum())

def audit(old,new,out,sections,stem,baseline_commit):
    files=[len(list(p.glob("frame-*.png"))) for p in (old,new)]
    assert files==[COUNT,COUNT],files
    begin=[read(p,0) for p in (old,new)]
    ended=[read(p,COUNT-1) for p in (old,new)]
    assert np.array_equal(begin[0],begin[1])
    assert all(np.array_equal(a,b) for a,b in zip(begin,ended))
    assert np.array_equal(ended[0],ended[1])
    baseline=begin[0][855:940,210:432]
    tables={k:[[],[]] for k,*_ in sections}
    previous=begin
    stills=[]
    body_returns={}
    audits_at=[7.00,11.12,17.04,21.46,26.25]
    for i in range(COUNT):
        pair=[read(p,i) for p in (old,new)]
        t=i/FPS
        for a in pair:
            assert np.array_equal(a[855:940,210:432],baseline),(i,"shoe pixels changed")
        for check in audits_at:
            if i==round(check*FPS):
                roi=(slice(238,830),slice(100,562))
                assert np.array_equal(pair[1][roi],begin[1][roi]),(i,"not back to body rest")
                body_returns[str(i)]=round(t,4)
        for name,s,e,rect in sections:
            if s<=t<=e:
                for variant,(a,b) in enumerate(zip(previous,pair)):
                    tables[name][variant].append((i,*edge_info(a,b,rect)))
        previous=pair
    rows=[]
    metrics={}
    for name,s,e,rect in sections:
        stages=tables[name]
        old1,new1=[[[v[1],v[2]] for v in seq] for seq in stages]
        a=np.asarray(old1)
        b=np.asarray(new1)
        stats={"window_s":[s,e],"roi":rect,"frames_evaluated":len(a),
               "edge_change_mean_before_after":[round(float(a[:,0].mean()),1),round(float(b[:,0].mean()),1)],
               "edge_change_p90_before_after":[round(float(np.percentile(a[:,0],90)),1),round(float(np.percentile(b[:,0],90)),1)],
               "edge_change_max_before_after":[int(a[:,0].max()),int(b[:,0].max())],
               "silhouette_change_max_before_after":[int(a[:,1].max()),int(b[:,1].max())]}
        metrics[name]=stats
        for before,after in zip(*stages):
            rows.append((name,before[0],round(before[0]/FPS,4),before[1],after[1],before[2],after[2]))
        peak_before=max(stages[0],key=lambda row:row[1])[0]
        stills.append((name,peak_before,rect))
        if stem=="transition-round2":
            peak_after=max(stages[1],key=lambda row:row[1])[0]
            if peak_before!=peak_after:
                stills.append((name,peak_after,rect))
    (out/f"{stem}-results.json").write_text(json.dumps({
        "baseline_commit":baseline_commit,
        "fps":FPS,"frames":COUNT,"shoe_roi":[210,855,432,940],
        "changed_shoe_frames_before_after":[0,0],"exact_initial_and_final_match":True,
        "body_return_frames":body_returns,"comparison":metrics},indent=2)+"\n",encoding="utf-8")
    with (out/f"{stem}-frames.tsv").open("w",encoding="utf-8",newline="") as f:
        writer=csv.writer(f,delimiter="\t",lineterminator="\n")
        writer.writerow(("section","frame","time_s","edge_before","edge_after","silhouette_before","silhouette_after"))
        writer.writerows(rows)

    montage=Image.new("RGB",(1000,len(stills)*220),"#eee8f3")
    draw=ImageDraw.Draw(montage)
    for row,(name,i,rect) in enumerate(stills):
        y=row*220
        draw.text((9,y+4),f"{name}  |  {i/FPS:.3f}s    before / after",fill="#3d2749")
        l,t,r,b=rect
        side=max(r-l,b-t)
        cx=(l+r)//2
        cy=(t+b)//2
        box=(max(0,cx-side//2),max(0,cy-side//2),min(640,cx+side//2),min(986,cy+side//2))
        for col,(folder,idx) in enumerate(((old,i-1),(old,i),(new,i-1),(new,i))):
            tile=Image.fromarray(read(folder,idx)).crop(box)
            tile.thumbnail((230,193),Image.Resampling.LANCZOS)
            montage.paste(tile,(col*250+(250-tile.width)//2,y+22))
    montage.save(out/f"{stem}-before-after.jpg",quality=94,subsampling=0)
    print(json.dumps(metrics,indent=2))

def encode(old,new,prior,result,work,check,baseline_commit):
    def text(key,value,size,x,y,extra=""):
        (work/(key+".txt")).write_text(value,encoding="utf-8")
        return (f"drawtext=fontfile='C\\:/Windows/Fonts/YuGothB.ttc':textfile={key}.txt:"
                f"fontsize={size}:fontcolor=0x493553:x={x}:y={y}{extra}")
    filters=("[0:v]scale=446:686:flags=lanczos[a];[1:v]scale=446:686:flags=lanczos[b];"
             "[a][b]hstack,pad=920:788:14:53:color=0xF8F6FA,"
             "drawbox=x=459:y=53:w=2:h=676:color=0xCEBFD7:t=fill,")
    titles=[text("before-title","補間修正前  /  "+baseline_commit[:7],25,"230-tw/2",15),
            text("after-title","補間修正後",25,"690-tw/2",15),
            text("audio-credit","VOICEVOX:雨晴はう（ノーマル）  /  © こまいろ日和",16,"(w-tw)/2",766)]
    for i,(a,b,label) in enumerate(TITLES):
        titles.append(text("caption-"+str(i),label,22,"(w-tw)/2",733,
                           f":enable='gte(t,{a})*lt(t,{b})'"))
    subprocess.run(["ffmpeg","-hide_banner","-y","-loglevel","error","-framerate","24","-i",str(old/"frame-%04d.png"),
        "-framerate","24","-i",str(new/"frame-%04d.png"),"-i",str(prior),"-filter_complex_threads","2",
        "-filter_complex",filters+",".join(titles)+"[output]","-map","[output]","-map","2:a:0",
        "-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p","-c:a","copy",
        "-movflags","+faststart",str(result)],cwd=work,check=True)
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(result),"-f","null","-"],check=True)
    def audio_hash(path):
        raw=subprocess.check_output(["ffmpeg","-v","error","-i",str(path),"-map","0:a:0","-c:a","copy","-f","adts","-"])
        return hashlib.sha256(raw).hexdigest()
    before,after=audio_hash(prior),audio_hash(result)
    assert before==after
    record=json.loads(check.read_text(encoding="utf-8"))
    record["same_aac_audio_sha256"]=after
    check.write_text(json.dumps(record,indent=2)+"\n",encoding="utf-8")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("before",type=Path)
    parser.add_argument("after",type=Path)
    parser.add_argument("--repeat",action="store_true",help="Compare the palm entrance and bow recovery against the first revision")
    args=parser.parse_args()
    before,after=args.before.resolve(),args.after.resolve()
    if args.repeat:
        sections=RECOVERY_SECTIONS
        stem="transition-round2"
        commit="abe8b7449b68f9268ea041d205145e74baab3ca5"
        prior="sumire-contour-before-after-voiced.mp4"
        result="sumire-palm-and-bow-before-after-voiced.mp4"
    else:
        sections=SECTIONS
        stem="contour"
        commit="2ce203f8235d10f3e8d46b2b03455e2b14b9d306"
        prior="sumire-v14-independent-v1-voiced-comparison.mp4"
        result="sumire-contour-before-after-voiced.mp4"
    verification=HERE/"verification"
    preview=HERE/"preview"
    audit(before,after,verification,sections,stem,commit)
    encode(before,after,preview/prior,preview/result,after.parent,verification/f"{stem}-results.json",commit)
