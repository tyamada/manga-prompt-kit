"""Measure the visible right upper sleeve in the setting image, original art and Core."""
import csv
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"verification"
SETTING=ROOT/"../../v03-full-body-draft/sumire-full-body-front-draft.png"
SCALE=972/1445
BG=(248,246,250)
AXES={
    "setting":((396,365),(349,541),SCALE),
    "original":((186,222),(154,340),1),
    "core":((186,222),(154,340),1),
}
LEVELS=(.18,.33,.50,.65,.78,.90)
# Visible outer/inner edge readings at the section guides, in normalized pixels.
# The sleeve meets the vest in the upper rows. In the lower rows a gap defines
# the inside edge. A dark crease inside the sleeve does not count as an edge.
BOUNDS={
    "setting":((-11.75,15.75),(-11.75,24.25),(-12.50,33.25),(-13.00,37.75),(-14.50,34.50),(-14.00,32.75)),
    "original":((-16.25,11.75),(-16.50,18.50),(-16.00,26.25),(-18.25,30.50),(-19.00,29.50),(-19.25,28)),
    "core":((-16.25,11.75),(-16.50,18.50),(-16.00,26.25),(-18.25,30.50),(-19.00,29.50),(-19.25,28)),
}
LUMA=np.array([.2126,.7152,.0722])

def flat(im):
    base=Image.new("RGBA",im.size,(*BG,255))
    base.alpha_composite(im.convert("RGBA"))
    return base.convert("RGB")

def guides(name):
    shoulder,elbow,scale=AXES[name]
    s,e=np.array(shoulder),np.array(elbow)
    dx,dy=e-s
    perpendicular=np.array((dy,-dx))/np.linalg.norm(e-s)/scale
    for t,(left,right) in zip(LEVELS,BOUNDS[name]):
        pos=s+t*(e-s)
        yield t,pos,perpendicular,left,right

def compose_sections(panels):
    sheet=Image.new("RGB",(3*280,460),"#f8f6fa")
    draw=ImageDraw.Draw(sheet)
    for col,(key,title,im) in enumerate(panels):
        s,_,scale=AXES[key]
        xmin,ymin=int(s[0]-57/scale),int(s[1]-22/scale)
        xmax,ymax=xmin+round(140/scale),ymin+round(204/scale)
        crop=flat(im).crop((xmin,ymin,xmax,ymax)).resize((280,408),Image.Resampling.LANCZOS)
        x0=col*280
        sheet.paste(crop,(x0,31))
        draw.text((x0+14,10),title,fill="#252f47")
        def pos(p):
            return (x0+(p[0]-xmin)*280/(xmax-xmin),31+(p[1]-ymin)*408/(ymax-ymin))
        for t,middle,normal,left,right in guides(key):
            a,b=pos(middle+normal*left),pos(middle+normal*right)
            draw.line((a,b),fill="#00877b",width=2)
            for x,y in (a,b):
                draw.ellipse((x-3,y-3,x+3,y+3),fill="#bd3b6b")
            draw.text((a[0]-22,a[1]-12),f"{t:.2f}",fill="#1e5e69")
    sheet.save(OUT/"upper-arm-sleeve-sections.png")

def sections(panels):
    rows=[]
    pool={}
    for key,_,im in panels:
        rgb=np.asarray(im.convert("RGB"))
        sample_grid=[]
        for t,center,normal,left,right in guides(key):
            sample=[]
            for along in (-1.5,0,1.5):
                s,e,_=AXES[key]
                tangent=np.array(e)-np.array(s)
                tangent=tangent/np.linalg.norm(tangent)/AXES[key][2]
                for off in np.linspace(left+3,right-3,75):
                    p=center+off*normal+along*tangent
                    x,y=np.rint(p).astype(int)
                    sample.append((x,y))
            xy=np.unique(sample,axis=0)
            colors=rgb[xy[:,1],xy[:,0]]
            luma=colors@LUMA
            sample_grid.extend(luma.tolist())
            med=np.median(colors,axis=0)
            rows.append((key,t,left,right,right-left,*med,np.median(luma),np.percentile(luma,10)))
        pool[key]=(float(np.median(sample_grid)),float(np.percentile(sample_grid,10)))
    with (OUT/"upper-arm-sleeve-sections.csv").open("w",newline="",encoding="utf8") as output:
        writer=csv.writer(output,lineterminator="\n")
        writer.writerow(("image","distance_along_shoulder_to_elbow","outer_edge_from_axis_px",
            "inner_edge_from_axis_px","visible_span_px","median_red","median_green","median_blue",
            "median_luma","p10_luma"))
        writer.writerows(tuple(round(float(x),3) if not isinstance(x,str) else x for x in row) for row in rows)
    return pool

