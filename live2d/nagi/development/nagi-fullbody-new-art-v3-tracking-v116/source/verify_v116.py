"""Render the v115/v116 comparison with the adopted narration and per-angle overlays."""
import argparse
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import cv2
import numpy as np
from PIL import Image,ImageDraw

from prepare_v116 import DEV,KEYS,REGIONS,BOX,shifted,scores
from verify_v115 import board as previous_board, distance, overlay, rgb, save_rgb
import verify_v115 as previous
from verify_v114 import BG, INK, compare_audio, font, make_video

OLD="nagi-fullbody-new-art-v3-tracking-v115"
NEW="nagi-fullbody-new-art-v3-tracking-v116"
FRAMES=(398,406,415,423,432,445)


def board(before,after,f):
    im=previous_board(before,after,f)
    draw=ImageDraw.Draw(im)
    draw.rectangle((20,56,1400,89),fill=BG)
    draw.rectangle((21,97,270,130),fill=BG)
    draw.rectangle((734,97,1010,130),fill=BG)
    draw.text((25,60),"同一画角　左 v115 ／ 右 v116　波音リツの音声と口形は共通の0秒から",font=font(18),fill=INK)
    draw.text((30,98),"v115 修正前",font=font(24),fill=INK)
    draw.text((741,98),"v116 修正後",font=font(24),fill=INK)
    return im


def metrics(before,after,crop,first,last):
    l,t,r,b=crop
    values=[]
    for frames in (before,after):
        frames=frames[first:last+1,t:b,l:r]
        diffs=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2,3))
        values.append({"p95":round(float(np.percentile(diffs,95)),3),"max":round(float(diffs.max()),3),
                       "max_at_s":round((first+int(diffs.argmax())+1)/30,3)})
    return values


def sheet(path, rows):
    image=Image.new("RGB",(6*220,4*190+72),BG)
    draw=ImageDraw.Draw(image)
    draw.text((10,10),"左へ向いて正面へ戻るまで　原画と v115／v116 の比較",font=font(24),fill=INK)
    draw.text((10,43),"各列は同じ画角　上から 原画、v115と原画、v116と原画、v116　青＝モデル　桃＝原画",font=font(18),fill=INK)
    for i,(f,yaw,art,a,b) in enumerate(rows):
        x=220*i
        draw.text((7+x,74),f"{f/30:.3f} 秒  X {yaw:+.2f}°",font=font(17),fill=INK)
        images=(art,overlay(a,art),overlay(b,art),b)
        for j,im in enumerate(images):
            tile=Image.fromarray(im).crop(BOX).resize((216,169),Image.Resampling.LANCZOS)
            image.paste(tile,(x+2,100+180*j))
    image.save(path,quality=94,optimize=True)


def compare(base,old_work,work,out,voice,cubism):
    cv2.setNumThreads(3)
    # Reuse packaging and rendering so model IDs, curves and crop conventions
    # stay consistent with v115. Do not regenerate the v115 directory.
    previous.OLD,previous.NEW=OLD,NEW
    runtime=previous.package(base,work,out)
    cfg=runtime/f"{NEW}.vtube.json"
    v=previous.read(cfg)
    v["Name"]=previous.read(base/f"{OLD}.vtube.json")["Name"].removesuffix("115")+"116"
    previous.write(cfg,v)
    # The base packager derives the new version name from its constants.
    # Refresh the ZIP entry if an older packager is used.
    archive=out/f"{NEW}-VTS.zip"
    with ZipFile(archive) as z:
        embedded=json.loads(z.read(f"{NEW}/{NEW}.vtube.json"))
    if embedded!=v:
        from zipfile import ZIP_DEFLATED
        with ZipFile(archive,"w",ZIP_DEFLATED,compresslevel=4) as z:
            for file in sorted(runtime.rglob("*")):
                if file.is_file():
                    z.write(file,Path(NEW)/file.relative_to(runtime))
    scratch=work/"compare"
    scratch.mkdir(exist_ok=True)
    inputs=previous.schedule(base)
    assert all((runtime/"motions"/path.name).read_bytes()==path.read_bytes() for path in (base/"motions").glob("*.json"))
    a=np.memmap(old_work/"compare/continuity-v115.rgb",dtype=np.uint8,mode="r").reshape(-1,960,640,3)
    render=previous.previous_video.previous.preview_runtime.render
    b=render(runtime,inputs,scratch,work,cubism,"continuity-v116")
    data=previous.read(base.parent/"art-fit/alignment.json")
    poses={x["frame"]:x for x in data["poses"]}
    offsets={f:dx for f,_,dx in KEYS}
    frames=[]
    results=[]
    preview=out/"preview"
    for f in FRAMES:
        art=rgb(base.parent/"art-fit/registered"/f"f{f:03}.png")
        frames.append((f,poses[f]["yaw"],art,a[f],b[f]))
        rows=[shifted(box,offsets.get(f,23)) for box in REGIONS.values()]
        detail={name:{"edge_distance_px":[distance(rendered,art,[box]) for rendered in (a[f],b[f])],
                      "directional_contour_cost":[round(scores(rendered,art,box,0)[1],3) for rendered in (a[f],b[f])]}
                for name,box in zip(REGIONS,rows,strict=True)}
        results.append({"frame":f,"yaw":poses[f]["yaw"],"edge_distance_px":[distance(t,art,rows) for t in (a[f],b[f])],
                        "parts":detail})
        if f in offsets:
            save_rgb(preview/f"overlay-f{f}.png",np.hstack([overlay(model,art)[52:213,218:424] for model in (a[f],b[f])]))
    sheet(preview/"left-turn-overlay.jpg",frames)
    board(a[423],b[423],423).save(preview/"v115-v116-14-10.jpg",quality=94)
    previous.previous_video.board=board
    path=preview/"v115-v116-ritsu.mp4"
    make_video(path,voice,a,b)
    stats={"frames":len(inputs),"fps":30,"motion_inputs_identical":True,
           "unchanged_before_turn":all(np.array_equal(a[f],b[f]) for f in range(398)),
           "unchanged_after_return":all(np.array_equal(a[f],b[f]) for f in range(446,len(b))),
           "feet_pixels_identical":all(np.array_equal(x[835:],y[835:]) for x,y in zip(a,b,strict=True)),
           "idle_at_end":bool(np.array_equal(b[0],b[-1])),
           "left_turn_frame_delta":metrics(a,b,BOX,398,445),
           "part_comparisons":results,"audio":compare_audio(path,voice)}
    previous.write(preview/"verification.json",stats)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("base","old_work","work","out","voice","cubism"):
        parser.add_argument(field,type=Path)
    compare(**vars(parser.parse_args()))
