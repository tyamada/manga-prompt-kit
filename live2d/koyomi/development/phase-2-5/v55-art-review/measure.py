from render import *
import cv2,collections
cv2.setNumThreads(1)
def hand(im):
    roi=im[204:922,:490].copy()
    roi[:106,449:]=0
    roi[106:202,462:]=0
    roi[688:,369:]=0
    b,g,r,a=roi.astype('int16').transpose(2,0,1)
    mask=(a>=128)&(r>195)&(g>146)&(r-g<79)&(r-b>18)&(b<233)
    num,l,st,pts=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    opts=[i for i,(x,y,w,h,s) in enumerate(st) if i and 810<s<15000 and w>=26 and h>=24 and not (x+w>=488 and y<90)]
    if not opts:return [None]*3
    i=max(opts,key=lambda k:st[k,-1])
    x,y,w,h,s=st[i]
    if x+w>=490 or y==0 or x==0 or y+h>=718:return [None]*3
    closed=cv2.morphologyEx(np.pad((l[y:y+h,x:x+w]==i).astype("uint8"),5),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
    dt=cv2.distanceTransform(closed,cv2.DIST_L2,5)
    return [*np.round(pts[i]+[0,204],2),round(float(dt.max()*2),2)]
def outer(im):
    # Sample the outer edge on the viewer's left and isolate exposed coral fabric.
    roi=im[350:750,:512]
    mask=roi[:,:,3]>=128
    x=mask.argmax(1)
    y=np.arange(len(x))
    b,g,r,a=roi[y,x+np.arange(13)[:,None]].astype('float32').transpose(2,1,0)
    fabric=(r[:,8:]>130)&(r[:,8:]-g[:,8:]>44)&(r[:,8:]-b[:,8:]>28)&(a[:,8:]>160)
    dx=np.gradient(x.astype(float))
    ok=(fabric.sum(1)>=4)&(abs(dx)<=1)&(abs(np.roll(x,2)-np.roll(x,-2))<=4)&(x<410)
    lum=(.299*r+.587*g+.114*b)
    tone=np.median(lum[:,8:],axis=1)
    # Integrated dark-band width in px, corrected for edge slope and alpha.
    line=(np.clip((tone[:,None]-lum[:,:7])/np.maximum(60,tone[:,None]-40),0,1)*a[:,:7]/255).sum(1)/np.sqrt(1+dx**2)
    edge=np.where(ok,x,np.nan)
    values=[]
    for start in [0,75,150,225,300,375]:
        z=edge[start:start+25]
        values.append(float(np.nanmedian(z)) if np.isfinite(z).sum()>8 else None)
    # Width only if background separates sleeve from torso on that scanline.
    gap=cv2.morphologyEx((~mask).astype("uint8"),cv2.MORPH_OPEN,np.ones((1,5),np.uint8))
    width=np.argmax((gap>0)&(np.arange(512)>x[:,None]),axis=1)-x
    for start in [0,75,150,225,300,375]:
        z=width[start:start+25];v=z[ok[start:start+25]&(z>20)&(z<195)]
        values.append(float(np.median(v)) if len(v)>8 else None)
    return [round(float(np.median(line[ok])),2) if ok.sum()>25 else None,int(ok.sum()),*values]
def load(p):
    im=cv2.imread(str(p),-1)
    assert im.shape==(1536,1024,4),(p,im.shape)
    return im[:,:,3]>=128,hand(im)+outer(im)
def compare(a,b):
    union=cv2.bitwise_or(a.view('uint8'),b.view('uint8'))
    xor=cv2.bitwise_xor(a.view('uint8'),b.view('uint8'))
    def pct(s):
        return round(100*cv2.countNonZero(xor[s])/max(1,cv2.countNonZero(union[s])),2)
    return [pct(s) for s in [np.s_[:,:],np.s_[300:474,:496],np.s_[474:615,:496],np.s_[615:910,:496],np.s_[300:910,528:],np.s_[940:1310,:]]]
def summary(n):
    d=out/n
    data=json.loads((d/'frames.json').read_text())
    ids=sorted(range(len(data)),key=lambda i:data[i][0])
    refs=[i for i in ids if data[i][2]]
    cache={}
    for i in refs:cache[i]=load(d/f'r{i}.png')
    result=[]
    for i in ids:
        t,frame,ref=data[i]
        j=i if ref else max((k for k in refs if data[k][0]<t),key=lambda k:data[k][0])
        k=i if ref else min((k for k in refs if data[k][0]>t),key=lambda k:data[k][0])
        a,v=load(d/f'm{i}.png')
        b,u=cache[j];c,w=cache[k]
        near=j if t-data[j][0]<=data[k][0]-t else k
        kind='standing' if n=='idle-breath' or ref=='standing.png' else ('exact' if ref else 'between')
        result.append([n,i,frame,t,kind,j,data[j][0],data[j][2],k,data[k][0],data[k][2],near,*compare(a,b),*compare(a,c),*v,*u,*w])
    return result
bands='whole shoulder_band elbow_band lower_arm_band other_arm_band knees_band'.split()
keys='hand_x hand_y palm_diameter line_equiv line_samples sleeve_x362 sleeve_x437 sleeve_x512 sleeve_x587 sleeve_x662 sleeve_x737 width362 width437 width512 width587 width662 width737'.split()
head='motion id frame60 sec kind before before_sec before_art after after_sec after_art nearest'.split()+[f'{side}_{k}_xor_pct' for side in ['before','after'] for k in bands]+[f'{side}_{k}' for side in ['model','before','after'] for k in keys]
if __name__=='__main__':
    for n in names:
        d=out/n
        assert (d/'frames.json').exists()
        result=summary(n)
        with (d/'measure.csv').open('w') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(head);w.writerows(result)
        print(n,len(result),flush=True)
