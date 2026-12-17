from pathlib import Path
import re,csv,subprocess
import cv2 as cv
import numpy as np
preview=Path(__file__).resolve().parents[1]/'preview'
out=preview.parents[1]/'nagi-fullbody-new-art-v3-tracking-v170/preview/explain-audit'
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
    py,px=np.where(labels==k)
    score=px-.65*py
    wx,wy=px[score>=np.percentile(score,88)],py[score>=np.percentile(score,88)]
    def edge(a):return np.median(359-np.argmax(a[:,::-1],axis=1))
    return dict(wrist=[round(float(np.mean(wx)),1),round(float(np.mean(wy)),1),len(wx)],x=round(hx,2),y=round(hy,2),area=int(stats[k,4]),shoulder=float(edge(silhouette[170:215])),geo=[dx,dy,s*im.shape[1],s*im.shape[0]],shape=silhouette)

refs={}
for line in (art/'README.md').read_text(encoding='utf8').splitlines():
    if not re.match(r'^\| \d',line):continue
    n=int(line.split('|')[3])
    refs[n]=[]
    for p in re.findall(r'\]\(([^)]+)\)',line):
        info=measure(cv.imread(str(art/p),-1))
        refs[n].append(dict(info,path=p))

def read_frames(path):
    cap=cv.VideoCapture(str(path))
    assert cap.get(cv.CAP_PROP_FPS)==30
    result=[]
    while True:
        ok,im=cap.read()
        if not ok:break
        result.append(measure(im[:,720:1080],True))
    assert len(result)==99
    return result
a=read_frames(clip)
new=preview/'v170-v171-explain.mp4'
b=read_frames(new)
def point(p):return np.array([p['x'],p['y']])
def dist(x,y):return round(float(np.linalg.norm(x-y)),1)
with (preview/'hand.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['動画F','秒','原画','旧手X','旧手Y','新手X','新手Y','旧移動','新移動','旧手位置差','新手位置差','旧手首側差','新手首側差'])
    for i in [*range(22,34),*range(38,48)]:
        for r in refs.get(i,[None]):
            delta=[] if r is None else [dist(point(t[i]),point(r)) for t in (a,b)]+[
                dist(np.array(t[i]['wrist'][:2]),np.array(r['wrist'][:2])) for t in (a,b)]
            line=[i,f'{i/30:.3f}',Path(r['path']).name if r else '',*point(a[i]),*point(b[i]),
                  *[dist(point(t[i]),point(t[i-1])) for t in (a,b)],*delta]
            writer.writerow(line+['']*(13-len(line)))
            print(','.join(map(str,line)))
# Crop the same region of the two full-body panels and the selected registered references.
for n,k in [(26,0),(29,1),(42,0),(42,1),(43,0)]:
    ref=refs[n][k]
    assert dist(point(b[n]),point(ref)) < dist(point(a[n]),point(ref))
    if n<30:
        wrist=lambda t:np.array(t['wrist'][:2])
        assert dist(wrist(b[n]),wrist(ref)) < dist(wrist(a[n]),wrist(ref))
assert all(b[i]['y']>b[i+1]['y'] for i in range(23,31))
assert max(dist(point(b[i]),point(b[i-1])) for i in range(43,47)) < 3.5
cmd=['ffmpeg','-v','error','-y','-i',str(new)]
graph=[]
keys=[(26,0),(29,1),(42,0),(43,0)]
for j,(i,k) in enumerate(keys):
    ref=refs[i][k]
    cmd+=['-i',str(art/ref['path'])]
    dx,dy,w,h=map(round,ref['geo'])
    graph.extend([f'[{j+1}:v]scale={w}:{h},format=rgba[art{j}]',
                  f'color=c=0xf4f5f9:s=360x720:d=1[bg{j}]',
                  f'[bg{j}][art{j}]overlay={dx}:{dy}:format=rgb:shortest=1,crop=132:116:50:216,scale=396:348[ref{j}]',
                  f'[0:v]select=eq(n\\,{i}),setpts=PTS-STARTPTS,split[l{j}][r{j}]',
                  f'[l{j}]crop=132:116:770:216,scale=396:348[after{j}]',
                  f'[r{j}]crop=132:116:50:216,scale=396:348[before{j}]',
                  f'[before{j}][after{j}][ref{j}]hstack=3:shortest=1,pad=1188:394:0:46:color=0xe6edf5,'
                  f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='{i/30:.3f} s    v170':x=18:y=9:fontsize=23:fontcolor=0x203350,"
                  f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='v171':x=414:y=9:fontsize=23:fontcolor=0x116a68,"
                  f"drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='Art   {Path(ref['path']).stem}':x=810:y=9:fontsize=23:fontcolor=0x203350[row{j}]"])
graph.append('[row0][row1][row2][row3]vstack=4[out]')
subprocess.run(cmd+['-filter_complex',';'.join(graph),'-map','[out]','-frames:v','1',str(preview/'hand-art.png')],check=True)