def elbow(original,parts,rest,frames):
    box=(138,322,186,384)
    sheet=Image.new("RGB",(768,294),"#f8f6fa")
    draw=ImageDraw.Draw(sheet)
    old=flat(original).crop(box)
    mesh=flat(parts).crop(box)
    core=rest.crop(box)
    x=np.asarray(old).astype(np.int16)
    y=np.asarray(core).astype(np.int16)
    heat=np.max(np.abs(x-y),axis=-1)
    difference=Image.fromarray(np.clip(heat*3,0,255).astype(np.uint8))
    for i,(title,crop) in enumerate([("NEW ART",old),("REASSEMBLED PARTS",mesh),
                                     ("CUBISM CORE",core),("RGB CHANGE x3",difference.convert("RGB"))]):
        sheet.paste(crop.resize((192,248),Image.Resampling.NEAREST),(i*192,26))
        draw.text((i*192+7,8),title,fill="#252f47")
    sheet.save(OUT/"upper-arm-elbow-seam.png")
    alpha=np.asarray(original.getchannel("A").crop(box))
    parts_alpha=np.asarray(parts.getchannel("A").crop(box))
    bg=np.all(y==BG,axis=2)
    lost=(alpha>=224)&(parts_alpha==0)
    dark=(alpha>=224)&((x@LUMA)<145)
    metrics={
        "box_xyxy":box,
        "original_opaque_pixels_absent_in_parts":int(lost.sum()),
        "same_pixels_background_in_core":int((lost&bg).sum()),
        "dark_original_pixels_background_in_core":int((lost&dark&bg).sum()),
        "largest_luma_increase_in_dark_original_pixels":round(float(((y-x)@LUMA)[dark].max()),1),
    }
    intervals=[(frame,"REST" if frame==0 else "PALM TURN") for frame in (0,32,54,82,108)]
    motion=Image.new("RGB",(5*180,329),"#f8f6fa")
    pen=ImageDraw.Draw(motion)
    for i,(frame,label) in enumerate(intervals):
        source=Image.open(frames/f"frame-{frame:04}.png").convert("RGB")
        crop=source.crop((122,203,227,380)).resize((180,303),Image.Resampling.LANCZOS)
        motion.paste(crop,(i*180,22))
        pen.text((i*180+9,5),f"{frame/24:.3f}s  {label}",fill="#252f47")
    motion.save(OUT/"upper-arm-motion-detail.png")
    return metrics

def main(frames):
    original=Image.open(ROOT/"art/front.png").convert("RGBA")
    parts=Image.open(OUT/"parts-neutral.png").convert("RGBA")
    setting=Image.open(SETTING).convert("RGBA")
    rest=Image.open(frames/"frame-0000.png").convert("RGB")
    panels=(("setting","ADOPTED SETTING",setting),
        ("original","NEW FRONT ART",original),("core","LIVE2D / CORE",rest))
    compose_sections(panels)
    result={"luma_median_and_p10":sections(panels),"inner_elbow_region":elbow(original,parts,rest,frames)}
    (OUT/"upper-arm-sleeve-results.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8",newline="\n")
    print(json.dumps(result,ensure_ascii=True))

if __name__=="__main__":
    main(Path(sys.argv[1]))
