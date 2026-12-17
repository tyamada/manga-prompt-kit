from pathlib import Path
import re,csv,json,sys,subprocess,base64
import cv2 as cv
import numpy as np
out=Path(__file__).resolve().parent
art=out.parents[2]/'nagi-fullbody-new-art-v3-explain-midpoints-v1'
clip=out.parent/'v169-v170-explain.mp4'
def mask(im):
    if im.shape[2]==4:return im[:,:,3]>127
    return np.min(im[:,:,:3],axis=2)<212

def measure(im,video=False):
    m=mask(im)
    if video:m[:,:4]=False
    y,x=np.where(m)
    if video: s=1;dx=0;dy=0
    else:
        s=654/(y.max()-y.min()+1)
        dx=213-im.shape[1]*s/2
        dy=36-y.min()*s
    # Measure in the 360 x 720 full-body video panel, with the same crop for all plates.
    X=np.clip(((np.arange(360)+.5-dx)/s).astype(int),0,im.shape[1]-1)
    Y=np.clip(((np.arange(720)+.5-dy)/s).astype(int),0,im.shape[0]-1)
    idx=np.ix_(Y,X)
    silhouette=m[idx]
    b,g,r=im[idx][:,:,:3].astype('int16').transpose(2,0,1)
    yy,xx=np.indices(silhouette.shape)
    hand=(r-g>18)&(r-b>25)&(r>155)&(xx<145)&(yy>204)&(yy<435)&silhouette
    count,labels,stats,centres=cv.connectedComponentsWithStats(hand.astype('uint8'))
    k=1+np.argmax(stats[1:,4])
    hx,hy=centres[k]
    def edge(a):return np.median(359-np.argmax(a[:,::-1],axis=1))
    return dict(x=round(hx,2),y=round(hy,2),area=int(stats[k,4]),shoulder=float(edge(silhouette[170:215])),geo=[dx,dy,s*im.shape[1],s*im.shape[0]],shape=silhouette)

refs={}
for line in (art/'README.md').read_text(encoding='utf8').splitlines():
    if not re.match(r'^\| \d',line):continue
    n=int(line.split('|')[3])
    refs[n]=[]
    for p in re.findall(r'\]\(([^)]+)\)',line):
        info=measure(cv.imread(str(art/p),-1))
        refs[n].append(dict(info,path=p))
cap=cv.VideoCapture(str(clip))
assert cap.get(cv.CAP_PROP_FPS)==30
frames=[]
while True:
    ok,im=cap.read()
    if not ok:break
    frames.append(measure(im[:,720:1080],True))
assert len(frames)==99
def diff(a,b):
    dx=a['x']-b['x'];dy=a['y']-b['y']
    return [round(dx,1),round(dy,1),round(np.hypot(dx,dy),1),round(a['shoulder']-b['shoulder'],1),round(100*np.count_nonzero(a['shape']^b['shape'])/np.count_nonzero(a['shape']|b['shape']),2)]

def label(n,r):
    return ('追加' if r['path'].startswith('art/') else '既存')+' · '+Path(r['path']).stem
data=[]
lines=[]
for n,a in enumerate(frames):
    left=max([k for k in refs if k<=n],default=6)
    right=min([k for k in refs if k>=n],default=90)
    mode='同時刻' if n in refs else '待機参考' if left==right else '前後参照'
    comparisons=[]
    for k in sorted({left,right}):
        for ref in refs[k]:
            val=diff(a,ref)
            comparisons.append(dict(n=k,label=label(k,ref),file=ref['path'],geo=ref['geo'],val=val))
            lines.append([n,f'{n/30:.3f}',mode,k,f'{k/30:.3f}',label(k,ref),*val])
    data.append(dict(n=n,mode=mode,refs=comparisons,x=a['x'],y=a['y'],shoulder=a['shoulder']))
with (out/'frames.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['動画F','動画秒','区分','参照F','原画秒','原画','手の横差px','手の縦差px','手の距離px','肩と髪の外縁差px','全身輪郭の不一致率%'])
    writer.writerows(lines)
added=[line[8] for line in lines if line[2]=='同時刻' and line[5].startswith('追加')]
print(len(lines),len(added),np.median(added),max(added),sum(added)/len(added))
print('motion',sorted([(round(float(np.hypot(b['x']-a['x'],b['y']-a['y'])),1),i+1) for i,(a,b) in enumerate(zip(data,data[1:]))],reverse=True)[:10])
print('shoulder',[(i,a['shoulder']) for i,a in enumerate(data) if i==0 or a['shoulder']!=data[i-1]['shoulder']])
print('hand',[(i,a['x'],a['y']) for i,a in enumerate(data) if 23<=i<=33 or 40<=i<=44])
assert len(added)==21 and len(refs)==32
# Estimate between keys only. Keep the range across all variants at either end.
import itertools
with (out/'trajectory.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['動画F','動画秒','区分','動画の手X','動画の手Y','前コマ移動px','肩と髪の外縁X','最小差px','最大差px'])
    for n,a in enumerate(data):
        rr=a['refs']
        gaps=[r['val'][2] for r in rr]
        if a['mode']=='前後参照':
            gaps=[]
            for l,r in itertools.product(refs[rr[0]['n']],refs[rr[-1]['n']]):
                t=(n-rr[0]['n'])/(rr[-1]['n']-rr[0]['n'])
                gaps.append(round(np.hypot(*[a[j]-(1-t)*l[j]-t*r[j] for j in ('x','y')]),1))
        step=round(np.hypot(*[a[j]-data[n-1][j] for j in ('x','y')]),1) if n else ''
        writer.writerow([n,f'{n/30:.3f}',a['mode'],a['x'],a['y'],step,a['shoulder'],min(gaps),max(gaps)])
atlas=out/'frames.png'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(clip),'-vf','crop=360:720:720:0,tile=9x11','-frames:v','1',str(atlas)],check=True)
def embed(path):
    return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()
page=(out/'template.txt').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(data,ensure_ascii=False))
paths={r['path'] for rr in refs.values() for r in rr}
for portable in (False,True):
    files={p:embed(art/p) if portable else '../../../'+art.name+'/'+p for p in paths}
    files['video']=embed(atlas) if portable else 'frames.png'
    target=Path(sys.argv[1])/'explain-v170-99.html' if portable else out/'index.html'
    target.write_text(page.replace('FILES_HERE',json.dumps(files,ensure_ascii=False)),encoding='utf8')
