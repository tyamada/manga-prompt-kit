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
BOW_CONTACT_SECTIONS=[
    ("right_hand_and_hem",16.29,16.92,(180,436,410,592)),
    ("knees_and_socks",15.55,17.04,(218,570,420,855)),
]
SLEEVE_SKIRT_SECTIONS=[
    ("wave_right_sleeve",4.00,6.63,(147,214,272,505)),
    ("palm_right_sleeve",7.70,10.88,(145,214,283,505)),
    ("weight_shift_skirt",17.16,21.38,(197,392,435,562)),
]
BOW_HAND_EDGE_SECTIONS=[
    ("outside_right_hand",14.55,15.84,(210,381,312,532)),
    ("outside_left_hand",14.55,15.84,(327,381,429,532)),
]
ARM_HEM_SECTIONS=[
    ("wave_arm",3.46,6.70,(115,82,300,519)),
    ("palm_arm",7.40,10.94,(53,180,288,538)),
    ("bow_hem",14.16,17.04,(195,412,447,558)),
    ("weight_hem",17.16,21.38,(195,412,447,558)),
]
ARM_CONTINUITY_SECTIONS=[
    ("wave_lift",3.70,4.23,(113,123,308,522)),
    ("wave_return",5.74,6.25,(110,83,307,507)),
    ("palm_return",9.74,10.32,(63,211,308,545)),
]
WRIST_FINGER_SECTIONS=[
    ("wave_hand",3.33,6.80,(103,75,285,543)),
    ("palm_wrist",7.29,11.04,(55,198,313,570)),
]
LEG_ROWS=(590,625,670,750,805)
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

def measure_legs(frame):
    sample=frame[np.asarray(LEG_ROWS),220:420].astype(np.int16)
    paint=np.max(np.abs(sample-BG),axis=2)>24
    borders=[]
    for row in paint:
        for start,stop in ((0,100),(100,200)):
            columns=np.flatnonzero(row[start:stop])+start+220
            assert len(columns)>20,columns
            borders.extend((int(columns[0]),int(columns[-1])))
    # Median of interior columns avoids the sock rim, the knee ink and the
    # antialiased outer pixels when finding the height of each sock opening.
    socks=[]
    for x0,x1 in ((270,288),(350,368)):
        band=frame[665:750,x0:x1].astype(np.int16)
        navy=((band[:,:,0]<130)&(band[:,:,2]-band[:,:,0]>10)).mean(axis=1)>.65
        rows=np.flatnonzero(np.convolve(navy.astype(int),np.ones(6,dtype=int),mode="valid")==6)
        assert len(rows)>0
        socks.append(int(rows[0]+665))
    return borders,socks

def bow_side_fragments(frame):
    mask=np.uint8(np.max(np.abs(frame.astype(np.int16)-BG),axis=2)>14)
    count,_,stats,centers=cv2.connectedComponentsWithStats(mask,8)
    return [int(stats[i,cv2.CC_STAT_AREA]) for i in range(1,count)
            if 3<=stats[i,cv2.CC_STAT_AREA]<=150 and 365<centers[i,1]<458
            and (195<centers[i,0]<246 or 400<centers[i,0]<450)]

