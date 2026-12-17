import sys,csv
import cv2 as cv,numpy as np
from pathlib import Path
from path import paths
base,work=map(Path,sys.argv[1:])
preview=Path(__file__).resolve().parents[1]/'preview'
x,ground,width,ref,old=paths()
def track(im,f):
    u=round(324+x[f])
    roi=im[303:322,u-8:u+9,1].astype(float)
    weights=np.clip(206-roi,0,65)
    y,j=np.indices(roi.shape)
    assert weights.sum()>0,(f,roi.min())
    return np.array([u-8+(weights*j).sum()/weights.sum(),303+(weights*y).sum()/weights.sum()])
def raw(folder,v,kind):
    count=97 if kind=='turn' else 567
    a=np.memmap(folder/f'compare/{kind}-v{v}.rgb',mode='r',dtype='uint8',shape=(count,960,640,3))
    return a if count==97 else a[398:495]
def crop(im):return cv.resize(im[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
def check(kind):
    a=raw(base,182,kind)
    b=raw(work,183,kind)
    cap=cv.VideoCapture(str(preview/('turn-v183.mp4' if kind=='turn' else 'continuity-v183-ritsu.mp4')))
    if kind!='turn':
        for _ in range(398):assert cap.grab()
    result=[]
    for f in range(97):
        assert np.array_equal(a[f,:143],b[f,:143]) and np.array_equal(a[f,165:],b[f,165:])
        ok,im=cap.read()
        assert ok
        if kind!='turn':im=cv.resize(im[:384,160:480],(640,768),interpolation=cv.INTER_LANCZOS4)
        result.append([*track(crop(b[f]),f),*track(im,f)])
    return np.array(result)
solo=check('turn')
full=check('continuity')
for data in [solo,full]:
    print('max error',np.max(np.abs(data[:,::2]-324-x[:,None]),0),'range',data.min(0),data.max(0))
    print('deltas',np.diff(data[:,::2],axis=0)[[19,28,52,91]])
with (preview/'nose.csv').open('w',encoding='utf-8-sig',newline='') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow(['F','区間秒','通し秒','v182線X','3D鼻先X','v183設定X']+[k+s for k in ['単体Core','単体MP4','通しCore','通しMP4'] for s in 'XY'])
    for i in range(97):
        w.writerow([i,f'{i/30:.3f}',f'{(398+i)/30:.3f}',324+old[i],324+ref[i],324+x[i],*solo[i].round(2),*full[i].round(2)])
before,after=raw(base,182,'continuity'),raw(work,183,'continuity')
def cell(f,b):
    left=round(324+x[f])-52
    patch=cv.resize(crop(b[f])[265:351,left:left+104],(208,172),interpolation=cv.INTER_CUBIC)
    patch=cv.copyMakeBorder(patch,28,0,0,0,cv.BORDER_CONSTANT,value=(77,52,25) if b is before else (84,94,12))
    cv.putText(patch,f'v{182 if b is before else 183}  F{f}  {f/30:.3f}s',(6,20),0,.51,(255,255,255),1,cv.LINE_AA)
    return patch
rows=[]
for fs in [[18,19,20,21,24,28,29],range(49,56),range(89,96)]:
    for b in [before,after]:rows.append(np.hstack([cell(f,b) for f in fs]))
cv.imwrite(str(preview/'nose.png'),np.vstack(rows))

# Same eye-height estimator as the previous version, on lossless Core renders.
sys.path.insert(0,str(preview.parents[1]/'nagi-fullbody-new-art-v3-tracking-v182/source'))
import level,json
report={}
for kind in ('turn','continuity'):
    a=raw(base,182,kind)
    b=raw(work,183,kind)
    mask=level.curve('ParamEyeLOpen')==1 if kind=='continuity' else np.ones(97,bool)
    l,r=[level.measure(level.read(folder,v,kind),level.curve('ParamAngleX')) for folder,v in ((base,182),(work,183))]
    change=np.abs(l[mask]-r[mask]).max(0)
    ink=(a[:,143:146,:,1]<180)
    assert np.array_equal(a[:,143:146][ink],b[:,143:146][ink])
    assert np.array_equal(a[:,165:],b[:,165:])
    for i,v in enumerate(x):
        u=round(322+v/2)
        roi=b[i,149:162,u-6:u+7,1]
        assert cv.connectedComponents((roi<206).astype("uint8"))[0]==2,i
    assert max(change)<.05
    print(kind,change)
    report[kind]=dict(single_stroke_frames=97,open_frames=int(mask.sum()),max_eye_y_delta=change.tolist(),jaw_pixels_identical=True,eyelid_ink_identical=True)
(preview/'stability.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
