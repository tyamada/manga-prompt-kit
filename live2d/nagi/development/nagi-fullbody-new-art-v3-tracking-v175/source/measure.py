from pathlib import Path
import sys,csv
import cv2 as cv
import numpy as np
dest=Path(__file__).resolve().parents[1]/'preview'
old=dest.parents[1]/'nagi-fullbody-new-art-v3-tracking-v174/preview'
audit=old/'shift-audit/audit.py'
ctx={'__file__':str(audit)}
exec(audit.read_text(encoding='utf8').split('cap=cv.VideoCapture')[0],ctx)
table=[]
pairs=[]
for folder,version in zip(sys.argv[1:],(174,175)):
    cap=cv.VideoCapture(str((old if version==174 else dest)/f'shift-v{version}.mp4'))
    rgb=np.memmap(Path(folder)/'compare'/f'continuity-v{version}.rgb',mode='r',dtype=np.uint8,shape=(567,960,640,3))[287:390]
    def seam(im):
        x=im[333:336,235:405].astype(float)
        return round(float((x[1]-(x[0]+x[2])/2).mean()),2)
    prev=None
    for i in range(103):
        ok,frame=cap.read()
        assert ok
        a=ctx['measure'](frame,True)
        pos=np.array([a[k] for k in ('x','y','u','v')])
        speeds=np.linalg.norm((pos-prev).reshape(2,2),axis=1).round(2) if i else ['','']
        prev=pos
        table.append([version,i,f'{i/30:.3f}',seam(rgb[i]),seam(frame),a['shoulder'],*pos,*speeds])
        if i in (28,37,65):
            for ref in ctx['refs'][i]:
                ratio=(a['sole']-a['top'])/(ref['sole']-ref['top']) if i==37 else 1
                origin=a['top'] if i==37 else ref['top']
                err=[]
                for x,y in ('xy','uv'):
                    dx=a[x]-320-(ref[x]-320)*ratio
                    dy=a[y]-origin-(ref[y]-ref['top'])*ratio
                    err.extend([round(dx,2),round(dy,2),round(float(np.hypot(dx,dy)),2)])
                pairs.append([version,i,ref['name'],*err])
                print(pairs[-1])
    data=np.array([row[3:6] for row in table[-103:]])
    print(version,data[5:92].min(0),data[5:92].max(0),data[[4,5,91,92],2])
for file,header,rows in [('movement','版,F,秒,横線差Core,横線差動画,右肩外縁X,左手X,左手Y,右手X,右手Y,左移動,右移動',table),('hands','版,F,参照,左横差,左縦差,左距離,右横差,右縦差,右距離',pairs)]:
    with (dest/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split(','))
        w.writerows(rows)
# Report only after checking all corrected frames and both hand references.
x,y=[np.asarray([r[3:6] for r in table[i:i+103]]) for i in (0,103)]
assert np.all(x[5:92,:2]>5) and np.max(np.abs(y[5:92,:2]))<1.5
for i in (5,92):
    assert abs(y[i,2]-y[i-1,2])<=2
for i,index in [(0,5),(0,8),(2,5),(2,8),(1,8),(3,8)]:
    assert pairs[i+4][index]<pairs[i][index]
def panel(a,label):
    b=cv.resize(a,None,fx=2,fy=2,interpolation=cv.INTER_NEAREST)
    b=cv.copyMakeBorder(b,30,0,0,0,cv.BORDER_CONSTANT,value=(75,52,32))
    cv.putText(b,label,(8,21),cv.FONT_HERSHEY_SIMPLEX,.53,(250,250,250),1,cv.LINE_AA)
    return b
sheets=[]
for folder,version in zip(sys.argv[1:],(174,175)):
    rgb=np.memmap(Path(folder)/'compare'/f'continuity-v{version}.rgb',mode='r',dtype=np.uint8,shape=(567,960,640,3))[287:390]
    strips=[np.hstack([panel(rgb[f,215:355,336:476,::-1],f'v{version}   F{f}') for f in (4,5,91,92)])]
    strips.append(np.hstack([panel(rgb[f,302:361,180:460,::-1],f'v{version}   F{f}') for f in (28,65)]))
    sheets.append(strips)
cv.imwrite(str(dest/'detail.png'),np.vstack([sheets[v][i] for i in (0,1) for v in (0,1)]))
