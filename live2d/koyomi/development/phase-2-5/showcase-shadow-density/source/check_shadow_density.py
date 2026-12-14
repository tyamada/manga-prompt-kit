"""Measure the registered chest shade and verify the shadow-only edit."""
import argparse
import json
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from render_fullbody import load_core
from verify_bow_art import chest_error,FONT
from verify_sleeves import SIZE,composite,motion,pose

MOTION="gestures-showcase"
SHADOW="KoyomiShowcaseChestShadow"


def boundary_green(im):
    g=np.asarray(im.convert("RGB"))[:,:,1]
    smooth=cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,7)))
    return cv2.GaussianBlur(smooth,(0,0),.9).astype(np.float32)


def edges(im):
    g=boundary_green(im)
    # Find the strongest shade-entry/exit edges on the fabric strips on
    # either side of the button placket at the deepest bow.
    result=[]
    for x0,x1 in ((468,494),(529,550)):
        profile=np.median(g[:,x0:x1],axis=1)
        grad=np.gradient(profile)
        for lo,hi,direction in ((530,566,-1),(572,607,1),(605,636,-1),(628,660,1)):
            result.append(int(lo+np.argmax(direction*grad[lo:hi])))
    return np.array(result)


def verify(args):
    c=load_core(args.adapter)
    before,after=(c.Model(p) for p in (args.before,args.after))
    assert before.names==after.names and before.pids==after.pids
    for f in (args.before/"motions").glob("*.motion3.json"):
        assert f.read_bytes()==(args.after/"motions"/f.name).read_bytes(),f.name
    # Geometry and draw order are checked in the first and last frames as
    # well as throughout the showcase. The runtime MOC is checked separately.
    dur,curves=motion(c,args.before,MOTION)
    max_geometry=max_visibility=0
    for step in range(round(dur*120)+1):
        state=pose(curves,step/120)
        a=before.update(state)
        b=after.update(state)
        max_geometry=max(max_geometry,max(float(np.max(abs(a[k]-b[k])))*512 for k in a))
        max_visibility=max(max_visibility,float(np.max(np.abs(np.array(before.opac[:len(before.names)])-
                                                          np.array(after.opac[:len(after.names)])))))
        assert list(before.orders[:len(before.names)])==list(after.orders[:len(after.names)])
    assert max_geometry==0 and max_visibility==0
    illustrations=Image.open(args.art).convert("RGBA")
    state=pose(curves,4.35)
    images=[m.draw(state,SIZE,(512,768),512) for m in (before,after)]
    yx0=np.asarray(images[0])
    yx1=np.asarray(images[1])
    changed=np.any(yx0!=yx1,axis=2)
    assert changed.any()
    ys,xs=np.where(changed)
    bounds=(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
    assert bounds[0]>=410 and bounds[1]>=510 and bounds[2]<=615 and bounds[3]<=681,bounds
    luma=chest_error(illustrations,images)
    assert luma[1]<luma[0],luma
    orig_edges=edges(illustrations)
    offsets=[(edges(im)-orig_edges).tolist() for im in images]
    avg=[float(np.mean(np.abs(e))) for e in offsets]
    exits=[float(np.mean(np.abs(np.array(e)[[3,7]]))) for e in offsets]
    print("Boundary and lower exits",avg,exits)
    assert avg[1]<=avg[0]+.5,avg
    assert np.max(np.abs(np.subtract(*offsets)))<=2,offsets
    swatches=[]
    for x0,x1,y0,y1 in ((471,492,553,573),(530,550,554,577),(473,491,620,637),(527,548,619,636)):
        colors=[]
        for image in (illustrations,*images):
            pixels=np.asarray(image.convert("RGB"),dtype=np.float64)[y0:y1,x0:x1]
            colors.append(float(np.median(pixels@[.2126,.7152,.0722])))
        swatches.append({"region":[x0,y0,x1,y1],"referenceBeforeAfterLuma":colors})
    bias_before=np.mean([abs(row["referenceBeforeAfterLuma"][1]-row["referenceBeforeAfterLuma"][0]) for row in swatches])
    bias_after=np.mean([abs(row["referenceBeforeAfterLuma"][2]-row["referenceBeforeAfterLuma"][0]) for row in swatches])
    assert bias_after<bias_before*.65,(bias_before,bias_after)
    unaffected=[]
    for name,t in (("gesture-thanks",.96),("introduction",4.2),(MOTION,2.15),(MOTION,6.95)):
        _,saved=motion(c,args.before,name)
        state=pose(saved,t)
        pixels=[np.asarray(m.draw(state,SIZE,(512,768),512)) for m in (before,after)]
        assert np.array_equal(*pixels),(name,t)
        unaffected.append({"motion":name,"sec":t})
    args.output.mkdir()
    card=Image.new("RGB",(1320,529),"#faf4ee")
    typography=ImageFont.truetype(FONT,22)
    draw=ImageDraw.Draw(card)
    for j,(im,label) in enumerate(zip((illustrations,*images),("採用原画","修正前","修正後"),strict=True)):
        x=440*j+8
        draw.text((x+4,10),f"4.35秒　{label}",font=typography,fill="#492738")
        card.paste(composite(im.crop((360,385,659,720))).resize((420,470),Image.Resampling.LANCZOS),(x,48))
    card.save(args.output/"showcase-chest-tone-comparison.jpg",quality=95)
    report={"motion":MOTION,"peakTimeSec":4.35,"chestLumaAbsoluteErrorBeforeAfter":luma,
            "boundaryAverageVerticalErrorPxBeforeAfter":avg,"boundaryOffsetsPxBeforeAfter":offsets,"lowerExitAverageErrorPxBeforeAfter":exits,
            "shadowInteriorSwatches":swatches,"shadowInteriorMedianAbsoluteBias":[bias_before,bias_after],"changedPixelBounds":bounds,"protectedMaxMeshDeltaPx":max_geometry,
            "maxOpacityDelta":max_visibility,"unchangedFrames":unaffected,"samples":round(dur*120)+1}
    (args.output/"chest-tone-verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("before","after","art","adapter","output"):
        p.add_argument(name,type=Path)
    verify(p.parse_args())
