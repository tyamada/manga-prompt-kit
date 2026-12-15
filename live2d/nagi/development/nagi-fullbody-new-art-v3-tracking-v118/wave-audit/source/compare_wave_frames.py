"""Make an 82-frame visual audit of v118 greeting against existing production art."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw

DEV=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v116/art-audit/source"))
from compare_v116 import BG, BODY, INK, fit, diff, overlay, refs_for, text

MODEL=DEV/"nagi-fullbody-new-art-v3-tracking-v118"
FPS=30
START=15
SIZE=(1440,780)
ARM=(63,173,337,506)
PARTS={
    "肩・上腕袖":(223,183,322,337),
    "ひじ・袖脇の後ろ髪":(164,265,296,424),
    "前腕袖・袖口":(86,258,271,422),
    "手・指先":(75,189,239,459),
}
TIMED_REFERENCE_FRAMES={23,51,60,66,68,72,78,84,90}
POSE_REFERENCE_FRAMES={44,61}
MARKS={8,29,36,51,52,53,57,63,75}


def short(frame):
    return f"{(frame-START)/30:.3f}秒"


def load_rgb(path):
    return np.memmap(path,dtype=np.uint8,mode="r").reshape(-1,960,640,3)


def tile(page,img,box,x,y,w,h):
    picture=fit(img,box,w,h)
    page.paste(picture,(x+(w-picture.width)//2,y+(h-picture.height)//2))


def panel(frame,model,left,right,ref,kind,selector):
    page=Image.new("RGB",SIZE,BG)
    draw=ImageDraw.Draw(page)
    text(draw,(23,12),f"瀬尾凪 v118　あいさつ　動作 {short(frame)}   F{frame-START:03}",28)
    text(draw,(24,50),f"通し {frame/30:.3f}秒（F{frame:03}）　作画番号 {selector}　30 fps",17)
    text(draw,(24,76),kind,17)
    if left[0]==right[0]:
        columns=((left[2],"対応する原画",left[1],BODY),(model,"v118",f"実際の描画 {short(frame)}",BODY),
                 (ref[2],"原画の腕の拡大",ref[1],ARM),(overlay(ref[2],model,True),"腕の重ね合わせ","青緑＝原画　桃＝モデル",ARM))
    else:
        columns=((left[2],"前の原画",f"{short(left[0])} {left[1]}",BODY),(model,"v118",f"実際の描画 {short(frame)}",BODY),
                 (right[2],"後の原画",f"{short(right[0])} {right[1]}",BODY),
                 (overlay(ref[2],model,True),"参考重ね合わせ",f"近いほうの原画 {short(ref[0])}",ARM))
    for i,(image,label,description,box) in enumerate(columns):
        x=21+354*i
        text(draw,(x,112),label,20)
        text(draw,(x,141),description,14)
        tile(page,image,box,x,164,345,571)
    text(draw,(23,748),"瀬尾凪 / こまいろ日和 / CC BY 4.0　原画とモデルは共通の640 × 960 pxキャンバスに配置",15)
    return page


def report_row(frame,params,model,left,right,ref,alternates,before):
    def shoe(im,l,r):
        block=im[839:939,l:r].astype(np.int16)
        foreground=np.max(np.abs(block-[244,245,248]),axis=-1)>25
        ys,xs=np.where(foreground)
        floor=ys.max()
        return [round(float(np.median(xs[ys>=floor-2]))+l,2),int(floor+839)]
    if left[0]!=right[0]:
        label="前後原画を参照"
    elif frame in TIMED_REFERENCE_FRAMES:
        label="同時刻の原画"
    elif frame in POSE_REFERENCE_FRAMES:
        label="既存の姿勢基準"
    else:
        label="待機原画"
    core=np.asarray(model)
    bounds=core[ARM[1]:ARM[3],ARM[0]:ARM[2]]
    prior=before[ARM[1]:ARM[3],ARM[0]:ARM[2]]
    return {
        "frame":frame-START,"continuity_frame":frame,"s":round((frame-START)/30,4),"reference_kind":label,
        "selector":int(round(params[0])),"before_art_frame":left[0]-START,"after_art_frame":right[0]-START,
        "reference_frame":ref[0]-START,"reference_source":Path(ref[3]).as_posix(),
        "alternate_sources":[Path(x[3]).as_posix() for x in alternates],
        "edge_metrics":diff(ref[2],model,PARTS) if left[0]==right[0] else None,
        "previous_frame_arm_rgb_mean_change":round(float(np.abs(bounds.astype(np.int16)-prior).mean()),3),
        "shoe_anchors":[shoe(core,228,321),shoe(core,321,413)],
    }


def write_csv(path,records):
    with path.open("w",newline="",encoding="utf-8-sig") as out:
        writer=csv.writer(out)
        writer.writerow(["動作フレーム","動作秒","通しフレーム","参照の種類","前の原画","後の原画",
                         "肩・上腕袖 px","ひじ・後ろ髪 px","前腕袖・袖口 px","手・指先 px",
                         "前フレームからの腕周辺の画素変化","左靴底 y","右靴底 y","原画の場所"])
        for r in records:
            metrics=[r["edge_metrics"][part]["edge_mean_px"] if r["edge_metrics"] else "" for part in PARTS]
            writer.writerow([r["frame"],r["s"],r["continuity_frame"],r["reference_kind"],
               r["before_art_frame"],r["after_art_frame"],*metrics,r["previous_frame_arm_rgb_mean_change"],
               r["shoe_anchors"][0][1],r["shoe_anchors"][1][1],r["reference_source"]])


def html(path,records):
    buttons=" ".join(f'<button type="button" data-frame="{n}">{n/30:.3f}秒</button>' for n in sorted(MARKS))
    data=json.dumps(records,ensure_ascii=False).replace("</","<\\/")
    page="""<!doctype html>
