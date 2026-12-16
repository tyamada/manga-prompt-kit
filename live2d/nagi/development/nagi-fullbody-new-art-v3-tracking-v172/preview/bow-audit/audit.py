from pathlib import Path
import re,csv,json,sys,subprocess,base64
import cv2 as cv
import numpy as np
out=Path(__file__).resolve().parent
art=out.parents[2]/'nagi-fullbody-new-art-v3-bow-midpoints-v1'
clip=out.parent/'bow-v172.mp4'
def mask(im):
    if im.shape[2]==4:return im[:,:,3]>127
    return (np.min(im[:,:,:3],axis=2)<212) | (np.ptp(im[:,:,:3],axis=2)>18)

def measure(im,video=False):
    m=mask(im)
    h,w=im.shape[:2]
    s=960/h if h!=1768 else 920/1723
    dx=320-w*s/2
    dy=0
    X=np.clip(((np.arange(640)+.5-dx)/s).astype(int),0,w-1)
    Y=np.clip(((np.arange(960)+.5)/s).astype(int),0,h-1)
    idx=np.ix_(Y,X)
    silhouette=m[idx]
    b,g,r=im[idx][:,:,:3].astype('int16').transpose(2,0,1)
    hand=(r-g>15)&(r-b>22)&(r>155)&silhouette
    _,labels,stats,centres=cv.connectedComponentsWithStats(hand.astype('uint8'))
    xy=[]
    for side in [False,True]:
        candidates=[i for i,(x,y,bw,bh,area) in enumerate(stats) if 410<y<514 and (x>=320)==side and area>150 ]
        assert candidates,stats[stats[:,4]>150]
        k=max(candidates,key=lambda i:stats[i,4])
        Y0,X0=np.where(labels[:stats[k,1]+40]==k)
        xy.extend([round(float(X0.mean()),2),round(float(Y0.mean()),2)])
    edge=np.median(639-np.argmax(silhouette[245:300,::-1],axis=1))
    return dict(x=xy[0],y=xy[1],u=xy[2],v=xy[3],top=int(np.where(silhouette)[0].min()),shoulder=float(edge),geo=[dx,dy,s*w,s*h],shape=silhouette)

refs={}
for line in (art/'README.md').read_text(encoding='utf8').splitlines():
    if not re.match(r'^\| \d',line):continue
    n=int(line.split('|')[2])
    refs[n]=[]
    for name,p in re.findall(r'\[([^]]+)\]\(([^)]+)\)',line):
        info=measure(cv.imread(str(art/p),-1))
        refs[n].append(dict(info,path=p,name=name))
cap=cv.VideoCapture(str(clip))
assert cap.get(cv.CAP_PROP_FPS)==30
frames=[]
while True:
    ok,im=cap.read()
    if not ok:break
    frames.append(measure(im,True))
assert len(frames)==81
def diff(a,b):
    dx=a['x']-b['x'];dy=a['y']-b['y']
    du=a["u"]-b["u"];dv=a["v"]-b["v"]
    return [round(dx,1),round(dy,1),round(np.hypot(dx,dy),1),round(a['shoulder']-b['shoulder'],1),round(100*np.count_nonzero(a['shape']^b['shape'])/np.count_nonzero(a['shape']|b['shape']),2),round(du,1),round(dv,1),round(np.hypot(du,dv),1),a['top']-b['top']]

def label(n,r):
    return r['name']
data=[]
lines=[]
for n,a in enumerate(frames):
    left=max([k for k in refs if k<=n],default=0)
    right=min([k for k in refs if k>=n],default=80)
    mode='同時刻' if n in refs else '待機参考' if left==right else '前後参照'
    comparisons=[]
    for k in sorted({left,right}):
        for ref in refs[k]:
            val=diff(a,ref)
            comparisons.append(dict(n=k,label=label(k,ref),file=ref['path'],geo=ref['geo'],val=val))
            lines.append([n,f'{n/30:.3f}',mode,k,f'{k/30:.3f}',label(k,ref),*val])
    data.append(dict(n=n,mode=mode,refs=comparisons,**{k:a[k] for k in ('x','y','u','v','top','shoulder')}))
with (out/'frames.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['動画F','動画秒','区分','参照F','原画秒','原画','画面左の手の横差px','画面左の手の縦差px','画面左の手の距離px','肩と髪の外縁差px','全身輪郭の不一致率%','画面右の手の横差px','画面右の手の縦差px','画面右の手の距離px','頭頂縦差px'])
    writer.writerows(lines)
assert len(refs)==34 and len({r['path'] for rr in refs.values() for r in rr})==40
import itertools
with (out/'trajectory.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['動画F','動画秒','区分','頭頂Y','肩髪X','左手X(画面)','左手Y(画面)','右手X(画面)','右手Y(画面)','左移動','右移動','左最小差','左最大差','右最小差','右最大差','頭頂最小差','頭頂最大差'])
    for n,a in enumerate(data):
        lo,hi=a['refs'][0]['n'],a['refs'][-1]['n']
        t=(n-lo)/(hi-lo) if hi!=lo else 0
        row=[n,f'{n/30:.3f}',a['mode'],a['top'],a['shoulder'],a['x'],a['y'],a['u'],a['v']]
        for keys in ('xy','uv'):
            row.append(round(np.hypot(*[a[j]-data[n-1][j] for j in keys]),1) if n else '')
        for keys in (('x','y'),('u','v'),('top',)):
            gaps=[round(np.linalg.norm([a[j]-(1-t)*l[j]-t*r[j] for j in keys]),1) for l,r in itertools.product(refs[lo],refs[hi])]
            row.extend([min(gaps),max(gaps)])
        writer.writerow(row)
print(len(lines))
atlas=out/'frames.png'
subprocess.run(['ffmpeg','-v','error','-y','-i',str(clip),'-vf','tile=9x9','-frames:v','1',str(atlas)],check=True)
def embed(path):
    return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()
page=(out/'template.txt').read_text(encoding='utf8').replace('DATA_HERE',json.dumps(data,ensure_ascii=False))
paths={r['path'] for rr in refs.values() for r in rr}
for portable in (False,True):
    files={p:embed(art/p) if portable else '../../../'+art.name+'/'+p for p in paths}
    files['video']=embed(atlas) if portable else 'frames.png'
    target=Path(sys.argv[1])/'bow-v172-81.html' if portable else out/'index.html'
    target.write_text(page.replace('FILES_HERE',json.dumps(files,ensure_ascii=False)),encoding='utf8')
