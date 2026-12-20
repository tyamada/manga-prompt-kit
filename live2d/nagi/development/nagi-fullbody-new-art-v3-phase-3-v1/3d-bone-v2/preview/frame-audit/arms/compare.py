from pathlib import Path
import csv,sys,cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
sys.path.insert(0,str(dst.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,art,target,phase,starts,ends,jp
def norm(p,k):
 if p==idle or p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,k),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))

from functools import lru_cache
# Half scale anchor readings in the 500 x 512 upper-body crop.
artL=[[15,89,83,82,145,67,211],[21,89,83,79,143,67,202],[26,89,83,68,142,35,187],[34,89,83,65,128,59,179],[39,89,83,61,119,72,154],[44,89,83,61,114,73,140],[48,89,83,65,116,57,142],[51,89,83,70,112,40,142],[56,89,83,75,122,45,98],[62,89,83,81,127,67,89],[68,89,83,81,132,63,109],[75,89,83,80,146,18,149],[80,89,83,79,148,11,168],[87,89,83,80,148,54,207],[94,89,83,81,146,68,211],[105,89,83,82,145,67,211],[111,89,83,80,144,65,207],[116,89,83,75,122,51,177],[122,89,83,78,122,52,160],[128,89,83,81,129,53,137],[135,89,83,83,131,65,132],[141,89,83,85,138,71,137],[154,89,83,85,138,69,137],[159,89,83,83,137,67,144],[165,89,83,81,138,58,158],[171,89,83,81,140,58,167],[177,89,83,81,144,64,200],[183,89,83,81,146,67,211]]
modL=[[15,89,83,82,145,67,211],[21,89,83,78,145,62,208],[27,89,83,61,138,36,186],[33,89,83,60,138,61,181],[39,89,83,61,130,74,168],[45,89,83,61,123,72,152],[51,89,83,61,123,43,140],[57,89,83,74,116,49,85],[63,89,83,79,124,70,88],[69,89,83,83,138,55,109],[75,89,83,76,143,14,140],[81,89,83,75,147,14,168],[87,89,83,76,148,51,203],[93,89,83,82,145,67,211],[105,89,83,82,145,67,211],[111,89,83,80,145,66,209],[117,89,83,78,145,56,184],[123,89,83,73,136,47,164],[129,89,83,84,124,65,127],[135,89,83,85,130,59,127],[141,89,83,87,143,68,137],[153,89,83,87,143,67,138],[159,89,83,86,142,63,141],[165,89,83,83,142,57,160],[171,89,83,80,148,61,178],[177,89,83,78,145,63,201],[183,89,83,81,146,67,211]]
rest=[89,83,82,145,67,211]
bowA=[[198,*rest],[209,90,80,84,146,83,202],[222,91,82,92,150,96,199],[235,91,90,97,155,104,200],[248,91,90,97,155,102,201],[263,89,81,83,145,78,209],[278,*rest]]
bowM=[[198,*rest],[210,90,86,87,148,89,198],[222,91,90,92,158,98,204],[235,91,96,95,163,104,207],[248,91,95,95,163,104,206],[263,89,86,83,150,78,209],[278,*rest]]
def anchors(i,c,side,im):
 arr=np.array(([artL,modL][c] if not side and phase(i) in (0,1) else [bowA,bowM][c] if phase(i)==2 else [[0,*rest]]))
 q=np.array([np.interp(i,arr[:,0],a) for a in arr.T[1:]]).reshape(3,2)*2+[70,100]
 if side:q[:,0]=640-q[:,0]
 if phase(i)==3:
    yy,xx=np.where(im[236:274,:,2]<152)
    if len(xx):q[:,0]+=np.clip((xx.min()+xx.max())/2-320,-31,31)
 if c and phase(i) in (0,1,2,3):
    # Track sleeve landmarks on the two decoded images. Reject unstable matches.
    for j in range(2):
        points=np.float32(q[j]+np.array([(dx,dy) for dx in range(-18,19,6) for dy in range(-18,19,6)]))
        args=dict(winSize=(27,27),maxLevel=3)
        xy,ok,_=cv.calcOpticalFlowPyrLK(oldgray,newgray,points,None,**args)
        back,valid,_=cv.calcOpticalFlowPyrLK(newgray,oldgray,xy,None,**args)
        delta=xy-points
        good=(ok.ravel()>0)&(valid.ravel()>0)&(np.linalg.norm(back-points,axis=1)<2)&(np.linalg.norm(delta,axis=1)<[25,47][j])
        if good.sum()>=5:q[j]+=np.median(delta[good],axis=0)
 return q