<html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>瀬尾凪 v118｜あいさつの全コマ比較</title>
<style>
:root{color-scheme:light;background:#eef1f5;color:#172b41;font:16px/1.5 system-ui,sans-serif}
body{margin:0 auto;padding:20px;max-width:1500px}h1{font-size:1.5rem;margin:0 0 10px}
p{margin:7px 0}button,input{font:inherit}button{padding:4px 10px;color:#172b41;cursor:pointer}
nav{display:flex;gap:10px;align-items:center;flex-wrap:wrap}input{flex:1;min-width:150px}
img{width:100%;height:auto;border:1px solid #cad3dc;margin-top:12px}
small{font-size:.9rem}.markers{display:flex;flex-wrap:wrap;gap:5px}
</style>
<h1>瀬尾凪 v118｜あいさつの全82コマ比較</h1>
<nav aria-label="フレーム操作"><button id="prev">前のコマ</button><input id="frame" type="range" min="0" max="81" value="51" aria-label="動作フレーム"><button id="next">次のコマ</button></nav>
<p id="status" aria-live="polite"></p>
<p class="markers">BUTTONS</p>
<p><small>左右キーでもコマを移動できます。同時刻の原画がないコマは、前後の原画との比較です。</small></p>
<img id="image" width="1440" height="780" src="frames/f051.jpg" alt="あいさつの原画とv118の比較">
<p id="measure"></p>
<p><a href="README.md">比較結果</a> · <a href="frames.csv">全コマの比較表（CSV）</a> · <a href="wave-frame-audit.mp4">通し比較動画</a></p>
<script id="records" type="application/json">DATA</script>
<script>
const records=JSON.parse(document.getElementById('records').textContent);
const slider=document.getElementById('frame'), status=document.getElementById('status'), image=document.getElementById('image');
const measure=document.getElementById('measure');
function show(next) {
  const i=Math.max(0, Math.min(records.length-1,Number(next)));
  slider.value=i;
  const r=records[i];
  image.src='frames/f'+String(i).padStart(3,'0')+'.jpg';
  image.alt=r.s.toFixed(3)+'秒　'+r.reference_kind+'とv118の比較';
  status.textContent='動作 '+r.s.toFixed(3)+'秒 ／ '+(i+1)+' / '+records.length+'コマ　'+r.reference_kind;
  measure.textContent=r.edge_metrics ? Object.entries(r.edge_metrics).map(([part,v])=>part+' '+(v.edge_mean_px??'—')+' px').join('　') :
    '前後の原画の間のコマです。描線距離は時刻・姿勢の基準が対応するコマで計測しています。';
}
slider.addEventListener('input',()=>show(slider.value));
document.getElementById('prev').onclick=()=>show(+slider.value-1);
document.getElementById('next').onclick=()=>show(+slider.value+1);
document.querySelectorAll('[data-frame]').forEach(b=>b.onclick=()=>show(b.dataset.frame));
document.addEventListener('keydown',event=>{
  if (event.target===slider) return;
  if (event.key==='ArrowLeft'||event.key==='ArrowRight'){
    event.preventDefault();
    show(+slider.value+(event.key==='ArrowRight'?1:-1));
  }
});
show(slider.value);
</script></html>
"""
    path.write_text(page.replace("BUTTONS",buttons).replace("DATA",data),encoding="utf-8")


def detail_sheet(out,frames,references):
    picks=(23,44,51,66,67,68,72,84,90,96)
    width=1440
    height=60+267*((len(picks)+1)//2)+28
    page=Image.new("RGB",(width,height),BG)
    draw=ImageDraw.Draw(page)
    text(draw,(16,7),"瀬尾凪 v118　あいさつの主要コマ",24)
    text(draw,(16,36),"左＝原画　中央＝v118　右＝重ね合わせ（青緑＝原画　桃＝モデル）",16)
    for i,f in enumerate(picks):
        top=65+267*(i//2)
        x=15+718*(i%2)
        ref=references[f]
        model=Image.fromarray(frames[f])
        note=short(f) if ref[0]==f else f"{short(f)} ／ 参照 {short(ref[0])}"
        text(draw,(x,top),note,18)
        for j,img in enumerate((ref[2],model,overlay(ref[2],model,True))):
            tile(page,img,ARM,x+237*j,top+26,232,231)
    text(draw,(15,height-25),"瀬尾凪 / こまいろ日和 / CC BY 4.0",14)
    page.save(out,quality=93,subsampling=0)


def transitions(out,sequence):
    rows=((4,10),(41,47),(55,61))
    image=Image.new("RGB",(1314,682),BG)
    pen=ImageDraw.Draw(image)
    text(pen,(12,5),"腕の動きと袖脇の髪　連続コマで確認",24)
    text(pen,(12,34),"v118の描画　上＝上げ始め　中央＝手振り前　下＝腕を戻す途中",16)
    for j,(first,end) in enumerate(rows):
        for i,f in enumerate(range(first,end)):
            x,y=9+217*i,59+197*j
            text(pen,(x+9,y),f"F{f:03}  {f/30:.3f}秒",16)
            tile(image,Image.fromarray(sequence[f+START]),(64,174,335,470),x,y+23,205,171)
    text(pen,(13,651),"瀬尾凪 / こまいろ日和 / CC BY 4.0",15)
    image.save(out,quality=92,subsampling=0)


def compare(build,registered,out,voice):
    cv2.setNumThreads(2)
    frames_dir=out/"frames"
    frames_dir.mkdir(parents=True,exist_ok=True)
    sequence=load_rgb(build/"compare/continuity-v118.rgb")
    params=np.loadtxt(build/"compare/continuity-v118.csv",delimiter=",")
    motion=json.loads((MODEL/"runtime/motions/wave.motion3.json").read_text(encoding="utf-8"))
    end=START+round(motion["Meta"]["Duration"]*FPS)
    items=[x for x in refs_for("wave",registered) if START<=x[0]<=end]
    idle=items[0]
    # The final stand uses the same awaiting artwork as the first frame.
    items.append((end,*idle[1:]))
    sources={}
    for item in items:
        sources.setdefault(item[0],[]).append(item)
    records,references=[],{}
    for f in range(START,end+1):
        reach=min(key for key in sources if key>=f)
        prev=max(key for key in sources if key<=f)
        left,right=sources[prev][0],sources[reach][0]
        ref=left if f-prev<=reach-f else right
        references[f]=ref
        stage=Image.fromarray(sequence[f])
        record=report_row(f,params[f],stage,left,right,ref,sources.get(f,[])[1:],sequence[max(START,f-1)])
        records.append(record)
        panel(f,stage,left,right,ref,record["reference_kind"],record["selector"]).save(
            frames_dir/f"f{f-START:03}.jpg",quality=91,subsampling=0)
    report={"model":"v118","model_commit":"25de9e1","fps":FPS,"frames":len(records),
        "same_time_art_frames":len(TIMED_REFERENCE_FRAMES),"fixed_pose_frames":len(POSE_REFERENCE_FRAMES),
        "standing_reference_frames":2,"measurements":records}
    (out/"frames.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    write_csv(out/"frames.csv",records)
    html(out/"index.html",records)
    detail_sheet(out/"highlights.jpg",sequence,references)
    transitions(out/"transitions.jpg",sequence)
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","30","-i",str(frames_dir/"f%03d.jpg"),
        "-ss","0.5","-i",str(voice),"-map","0:v","-map","1:a","-shortest","-c:v","libx264",
        "-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",
        str(out/"wave-frame-audit.mp4")],check=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("build","registered","out","voice"):
        parser.add_argument(field,type=Path)
    compare(**vars(parser.parse_args()))
