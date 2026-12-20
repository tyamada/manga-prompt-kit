from pathlib import Path
import json,math,csv,numpy as np
d=Path(__file__).resolve().parent
curves=json.loads((d.parents[2]/'runtime/motions/Sequence.motion3.json').read_text())['Curves']
a={c['Id'][5:]:c['Segments'][1::3] for c in curves}
def signed(p,scale,length):
 q=1-scale*abs(p)
 return [round(math.copysign(t,p),3) for t in [math.degrees(math.acos(q)),length*math.sqrt(1-q*q)]]
def estimate(t):
 if t and float(t)<=71.9:return [round(math.sqrt(71.9**2-float(t)**2),2),round(math.degrees(math.acos(float(t)/71.9)),2)]
 return ['','']
def read(p):
 with p.open(encoding='utf-8-sig') as f:return [r for r in list(csv.reader(f))[1:] if r[7]=='手']
names=['Upper','Depth','ArmTwist','ForeTwist','CuffOpen','HandPitch','HandRoll','HandDepth','ThumbCurl','IndexCurl','MiddleCurl','RingCurl','LittleCurl']
with (d/'spatial.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','動作','動作秒','種別','原画F','原画','画面側','上腕角','肘Z','前腕角','手首Z−肘Z','手首Z','手の相対傾き換算角','前後の仮定','原画手長','原画手奥行き絶対値','原画手角','前版手長','前版手奥行き絶対値','前版手角','今回手長','今回手奥行き絶対値','今回手角',*names])
 for r,o in zip(read(d/'arms.csv'),read(d.parents[3]/'psd-arm-space/preview/frame-audit/arms/arms.csv'),strict=True):
    assert r[:8]==o[:8]
    i=int(r[0]);side='R' if r[6]=='左' else 'L'
    vals=[a[k+side][i]for k in names]
    up=signed(vals[0],.4,125)
    fore=signed(vals[1],.78,138)
    h=signed(vals[5],.32,71.9)
    state='未指定' if not vals[5] else '指先が手前' if vals[5]>0 else '指先が奥'
    w.writerow([*r[:7],*up,*fore,round(up[1]+fore[1],3),h[0],state,r[14],*estimate(r[14]),o[21],*estimate(o[21]),r[21],*estimate(r[21]),*vals])
for k in names:
 for side in 'RL':
    v=a[k+side]
    print(k+side,min(v),max(v))