def unit(v):
 return v/max(1,np.linalg.norm(v))
def profile(im,p,q,hand=None):
 v=q-p
 normal=unit(v)[::-1]*[-1,1]
 loc=p+np.linspace(.18,.82,13)[:,None]*v
 line=np.arange(-45,46)
 xy=np.rint(loc[:,None]+normal*line[:,None]).astype(int)
 x,y=xy.transpose(2,0,1)
 if hand is not None:
    m=hand[y,x]>0
    return np.array([[line[t].min(),line[t].max()] if t.sum()>=5 else [np.nan]*2 for t in m])
 b,g,r=im[y,x].astype(float).transpose(2,0,1)
 # Sleeve edges from luminance steps and violet linework.
 lum=(r+2*g+b)/4
 score=np.abs(np.gradient(lum,axis=1))+.4*np.maximum(0,200-lum)
 a=[]
 for sign in [-1,1]:
    dist=sign*line
    ix=np.where((dist>=8)&(dist<=39))[0]
    j=(score[:,ix]*np.exp(-((dist[ix]-20)/16)**2)).argmax(1)
    a.append(line[ix[j]])
 return np.array(a).T
def measure(i,im,c,side,cut):
 q=anchors(i,c,side,im)
 # Refine sleeve midpoints along their normal, preserving the manually read bend.
 for j in [0,1]:
    v=q[j+1]-q[j]
    if np.linalg.norm(v)<45:continue
    delta=np.median(profile(im,*q[j:j+2]).mean(1))
    q[j]+=unit(v)[::-1]*[-1,1]*np.clip(delta,-7,7)
 hand=None
 if not cut:
    x,y=np.rint(q[2]).astype(int)
    x0=max(0,x-118); y0=max(135,y-118)
    b,g,r=im[y0:y+118,x0:x+118].astype('int16').transpose(2,0,1)
    mask=np.uint8((r>139)&(r-g>13)&(r-b>17))
    mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((3,3),np.uint8))
    if phase(i)==2:
        # Stop at the skirt hem before the connected thigh region.
        if side:mask[:,:max(0,320-x0)]=0
        else:mask[:,max(0,320-x0):]=0
        # Reject broad continuous skin runs, never clip a separate hand
        # just because the thigh is visible elsewhere on the same row.
        for yy in range(max(0,558-y0),len(mask)):
            changes=np.flatnonzero(np.diff(np.r_[0,mask[yy],0]))
            for l,r in changes.reshape(-1,2):
                if r-l>39:mask[yy,l:r]=0
    n,lab,stats,cent=cv.connectedComponentsWithStats(mask)
    choices=[]
    for t in range(1,n):
        if stats[t,4]<120:continue
        pts=np.column_stack(np.where(lab==t)[::-1])+[x0,y0]
        dist=np.linalg.norm(pts-q[2],axis=1)
        choices.append((dist.min()+.24*np.linalg.norm(pts.mean(0)-q[2]),t,pts))
    if choices:
        cost,t,pts=min(choices)
        if cost<70:
            hand=np.zeros(im.shape[:2],np.uint8)
            hand[pts[:,1],pts[:,0]]=1
            axis=np.linalg.eigh(np.cov(pts.T))[1][:,1]
            if axis@(pts.mean(0)-q[1])<0:axis=-axis
            proj=pts@axis
            wrist=pts[proj<proj.min()+6].mean(0)
            tip=pts[proj>proj.max()-3].mean(0)
            if phase(i)==1 and not side and (126<=i<=137 or 138<=i<=163 and np.ptp(pts[:,0])>44):
                # Foreshortened palm. The thumb may be the high point of the PCA axis.
                cuff=pts[:,0]>pts[:,0].max()-7
                wrist=pts[cuff].mean(0)
                tip=pts[pts[:,0]<pts[:,0].min()+5].mean(0)
                if 126<=i<=137:
                    rim=pts[pts[:,0]<np.mean(pts[:,0])]
                    tip=rim[rim[:,1]>rim[:,1].max()-4].mean(0)
            q[2]=wrist
            q=np.vstack((q,tip))
 seg=[]
 for j in range(3):
    if j+1>=len(q) or (cut and j>0) or cut==2:
        seg.append(None);continue
    p,e=q[j:j+2]
    v=e-p
    f=profile(im,p,e,hand if j==2 else None)
    w=np.nanmedian(f[:,1]-f[:,0]+1)
    seg.append((np.array([*p,*e,np.degrees(np.arctan2(v[1],v[0])),np.linalg.norm(v),w]),f))
 return seg
