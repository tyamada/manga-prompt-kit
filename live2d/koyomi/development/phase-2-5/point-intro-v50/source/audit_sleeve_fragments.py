"""Check the two islands are gone and the rest of the motion is identical."""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from audit_transition import MOTION, arm_renderer
import point_frame_review as review

ROI = (250, 695, 470, 950)
PANEL = (270, 285, 505, 950)
FRAMES = range(357,364)


def audit(adapter, before, after, output):
    core=review.load_core(adapter)
    models=[core.Model(path) for path in (before,after)]
    renderers=[arm_renderer(model) for model in models]
    curves=review.motion(core,before/MOTION)
    for pattern in ("motions/*.json","expressions/*.json"):
        for f in before.glob(pattern):
            assert f.read_bytes()==(after/f.relative_to(before)).read_bytes()
    assert next(before.glob("*.moc3")).read_bytes()==next(after.glob("*.moc3")).read_bytes()
    board=Image.new("RGB",(len(FRAMES)*181,1000),"#faf4ee")
    draw=ImageDraw.Draw(board)
    records=[]
    for col,n in enumerate(FRAMES):
        t=n/60
        pose={key:curve(t) for key,curve in curves.items()}
        frames,arms,hands,active=[],[],[],[]
        for row,(m,render) in enumerate(zip(models,renderers,strict=True)):
            im=m.draw(pose,review.SIZE,review.CENTER,512)
            arm,ids=render(pose)
            frames.append(np.asarray(im))
            arms.append(np.asarray(arm))
            hands.append(review.hand_stats(arm)[0])
            active.append(ids)
            panel=review.composite(im.crop(PANEL)).resize((169,477))
            board.paste(panel,(col*181+6,row*500+22))
            draw.text((col*181+6,row*500+1),f"v{49+row}  {t:.3f}s",font=review.font(14),fill="#40283b")
        a,b=frames
        change=np.any(a!=b,axis=-1)
        assert hands[0]==hands[1]
        x0,y0,x1,y1=ROI
        counts=[int(np.count_nonzero(img[y0:y1,x0:x1,3]>=35)) for img in arms]
        bounds=None
        if n in (360,361):
            assert counts[0]>300 and counts[1]==0 and change.any()
            yy,xx=np.where(change);bounds=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)]
            assert x0<=bounds[0]<bounds[2]<=x1 and y0<=bounds[1]<bounds[3]<=y1
            assert np.array_equal(arms[0][:y0],arms[1][:y0])
        else:
            assert not change.any() and counts==[0,0]
        records.append(dict(frame=n,timeSec=t,active=active[0],fragmentPixelsBeforeAfter=counts,
                            fullFrameDeltaBounds=bounds,changedPixels=int(change.sum()),hand=hands[0]))
    assert records[0]["timeSec"]==5.95 and records[0]["changedPixels"]==0
    board.save(output/"core-comparison.jpg",quality=95)
    (output/"core-measurements.json").write_text(json.dumps(records,indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("adapter","before","after","output"):
        parser.add_argument(key,type=Path)
    audit(**vars(parser.parse_args()))
