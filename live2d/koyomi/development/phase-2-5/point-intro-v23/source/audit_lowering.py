"""Measure the fold geometry of the lowering sleeve on the introduction timeline."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image,ImageDraw
import point_frame_review as review

MOTION="motions/introduction.motion3.json"
ARM_PREFIXES=("PointArmArt","KoyomiPointRise","FistArmArt","HandR")


def arm_renderer(model):
    original=model.update
    def arm(state):
        active=[]
        def isolate(values):
            vertices=original(values)
            for j,name in enumerate(model.names):
                if name in review.ARM or name.startswith(ARM_PREFIXES):
                    if model.opac[j]>.001:
                        active.append((name,round(float(model.opac[j]),5)))
                else:
                    model.opac[j]=0
            return vertices
        model.update=isolate
        try:
            return model.draw(state,review.SIZE,review.CENTER,512),active
        finally:
            model.update=original
    return arm


def audit(before,after,adapter,output):
    output.mkdir()
    core=review.load_core(adapter)
    models=[core.Model(m) for m in (before,after)]
    motions=[review.motion(core,m/MOTION) for m in (before,after)]
    times=range(266,278)
    same=before==after
    picks=[267,268,269,270,271,272,273,274,275,276]
    proof=Image.new("RGB",(2300,620),review.BG)
    draw=ImageDraw.Draw(proof)
    data=[]
    for row,(model,curves) in enumerate(zip(models,motions,strict=True)):
        arm=arm_renderer(model)
        records=[]
        for n in times:
            t=n/60
            state={k:v(t) for k,v in curves.items()}
            isolated,active=arm(state)
            hand,_=review.hand_stats(isolated)
            mask=np.asarray(isolated.getchannel("A"))>=128
            inverse=np.uint8(~mask)
            # Flood-fill from outside the arm. Connected transparent areas
            # under the cuff otherwise register as holes inside the sleeve.
            cv2.floodFill(inverse,None,(0,0),0)
            hx,hy=np.rint([hand["handCenterX"],hand["handCenterY"]]).astype(int)
            hole=int(inverse[hy-5:hy+45,hx-95:hx-15].sum())
            result={"frame":n,"timeSec":t,"active":active,"cuffHolePx":hole,**hand}
            if records:
                result["handCenterStepPx"]=round(review.dist(result,records[-1],"handCenter"),3)
            records.append(result)
            if n in picks:
                im=model.draw(state,review.SIZE,review.CENTER,512)
                panel=review.composite(im.crop((195,230,565,970)))
                panel.thumbnail((220,270))
                x=230*picks.index(n)
                proof.paste(panel,(x+(230-panel.width)//2,row*310+35))
                draw.text((x+8,row*310+8),f"{'前' if row==0 else '後'}　{t:.3f}秒",
                          font=review.font(18),fill=review.INK)
        data.append(records)
    if not same:
        old=json.loads((before/MOTION).read_text())
        new=json.loads((after/MOTION).read_text())
        selector="ParamKoyomiPointRiseCel"
        assert [c for c in old["Curves"] if c["Id"]!=selector]==[c for c in new["Curves"] if c["Id"]!=selector]
        for pattern in ("motions/*.json","expressions/*.json"):
            for f in before.glob(pattern):
                if f.relative_to(before).as_posix()!=MOTION:
                    assert f.read_bytes()==(after/f.relative_to(before)).read_bytes(), f
        for n in range(1072,1099):
            t=n/240
            values={k:f(t) for k,f in motions[1].items()}
            if values[selector]<126:
                continue
            models[1].update(values)
            carrying=[name for j,name in enumerate(models[1].names)
                      if (name in review.ARM or name.startswith(ARM_PREFIXES))
                      and models[1].opac[j]>.001]
            assert len(carrying)==1 and carrying[0].startswith("KoyomiPointRise"),(t,carrying)
        preserved=(0.0,2.4,3.70,267/60,268/60,274/60,276/60,278/60,308/60,327/60,
                   340/60,5.85,6.3,7.4,8.4,9.55)
        for t in preserved:
            pictures=[model.draw({k:f(t) for k,f in curves.items()},review.SIZE,review.CENTER,512)
                      for model,curves in zip(models,motions,strict=True)]
            assert np.array_equal(np.asarray(pictures[0]),np.asarray(pictures[1])),t
        for result in data[1]:
            if 268 <= result["frame"] <= 275:
                assert result["connectionPct"] > 98, result
        # Preserve the existing wrist and finger motion.
        for old_row,new_row in zip(*data,strict=True):
            if 269<=new_row["frame"]<=273:
                assert review.dist(new_row,old_row,"handCenter")<2,(old_row,new_row)
                assert new_row["handCenterStepPx"]<=old_row["handCenterStepPx"]+2,(old_row,new_row)
        draw_arms=[arm_renderer(model) for model in models]
        for n in range(269,274):
            masks=[np.asarray(draw_arm({k:f(n/60) for k,f in curves.items()})[0].getchannel("A"))>=128
                   for draw_arm,curves in zip(draw_arms,motions,strict=True)]
            iou=float(np.count_nonzero(masks[0]&masks[1])/np.count_nonzero(masks[0]|masks[1]))
            assert iou>.99,(n,iou)
            next(r for r in data[1] if r["frame"]==n)["armSilhouetteIoU"]=iou
    proof.save(output/"intro-fingers-frames.jpg",quality=95)
    (output/"intro-fingers-measurements.json").write_text(json.dumps(
        {"fps":60,"rasterSize":review.SIZE,"before":data[0],"after":data[1]},indent=2)+"\n")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("before","after","adapter","output"):
        p.add_argument(name,type=Path)
    audit(**vars(p.parse_args()))