import subprocess as sp
def write(n,rows):
 with (dst/n).open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
def draw(im,arms):
 pic=im.copy()
 for arm in arms:
    for j,item in enumerate(arm):
        if item is None:continue
        a,f=item
        p,e=a[:2],a[2:4]
        col=[(20,135,236),(70,193,54),(220,80,196)][j]
        cv.line(pic,tuple(p.astype(int)),tuple(e.astype(int)),col,1,cv.LINE_AA)
        v=unit(e-p)[::-1]*[-1,1]
        for z,w in zip(np.linspace(.18,.82,13),f):
            for r in w:
                if np.isfinite(r):cv.circle(pic,tuple(np.rint(p+(e-p)*z+r*v).astype(int)),1,col,-1)
 return pic[114:610,:]
@lru_cache(8)
def sample(j,p):
 im=norm(p,phase(j))
 width=Image.open(p).width
 cut=2 if width==520 else 1 if width in (1145,1138) else 0
 return im,[measure(j,im,0,z,cut) for z in [0,1]],cut
fields=['始X','始Y','終X','終Y','角度','長さ','幅']
cols=['始点差','終点差','角度差','長さ差','幅差','輪郭差']
result=[['F','動作','動作秒','種別','原画F','原画','画面側','部位','範囲']+[n+x for n in ['原画','動画'] for x in fields]+cols]
def widths(part):
    if part is None:return ['']*4
    line=part[1]
    ww=line[:,1]-line[:,0]+1
    a,c,e=[np.median(ww[j:j+3]) for j in (0,5,10)]
    return [a,c,e,round((c-(a+e)/2)/2,2)]
