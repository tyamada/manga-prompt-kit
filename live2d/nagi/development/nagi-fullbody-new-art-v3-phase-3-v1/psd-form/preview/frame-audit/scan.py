from pathlib import Path
import sys, csv, json, collections
import cv2 as cv
import numpy as np
out=Path(__file__).resolve().parent
dev=out.parents[3]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import phase,starts,ends,refs,idle,target,art,jp
w=Path(sys.argv[1])
raw=np.memmap(w/'raw.bin',mode='r',dtype=np.uint8,shape=(567,4*640*1024))
def core(i):return raw[i,:640*1024*3].reshape(1024,640,3)[:,:,::-1]
def cov(i):return raw[i,640*1024*3:].reshape(1024,640)
pos=collections.defaultdict(list)
for line in (w/'centres.txt').read_text().splitlines():
 if line.startswith('center,'):
    _,n,x,y,o=line.split(',')
    pos[n].append([float(x),float(y),float(o)])
pos={n:np.array(a) for n,a in pos.items()}
def rect(i,key,box):
 x,y=np.rint(pos[key][i,:2]).astype(int)
 l,t,r,b=box
 return np.s_[max(0,y+t):y+b,max(0,x+l):x+r]
def coords(i):
 return [rect(i,'Hair_Crown',(-48,6,48,52)),rect(i,'Lip_Top',(-24,9,24,34)),rect(i,'Shoulder_L',(-51,-12,12,50))]
def info(i):
 alpha=cov(i)
 mask=(alpha>64).astype('uint8')
 _,lab,st,_=cv.connectedComponentsWithStats(mask,8)
 # Largest connected component is body
 main=1+st[1:,4].argmax()
 ids=[j for j in range(1,len(st)) if j!=main and st[j,4]>=4]
 points=[tuple(map(int,st[j])) for j in sorted(ids,key=lambda j:-st[j,4])]
 # enclosed near-background pixels inside the silhouette
 f=(alpha<48).astype('uint8')
 cv.floodFill(f,None,(0,0),0)
 boxes=coords(i)
 # Dark valleys in opacity even if a crack is open to the exterior
 valley=(cv.morphologyEx(alpha,cv.MORPH_CLOSE,np.ones((5,5),np.uint8)).astype(int)-alpha>70)
 return [sum(p[4] for p in points),*map(lambda b:int(f[b].sum()),boxes),*map(lambda b:int(valley[b].sum()),boxes),int(f[206:469,150:480].sum())],points
def norm(p,k):
 if p==idle or p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,k),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
def write(n,rows):
 with (out/n).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def region(k,p):
 if k<4:return '上半身と腕',np.s_[48:610,0:640]
 if k==4:return '顔',np.s_[98:207,244:416]
 if 'blink' in p.name:return '目',np.s_[135:164,280:366]
 if 'midpoints' in str(p):return '目と口',np.s_[135:194,280:366]
 return '口',np.s_[171:193,307:340]
def main():
 import shutil, concurrent.futures as futures
 cv.setNumThreads(1)
 pool=futures.ThreadPoolExecutor(3)
 writes=[]
 cap=cv.VideoCapture(str(out.parent/'psd.mp4'))
 assert cap.get(5)==30
 cache={};names=[];rows=[];details=[];ui=[];points={}
 for i in range(567):
    ok,v=cap.read()
    assert ok and v.shape==(1104,1200,3)
    im=v[80:,:640].copy()
    k=phase(i)
    mode,targets=target(i)
    links=[]
    for j in targets:
        for label,p in refs[j] if j>=0 else [('待機',idle)]:
            if p not in cache:
                a=norm(p,k);cache[p]=(len(cache),a)
                names.append(p.relative_to(dev).as_posix())
            idx,a=cache[p]
            zone,b=region(k,p)
            err=round(float(cv.absdiff(a[b],im[b]).mean()),3)
            details.append([i,'%.3f'%(i/30),mode,j if j>=0 else '',label,names[idx],zone,err])
            links.append([j,label,idx,zone,err])
    vals,points[i]=info(i)
    if not i:prev=im
    diff=cv.absdiff(im,prev).max(2)
    d=cv.absdiff(core(i),core(max(i-1,0))).max(2)
    me=round(float(cv.absdiff(core(i),im).mean()),3)
    change=[int((z>25).sum()) for z in [diff,d,d[:210,210:430],d[220:480,165:455],d[805:]]]
    title=jp[k] if k>=0 else '待機'
    rows.append([i,'%.3f'%(i/30),title,mode,*change,me,*vals])
    ui.append([title,mode,links,change[1],*vals[:4]])
    prev=im
    if i%9==0:sheet=np.zeros((3072,1920,3),np.uint8)
    y,x=divmod(i%9,3)
    sheet[y*1024:y*1024+1024,x*640:x*640+640]=im
    if i%9==8:
        writes.append(pool.submit(cv.imwrite,str(out/('video-%02d.webp'%(i//9))),sheet,[cv.IMWRITE_WEBP_QUALITY,93]))
        if len(writes)>4:assert writes.pop(0).result()
 assert not cap.read()[0]
 for job in writes:assert job.result()
 pool.shutdown()
 earlier=out.parents[2]/'psd-motion/preview/frame-audit'
 assert names==json.loads((earlier/'data.js').read_text(encoding='utf8').split('const paths=')[1].strip().rstrip(';'))
 for page in earlier.glob('ref-*.webp'):shutil.copyfile(page,out/page.name)
 write('frames.csv',[['F','通し秒','動作','照合','動画変化','Core変化','頭部変化','肩袖周辺変化','足元変化','動画Core平均差','独立小片面積','頭髪内空白','顎下内空白','左肩付近内空白','頭髪細溝','顎下細溝','左肩付近細溝','上体内空白'],*rows])
 write('references.csv',[['F','通し秒','照合','参照F','原画名','原画','対象','RGB平均差'],*details])
 (out/'data.js').write_text('const frames='+json.dumps(ui,ensure_ascii=False)+';\nconst paths='+json.dumps(names,ensure_ascii=False)+';\n',encoding='utf8')
 (w/'points.json').write_text(json.dumps(points))
 print(len(rows),len(details),len(cache),collections.Counter(r[3] for r in rows))
if __name__=='__main__':main()
