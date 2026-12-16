"""Verify that the only rendered change is around the isolated specks."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from audit_transition import MOTION,arm_renderer
import point_frame_review as review

def audit(adapter,before,after,targets,out):
    core=review.load_core(adapter)
    models=[core.Model(folder) for folder in (before,after)]
    renderers=[arm_renderer(model) for model in models]
    curves=review.motion(core,before/MOTION)
    for pattern in ('motions/*.json','expressions/*.json'):
        for f in before.glob(pattern):
            assert f.read_bytes()==(after/f.relative_to(before)).read_bytes()
    assert next(before.glob('*.moc3')).read_bytes()==next(after.glob('*.moc3')).read_bytes()
    rows=json.loads(targets.read_text())
    pick=(414,427,434,439,444,446)
    board=Image.new('RGB',(len(pick)*200,455),'#faf4ee')
    draw=ImageDraw.Draw(board)
    results=[]
    anchors=[357,359,360,361,362,413,417,426,447,480,497,572]
    target_by_name={item['name']:item for item in rows}
    for frame in sorted(set(anchors)|set(range(411,449))):
        t=frame/60
        pose={key:f(t) for key,f in curves.items()}
        images=[m.draw(pose,review.SIZE,review.CENTER,512) for m in models]
        draws=[get(pose) for get in renderers]
        hands=[review.hand_stats(arm)[0] for arm,_ in draws]
        item=next((target_by_name[name] for name,_ in draws[0][1] if name in target_by_name), {})
        assert hands[0]==hands[1], (frame,hands)
        diff=np.any(np.asarray(images[0])!=np.asarray(images[1]),axis=-1)
        ys,xs=np.where(diff)
        if 'center' in item:
            cx,cy=item['center']
            assert 0<len(ys)<160 and np.max(abs(xs-cx))<=10 and np.max(abs(ys-cy))<=10,(frame,len(ys))
            if frame in pick:
                col=pick.index(frame)
                for row,im in enumerate(images):
                    panel=review.composite(im.crop((cx-44,cy-45,cx+44,cy+48))).resize((187,198))
                    board.paste(panel,(col*200+6,row*227+24))
                    draw.text((col*200+6,row*227+3),f'v{50+row}  {t:.3f}s',fill='#472536')
        else:
            assert not diff.any(),frame
        results.append(dict(frame=frame,timeSec=t,changedPixels=len(ys),handMetricsEqual=True))
    board.save(out/'cuff-specks-comparison.jpg',quality=96)
    (out/'measurements.json').write_text(json.dumps(sorted(results,key=lambda r:r['frame']),indent=2)+'\n')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for x in ('adapter','before','after','targets','out'):
        parser.add_argument(x,type=Path)
    audit(**vars(parser.parse_args()))
