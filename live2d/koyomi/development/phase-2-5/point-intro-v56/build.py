import sys,json,csv,shutil,uuid
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

src,out,adapter=map(Path,sys.argv[1:4])
sys.path.insert(0,str(adapter.parent))
import check_core as core
def motion(base,name):
    doc=json.loads((base/'motions'/(name+'.motion3.json')).read_text())
    return {z['Id']:core.curve(z['Segments']) for z in doc['Curves']}
def pose(c,t):return {k:f(t) for k,f in c.items()}
def skin(a):
    r,g,b,alpha=a.astype(np.int16).transpose(2,0,1)
    mask=(alpha>140)&(r>201)&(g>147)&(r-g<78)&(r-b>18)&(b<232)
    n,labels,st,pts=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    i=1+st[1:,4].argmax()
    return pts[i],st[i],labels==i

def cell(m,c,t):
    g=m.update(pose(c,t))
    ids=[j for j,n in enumerate(m.names) if n.startswith(('PointArmArt','KoyomiPointRise','HandR')) and m.opac[j]>.5]
    assert len(ids)==1,(t,ids)
    j=ids[0]
    tex,uv,_=m.meshes[j]
    xy=g[m.names[j]]*[512,-512]+[512,768]
    x,y=np.rint(uv.min(0)+.5).astype(int)
    w,h=np.rint(np.ptp(uv,axis=0)).astype(int)
    a=tex[y:y+h,x:x+w]
    pt,st,mask=skin(a)
    return j,pt+xy.min(0),st,(x,y,w,h),mask
# Mesh-local wrist centres, y in the bottom 224 px, hand axis from vertical.
# The last column regulates perspective as the elbow bends.
rig={
 'A05':(36,105,-6,.96),'A06':(32,111,4,.94),
 'B1':(34,110,12,.94),'B2':(34,111,18,.93),'B3':(38,114,24,.92),
 'B4':(39,116,28,.91),'B5':(42,122,32,.90),'B6':(47,131,39,.89),
 'B7':(53,143,45,.88),'A10':(57,151,55,.88),'B8':(62,155,60,.88),
 'B9':(71,161,66,.89),'B10':(78,166,72,.89),
 'B53':(65,175,66,.92),'B54':(60,174,62,.92),'B55':(54,173,58,.92),
 'B56':(49,169,48,.91),'B57':(42,166,39,.91),'B58':(39,163,34,.91),
 'B59':(36,160,30,.91),'B60':(34,159,28,.92),'B61':(32,158,26,.93),
 'B62':(30,158,25,.94),'B63':(26,157,23,.95),'B64':(24,155,21,.95),
 'B65':(23,153,18,.95),'B66':(23,146,12,.95),'B67':(23,139,5,.94),
 'B68':(23,136,2,.93),'B69':(23,134,1,.92),'B70':(24,130,-2,.91),
 'B71':(25,128,-4,.90),'B72':(25,125,-6,.89),'B73':(26,121,-8,.90),
 'B203':(59,165,53,.94),'B204':(44,162,44,.93),'B205':(36,157,35,.94),'B206':(32,155,30,.94),
 'B207':(29,153,25,.94),'B208':(25,148,17,.94),'B209':(25,139,7,.94),
 'B210':(24,128,0,.94),'B211':(24,122,-4,.94),'B212':(25,118,-7,.94)}
def mesh(m,key):
    name='PointArmArt'+key[1:] if key.startswith('A') else 'KoyomiPointRise'+key[1:]+'Arm'
    j=m.names.index(name)
    tex,uv,_=m.meshes[j]
    x,y=np.rint(uv.min(0)+.5).astype(int)
    w,h=np.rint(np.ptp(uv,axis=0)).astype(int)
    return j,(slice(y,y+h),slice(x,x+w)),tex[y:y+h,x:x+w]