def skirt_hem(frame):
    area=frame[416:552,190:448].astype(np.int16)
    r,g,b=area.transpose(2,0,1)
    navy=(r<108)&(b-r>10)&(b-g>8)
    edges=np.where(navy,np.arange(416,552)[:,None],0).max(axis=0)
    columns=np.flatnonzero(navy.sum(axis=0)>12)
    assert len(columns)>70,columns
    start,stop=columns[0],columns[-1]
    samples=[]
    for a,b in ((.10,.19),(.46,.54),(.81,.90)):
        part=edges[round(start+a*(stop-start)):round(start+b*(stop-start))]
        visible=part[part>0]
        samples.append(int(np.median(visible)) if len(visible)>=4 else None)
    return samples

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
    leg_rows=[]
    fragments={}
    hem_rows=[]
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
        if stem=="bow-contact" and 15.55<=t<=17.04:
            leg_rows.append((i,*map(measure_legs,pair)))
        if stem=="bow-hand-edge" and i in (359,360,364,370):
            before_fragments,after_fragments=map(bow_side_fragments,pair)
            assert not after_fragments,(i,after_fragments)
            fragments[str(i)]={"time_s":round(t,4),"areas_before_after":[before_fragments,after_fragments]}
        if stem=="arm-hem" and 338<=i<=515:
            hem_rows.append((i,*map(skirt_hem,pair)))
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
        if stem in ("transition-round2","bow-contact","sleeve-skirt","bow-hand-edge","arm-hem","arm-continuity","wrist-fingers"):
            peak_after=max(stages[1],key=lambda row:row[1])[0]
            if peak_before!=peak_after:
                stills.append((name,peak_after,rect))
        if stem=="bow-contact" and name=="right_hand_and_hem":
            stills.append((name,398,rect))
        if stem=="bow-hand-edge":
            stills.append((name,360,rect))
        if stem=="arm-hem":
            lookup={"wave_arm":96,"palm_arm":203,"bow_hem":371,"weight_hem":446}
            stills.append((name,lookup[name],rect))
        if stem=="arm-continuity":
            lookup={"wave_lift":95,"wave_return":144,"palm_return":242}
            stills.append((name,lookup[name],rect))
        if stem=="wrist-fingers":
            lookup={"wave_hand":119,"palm_wrist":262}
            stills.append((name,lookup[name],rect))
    report={
        "baseline_commit":baseline_commit,
        "fps":FPS,"frames":COUNT,"shoe_roi":[210,855,432,940],
        "changed_shoe_frames_before_after":[0,0],"exact_initial_and_final_match":True,
        "body_return_frames":body_returns,"comparison":metrics}
    if fragments:
        report["detached_fragments"]=fragments
    if hem_rows:
        report["hem_samples"]={}
        for i,a,b in hem_rows:
            if i in (338,346,356,371,387,409,446,486,515):
                report["hem_samples"][str(i)]={"time_s":round(i/FPS,4),"y_before_after":[a,b]}
        with (out/"arm-hem-height.tsv").open("w",encoding="utf-8",newline="") as f:
            writer=csv.writer(f,delimiter="\t",lineterminator="\n")
            writer.writerow(("frame","time_s","old_screen_left","old_center","old_screen_right",
                             "new_screen_left","new_center","new_screen_right"))
            writer.writerows((i,round(i/FPS,4),*a,*b) for i,a,b in hem_rows)
    if leg_rows:
        leg_stats=[]
        for variant in (1,2):
            edges=np.array([row[variant][0] for row in leg_rows])
            socks=np.array([row[variant][1] for row in leg_rows])
            leg_stats.append({
                "largest_adjacent_edge_step_px":int(np.abs(np.diff(edges,axis=0)).max()),
                "largest_adjacent_width_step_px":int(np.abs(np.diff(edges[:,1::2]-edges[:,::2],axis=0)).max()),
                "largest_adjacent_sock_top_step_px":int(np.abs(np.diff(socks,axis=0)).max()),
                "sock_top_peak_to_peak_right_left_px":np.ptp(socks,axis=0).tolist(),
            })
        report["leg_geometry"]={"rows_y":LEG_ROWS,"before":leg_stats[0],"after":leg_stats[1]}
        with (out/"bow-contact-legs.tsv").open("w",encoding="utf-8",newline="") as f:
            writer=csv.writer(f,delimiter="\t",lineterminator="\n")
            fields=[f"{side}_{edge}_at_y{y}" for y in LEG_ROWS
                    for side in ("right","left") for edge in ("left_edge","right_edge")]
            fields+=["right_sock_top_y","left_sock_top_y"]
            writer.writerow(["frame","time_s",*(f"{variant}_{name}" for variant in ("before","after") for name in fields)])
            writer.writerows([i,round(i/FPS,4),*a[0],*a[1],*b[0],*b[1]] for i,a,b in leg_rows)
        print(json.dumps(report["leg_geometry"],indent=2))
    (out/f"{stem}-results.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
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
    revision=parser.add_mutually_exclusive_group()
    revision.add_argument("--repeat",action="store_true",help="Compare the palm entrance and bow recovery against the first revision")
    revision.add_argument("--bow-contact",action="store_true",help="Measure the cuff, hem and planted legs in the bow")
    revision.add_argument("--sleeve-skirt",action="store_true",help="Compare the right sleeve and weight-shift skirt")
    revision.add_argument("--bow-hand-edge",action="store_true",help="Compare both cuff and skirt boundaries during the bow")
    revision.add_argument("--arm-hem",action="store_true",help="Compare arm contours and skirt hem heights")
    revision.add_argument("--arm-continuity",action="store_true",help="Compare the three reported arm transitions")
    revision.add_argument("--wrist-fingers",action="store_true",help="Compare the hand outline and the cuff seam")
    args=parser.parse_args()
    before,after=args.before.resolve(),args.after.resolve()
    if args.wrist_fingers:
        sections=WRIST_FINGER_SECTIONS
        stem="wrist-fingers"
        commit="06c8bc74394bb7546ee738a5748b1c2fade69693"
        prior="sumire-arm-continuity-before-after-voiced.mp4"
        result="sumire-wrist-fingers-before-after-voiced.mp4"
    elif args.arm_continuity:
        sections=ARM_CONTINUITY_SECTIONS
        stem="arm-continuity"
        commit="e8e642b936b3f02f1bddbb65589c11f4044459c8"
        prior="sumire-arm-hem-before-after-voiced.mp4"
        result="sumire-arm-continuity-before-after-voiced.mp4"
    elif args.arm_hem:
        sections=ARM_HEM_SECTIONS
        stem="arm-hem"
        commit="f0f6eda716c75dd09945f2837e36a3049afe3b92"
        prior="sumire-bow-hand-edge-before-after-voiced.mp4"
        result="sumire-arm-hem-before-after-voiced.mp4"
    elif args.bow_hand_edge:
        sections=BOW_HAND_EDGE_SECTIONS
        stem="bow-hand-edge"
        commit="5bc7da23df399860844bf411ccf6a3387e492cf5"
        prior="sumire-sleeve-skirt-before-after-voiced.mp4"
        result="sumire-bow-hand-edge-before-after-voiced.mp4"
    elif args.sleeve_skirt:
        sections=SLEEVE_SKIRT_SECTIONS
        stem="sleeve-skirt"
        commit="753b87a406f4d26594117283913bfbdc810f20d4"
        prior="sumire-bow-contact-before-after-voiced.mp4"
        result="sumire-sleeve-skirt-before-after-voiced.mp4"
    elif args.bow_contact:
        sections=BOW_CONTACT_SECTIONS
        stem="bow-contact"
        commit="2a8f260b09d697133e9ab920044202be511b4790"
        prior="sumire-palm-and-bow-before-after-voiced.mp4"
        result="sumire-bow-contact-before-after-voiced.mp4"
    elif args.repeat:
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
