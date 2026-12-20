import cmath,csv,json,math
from pathlib import Path
d=Path(__file__).resolve().parent
def load(root):
    data=json.loads((root/'runtime/motions/Sequence.motion3.json').read_text(encoding='utf8'))
    return {c['Id'][5:]:c['Segments'][1::3] for c in data['Curves']}
new=load(d.parents[2])
old=load(d.parents[3]/'psd-fit')
def joints(data,frame,side):
    sign=1 if side=='R' else -1
    def value(name):return data[name+side][frame]
    a=value('Arm')
    b=a+value('Elbow')
    elbow=complex(-19*sign,123)*cmath.rect(1-.40*value('Upper'),math.radians(a))
    hand=elbow+complex(-25*sign,130)*cmath.rect(1-.78*value('Depth'),math.radians(b))
    return elbow,hand,b+value('Wrist')
with (d/'axes.csv').open('w',encoding='utf-8-sig',newline='') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['F','画面側','肘X差','肘Y差','手首X差','手首Y差','手首位置差','手の方向差'])
    for frame in range(567):
        for side in 'RL':
            e,h,a=joints(new,frame,side)
            g,k,b=joints(old,frame,side)
            delta=e-g
            diff=h-k
            out.writerow([frame,'左' if side=='R' else '右',*[round(v,6)for v in (delta.real,delta.imag,diff.real,diff.imag,abs(diff),a-b)]])
            # If the old endpoint is beyond full extension, verify the nearest reachable point.
            if side=='L' and 198<frame<278 and abs(k-e)>abs(25+130j):
                assert new['DepthL'][frame]==0
                assert abs(h-e-(k-e)*abs(25+130j)/abs(k-e))<.001
                assert abs(diff)<.05
            else:
                assert abs(diff)<.001
            if not ((side=='R' and frame in range(33,46)) or (side=='L' and frame in range(199,278))):assert abs(delta)<.001
            assert abs(a-b)<.001