def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def sleeve(src,tile,params):
    x0,v,deg,scale=params
    h,w=tile.shape[:2]
    y0=h-224+v
    # Fit the ribbing inside the packed mesh and retain the finger silhouette.
    ang=np.deg2rad(deg)
    sn,cs=np.sin(ang),np.cos(ang)
    cx=max(x0,round(32*cs+18*sn))
    cx=max(x0,32) if deg<=26 else max(cx,34)
    if v==105:cx+=2
    if deg>=48:cx+=3
    dx=cx-x0
    y,x=np.indices((h,w),dtype=np.float32)
    u=(x-cx)*cs-(y-y0)*sn
    d=(x-cx)*sn+(y-y0)*cs
    # Parameterize cross-sections independently of the angle of the hand.
    theta=np.deg2rad(min(34,deg*.78))
    bend=np.sin(theta)
    radius=scale*48
    length=np.clip((y0-116)/205,.55,1.)
    length*=1-.44*smooth((y0-255)/75)*smooth((450-y0)/70)
    low=y0-65*length
    start=min(105,low-48)
    def spans(a):
        mask=a[:,:,3]>115
        l=mask.argmax(1);r=a.shape[1]-1-mask[:,::-1].argmax(1)
        return (l+r)/2,r-l+1
    ct,wd=spans(tile)
    cc,ww=spans(src)
    # Bend the last rings across the wrist without clipping either side of the atlas.
    z=y.copy()
    for _ in range(6):
        f=smooth((z-low+39)/(y0-low+39))
        mid=radius+2+(ct[int(start)]-radius-2)*np.clip((low-z)/(low-start),0,1)**1.48
        centre=mid+(cx-mid)*f**2.3
        slope=(x-centre)*np.tan(theta)
        z=y+np.clip(slope,-32,32)*smooth((z-low+64)/(y0-low+40))
    Y=np.interp(z,[start,low,y0,y0+25],[115,388,453,478])
    wid=np.interp(Y,np.arange(len(ww)),ww)
    width=wid*scale*(1+.025*f)+8*np.exp(-((z-(low+start)*.5)/34)**2)
    width+=6*np.exp(-((z-low)/28)**2)
    # Bias the outer elbow toward the reference arc, then ease into the forearm.
    arc=np.exp(-((z-min(202,low-42))/47)**2)
    centre-=arc*(8+8*smooth((deg-5)/30))
    width+=6*arc
    centre=np.maximum(centre,width*.5+1.5)
    weight=smooth((z-start)/48)
    centre=centre*weight+ct[:,None]*(1-weight)
    width=width*weight+wd[:,None]*(1-weight)
    X=(x-centre)*wid/np.maximum(1,width)+np.interp(Y,np.arange(len(cc)),cc)
    Y+=(X-36)*.22*smooth((Y-405)/42)
    patch=cv2.remap(src,X.astype('float32'),Y.astype('float32'),cv2.INTER_LINEAR)
    edge=z-y0-1+np.minimum(14,np.maximum(abs(x-cx)-17,0)**2*.035)
    edge+=np.minimum(10,np.maximum(cx-x-15,0)*.4)
    edge=np.where(y<y0-43,-50,edge)
    patch[edge>0]=0
    hem=(edge>-2.4)&(edge<=0)&(patch[:,:,3]>100)
    patch[hem,:3]=[110,48,45]
    patch[(y>y0+34)]=0
    hand=cv2.warpAffine(tile,np.float32([[1,0,dx],[0,1,0]]),(w,h))
    red,green,blue,alpha=hand.astype('int16').transpose(2,0,1)
    skin=(red-green<78)&(green>124)&(red>168)&(alpha>80)&(y>y0-43)
    near=cv2.dilate(skin.astype('uint8'),np.ones((7,7),np.uint8))>0
    keep=(near|(y>y0+10))&(d>-11)&(y>y0-42)
    keep&=~((red-green>65)&(green<139)&(blue>green-18)&(y<y0+9))
    if deg>60:keep&=~((red-green>59)&(green<135)&(blue>green-14)&(d<38))
    hand[~keep]=0
    # Fill only inside the rib opening; the sleeve is the foreground layer.
    # A tapered wrist bridges the inside of the cuff to the palm.
    side=(x-cx)*np.cos(theta)-(y-y0)*np.sin(theta)
    across=side-np.clip(edge,0,16)*max(0,sn-.42)*.9
    seam=((across/22)**2+((edge-3)/17)**2<1)&(y>y0-29)&(d>-14)&(hand[:,:,3]<105)
    hand[seam]=[242,188,155,255]
    hand[seam&(across<-15)]=[198,132,108,255]
    hand[seam&(np.abs(across)>20)]=[110,62,52,255]
    if 0<=deg<=45:
        join=(edge>0)&(edge<11)&(abs(across)<18)&(hand[:,:,3]>104)
        shade=smooth((edge-1)/9)[:,:,None]
        wrist=([205,139,109]+smooth(edge/9)[:,:,None]*[40,60,61])
        hand[join,:3]=(hand[:,:,:3]*shade+wrist*(1-shade))[join]
    result=np.asarray(Image.alpha_composite(Image.fromarray(hand),Image.fromarray(patch))).copy()
    # Round the foreshortened elbow behind the ribbing in the turn.
    if deg>=48:
        lift=np.interp(deg,[48,55,60,66,72],[-37,-32,-27,-21,-13])
        centreX=43
        centreY=y0+lift
        radius=np.hypot((x-centreX)/40,(y-centreY)/36)
        cap=np.zeros_like(result)
        shade=smooth((y-centreY-12+.22*(x-centreX))/6)+.3*smooth((radius-.82)/.1)
        pigment=[232,112,106]-shade[:,:,None]*[43,29,26]
        edgeShade=smooth((radius-.92)/.06)[:,:,None]
        cap[:,:,:3]=pigment*(1-edgeShade)+edgeShade*[120,52,50]
        cap[:,:,3]=np.clip((1-radius)*38,0,1)*255
        result=np.asarray(Image.alpha_composite(Image.fromarray(cap),Image.fromarray(result))).copy()
    count,labels,stats,_=cv2.connectedComponentsWithStats((result[:,:,3]>63).astype('uint8'))
    for i in range(1,count):
        if stats[i,-1]<120:result[labels==i]=0
    # Remove atlas fringe pixels not connected to the arm.
    valid=(result[:,:,3]>125).astype('uint8')
    valid=cv2.morphologyEx(valid,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    result[(cv2.dilate(valid,np.ones((3,3),'uint8'))==0)&((y<y0+4)|(deg>60))]=0
    if deg>=48:
        # Restrict clean-up to stray red texels immediately above the fingers.
        red=(result[:,:,0].astype(int)-result[:,:,1]>60)&(result[:,:,1]<138)&(result[:,:,2].astype(int)-result[:,:,1]>-14)
        result[red&(x>cx+36)&(y<y0-1)&(y>y0-43)]=0
    k=smooth((y-start)/32)[:,:,None]
    return np.rint(tile*(1-k)+result*k).astype('uint8')
def trim(tile):
    # Remove the old projections just inside the elbow, without touching the fingers.
    body=(tile[:,:,3]>83).astype('uint8')
    opened=cv2.morphologyEx(body,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    keep=cv2.dilate(opened,np.ones((5,5),'uint8'))
    y,x=np.indices(body.shape)
    a=tile.copy()
    a[(x>48)&(y>110)&(y<len(a)-98)&(keep==0)]=0
    return a
def build():
    m=core.Model(src)
    dst=out/'実行モデル'
    old='koyomi-point-intro-v55'
    new='koyomi-point-intro-v56'
    shutil.copytree(src,dst)
    for path in dst.glob(old+'.*'):
        dest=path.with_name(path.name.replace(old,new))
        path.rename(dest)
        if dest.suffix=='.json':
            data=json.loads(dest.read_text().replace(old,new).replace('自己紹介 v55','自己紹介 v56'))
            if '.vtube.' in dest.name:
                data['ModelID']=uuid.uuid5(uuid.NAMESPACE_URL,new).hex
                for h in data['Hotkeys']:h['HotkeyID']=uuid.uuid5(uuid.NAMESPACE_URL,new+'/'+h['Name']).hex
            dest.write_text(json.dumps(data,ensure_ascii=False)+'\n')
    refs=json.loads(next(dst.glob('*.model3.json')).read_text())['FileReferences']
    texids=core.ptr('GetDrawableTextureIndices',core.I)(m.model)
    source=mesh(m,'A04')[2]
    atlases={}
    for key,params in rig.items():
        j,box,tile=mesh(m,key)
        fn=refs['Textures'][texids[j]]
        if fn not in atlases:atlases[fn]=m.meshes[j][0].copy()
        atlases[fn][box]=sleeve(source,tile,params)
    for key in ['B198','B199','B200','B201','B202','B252','B253','B258','B11','B51','B52']:
        j,box,tile=mesh(m,key)
        fn=refs['Textures'][texids[j]]
        if fn not in atlases:atlases[fn]=m.meshes[j][0].copy()
        atlases[fn][box]=trim(tile)
    for fn,a in atlases.items():
        Image.fromarray(a).save(dst/fn,compress_level=4)
    print(len(rig),list(atlases))
if __name__=='__main__':build()
