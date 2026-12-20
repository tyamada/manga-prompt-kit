"""Check sleeve-based estimates against local elbow and hand pivots before the chest warp."""
import csv,json,math
from pathlib import Path
d=Path(__file__).resolve().parent
def load(root):
    data=json.loads((root/'runtime/motions/Sequence.motion3.json').read_text(encoding='utf8'))
    return {c['Id'][5:]:c['Segments'][1::3] for c in data['Curves']}
new=load(d.parents[2])
old=load(d.parents[3]/'psd-arm-space')
def state(seq,i,side):
    u=seq['Upper'+side][i] if 'Upper'+side in seq else 0
    t=seq['Depth'+side][i]
    scale=1-.78*abs(t)
    p=math.hypot(25,130)*scale
    # Relative to the model's own rest length, independent of illustration scale.
    return [round(v,2) for v in (math.hypot(19,123)*(1-.4*abs(u)),p,math.degrees(math.acos(scale)),138.2*math.sqrt(1-scale**2))]
with (d/'depth.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
with (d/'pivot.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['F','動作','動作秒','画面側','前版袖投影長','今回袖投影長']+[s+k for s in ['前版','今回'] for k in ['上腕軸長','前腕軸長','面外角','待機長換算奥行き']])
    seen=set()
    for r in rows:
        i=int(r['F'])
        side='R' if r['画面側']=='左' else 'L'
        if (i,side) in seen:continue
        seen.add((i,side))
        out.writerow([i,r['動作'],r['動作秒'],r['画面側'],r['前版投影長'],r['今回投影長'],*state(old,i,side),*state(new,i,side)])
    assert len(seen)==1134