if __name__=='__main__':
 cap=cv.VideoCapture(str(dst.parents[1]/'psd.mp4'))
 def video(name,size):
  return sp.Popen([sys.argv[1],'-loglevel','error','-y','-f','rawvideo','-s',size,'-r','30','-pix_fmt','bgr24','-i','-','-an','-c:v','libx264','-threads','3','-crf','17','-pix_fmt','yuv420p',str(dst/name)],stdin=sp.PIPE)
 movie=video('arms.mp4','1280x536')
 cv.setNumThreads(2)
 bulges=[['F','動作','動作秒','種別','原画F','原画','画面側']+[s+k for s in ('原画','動画') for k in ('肘側幅','中央幅','袖口側幅','片側膨らみ')]]
 both=[bulges[0][:7]+['部位']+[s+k for s in ('原画','動画') for k in ('始側幅','中央幅','終側幅','片側膨らみ')]]
 record=[['F','動作秒','原画F','原画','腕周辺RGB前','腕周辺RGB後']]
 boards=[]
 anchorcap=cv.VideoCapture(str(dst.parents[3]/"psd-focus/preview/psd.mp4"))
 prev=cv.VideoCapture(str(dst.parents[3]/'3d-bone-v1/preview/psd.mp4'))
 high=[]
 for i in range(567):
  assert cap.grab() and prev.grab() and anchorcap.grab()
  im=cap.retrieve()[1][80:,:640]
  k=phase(i)
  kind,js=target(i)
  oldpic=prev.retrieve()[1][80:,:640]
  oldgray,newgray=[cv.cvtColor(pic,cv.COLOR_BGR2GRAY) for pic in (anchorcap.retrieve()[1][80:,:640],im)]
  model=[measure(i,im,1,z,0) for z in [0,1]]
  options=[(j,l,p) for j in js for l,p in (refs[j] if j>=0 else [('待機',idle)])]
  for j,l,p in options:
     ref,orig,cut=sample(j,p)
     strips=[]
     for pic in [oldpic,im]:
         parts=[]
         for side in orig:
             for item in side:
                 if item is None:continue
                 a=item[0][:4].reshape(2,2)
                 x,y=np.maximum(0,np.floor(a.min(0)-30).astype(int))
                 X,Y=np.ceil(a.max(0)+30).astype(int)
                 parts.append(cv.absdiff(pic[y:Y,x:X],ref[y:Y,x:X]).mean())
         strips.append(round(np.mean(parts),4) if parts else '')
     record.append([i,round((i-starts[k])/30,3) if k>=0 else '',j,l,*strips])
     for z in range(2):
         for m in range(3):
             ar,mo=orig[z][m],model[z][m]
             row=[i,jp[k] if k>=0 else '待機',round((i-starts[k])/30,3) if k>=0 else '',kind,j,l,'左右'[z],['上腕','前腕','手'][m],['全身','胸上','顔'][cut]]
             def vals(x):return list(x[0].round(1)) if x else ['']*7
             err=['']*6
             if ar and mo:
                 d=mo[0]-ar[0]
                 err=np.round([np.linalg.norm(d[:2]),np.linalg.norm(d[2:4]),abs((d[4]+180)%360-180),abs(d[5]),abs(d[6]),np.nanmean(abs(ar[1]-mo[1]))],1)
             if m<2:both.append(row[:8]+widths(ar)+widths(mo))
             if m==1:bulges.append(row[:7]+widths(ar)+widths(mo))
             result.append(row+vals(ar)+vals(mo)+list(err))
  j,l,p=min(options,key=lambda t:(abs(i-t[0]),Image.open(t[2]).width in (1145,1138,520)))
  ref,orig,cut=sample(j,p)
  def labelled(pic,title):
     panel=cv.copyMakeBorder(pic,40,0,0,0,cv.BORDER_CONSTANT,value=(55,38,25))
     cv.putText(panel,title,(10,26),0,.65,(240,240,240),1,cv.LINE_AA)
     return panel
  panel=np.hstack([labelled(draw(ref,orig),f'ART F{j}'),labelled(draw(im,model),f'LIVE2D F{i}   {i/30:.3f}s')])
  movie.stdin.write(panel.tobytes())
  if i in [119,130,132,162,235,517]:
     if i==119:details=[]
     wx,wy=(orig[0][2] or model[0][2])[0][:2].round().astype(int)
     details.append(np.hstack([labelled(cv.resize(a[wy-60:wy+117,wx-118:wx+75],(386,354)),txt) for a,txt in [(ref,f'ART F{j}'),(oldpic,'BEFORE'),(im,f'AFTER F{i}')]]))
     if len(details)==3:
         cv.imwrite(str(dst/f'hand-{i}.png'),np.vstack(details));details=[]
  if i in [39,51,77,132,235,324,421,517]:
     high.append(cv.resize(panel,(800,335),interpolation=cv.INTER_AREA))
  if i in [39,51,77,119,130,132,222,235,324,365,421,517]:
     x,e=(0,300) if i<198 else (136,504)
     boards.append(np.hstack([labelled(pic[188:604,x:e],txt) for pic,txt in [(ref,f'ART F{j}'),(oldpic,'BEFORE'),(im,f'AFTER F{i}')]]))
     if len(boards)==3:
         cv.imwrite(str(dst/f'compare-{i}.png'),np.vstack(boards));boards=[]
 movie.stdin.close()
 assert movie.wait()==0
 write('sleeve-profile.csv',bulges)
 write('both.csv',both)
 write('arms.csv',result);write('pixels.csv',record)
 for n in range(2):cv.imwrite(str(dst/f'arms-{n+1}.png'),np.vstack(high[n*4:n*4+4]))
 print(len(result)-1,len(record)-1)
