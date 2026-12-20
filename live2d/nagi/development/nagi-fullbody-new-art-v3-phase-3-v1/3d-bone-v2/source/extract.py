from pathlib import Path
import csv, sys, subprocess
from psd_tools import PSDImage
root=Path(__file__).resolve().parents[2]/'original'
w=Path(sys.argv[1])
# Reuse only parameter definitions and the unused opposite-side palm control from this phase.
subprocess.run([sys.executable,'-B',root/'source/art.py',w],check=True)
rows=[s for s in (w/'draw.txt').read_text().splitlines() if s.startswith('PalmL|')]
assert len(rows)==1
(w/'draw.txt').write_text('\n'.join(rows))
fill=root/'parts-v3-fill'
with (fill/'supplements.csv').open() as f:owner={r['layer']:r['moves_with'] for r in csv.DictReader(f)}
psd=PSDImage.open(fill/'nagi-v3-underpaint.psd')
assert len(psd)==131 and len(owner)==52
# Fresh visible cuts, only concealed areas from the supplement PSD.
visible=PSDImage.open(w/'nagi-v3-visible.psd')
cut={p.name:p for p in visible}
assert len(cut)==79
data=[]
for i,p in enumerate(psd,1):
    n=p.name
    if n in cut:
        assert p.bbox==cut[n].bbox,n
        p=cut[n]
    tile=p.topil()
    tile.save(w/(n+'.png'))
    data.append(f'{n} {owner.get(n,n)} {p.left} {p.top} {tile.width} {tile.height} {i} {int(p.visible)}')
(w/'layers.txt').write_text('\n'.join(data))
# Recompose only the neutral contact edges of the underpaint in the new order.
# For a foreground alpha a and hair alpha h, the equivalent foreground
# colour is (1-h)*skin + h*hair when the order is reversed.
import numpy as np
from PIL import Image
for target in ('Add_Skin','Add_EarRim_L','Add_EarRim_R'):
    foreground=next(p for p in psd if p.name==target)
    img=foreground.topil().convert('RGBA')
    edge=Image.new('RGBA',img.size)
    for layer in psd:
        if layer.name.startswith(('Hair_Fall_', 'Add_LockJoin_')):
            edge.alpha_composite(layer.topil().convert('RGBA'),(layer.left-foreground.left,layer.top-foreground.top))
    mat=np.array(img)
    hair=np.asarray(edge,dtype=float)
    h=hair[:,:,3:]/255
    mat[:,:,:3]=np.where(mat[:,:,3:]>0,np.rint(mat[:,:,:3]*(1-h)+h*hair[:,:,:3]),mat[:,:,:3])
    # Keep three dark outline contacts opaque to avoid double rounding of 8-bit alpha.
    if target=='Add_Skin':
        for x,y in [(358,174),(355,179),(354,180)]:
            mat[y-foreground.top,x-foreground.left,3]=255
    Image.fromarray(mat).save(w/(target+'.png'))
with (w/'parameters.txt').open('a') as f:f.write('\nReveal 0 1 0\n')
with (w/'parameters.txt').open('a') as f:f.write('DepthR -1 1 0\nDepthL -1 1 0\nSeparate 0 1 0\n')

# Isolate the painted hands from the full-body v3 key illustrations.
from PIL import Image,ImageDraw
import numpy as np
def isolate(name,src,anchor,quarter,polygon):
    art=Image.open(root.parents[1]/'nagi-fullbody-new-art-v3/art'/(src+'.png')).convert('RGBA')
    mask=Image.new('L',art.size)
    ImageDraw.Draw(mask).polygon(polygon,fill=255)
    rgba=np.array(art)
    rgba[:,:,3]=np.minimum(rgba[:,:,3],np.array(mask))
    x,y=anchor
    pad=Image.fromarray(rgba).crop((x-100,y-100,x+100,y+100))
    pad=pad.rotate(quarter*90)
    tile=pad.crop((48,86,152,194))
    if name=='PalmR':
        import cv2
        a=np.array(tile)
        _,lab,stats,_=cv2.connectedComponentsWithStats(np.uint8(a[:,:,3]>24))
        group=1+stats[1:,4].argmax()
        keep=cv2.dilate(np.uint8(lab==group),np.ones((3,3),np.uint8))
        a[:,:,3]*=keep
        tile=Image.fromarray(a)
    if name in ('FrontPalm','PalmR'):
        # Keep separate distal regions, overlapping the stationary roots by two pixels.
        a=np.array(tile)
        Y,X=np.indices(a.shape[:2])
        if name=='FrontPalm':
            keep=Image.new('L',tile.size)
            ImageDraw.Draw(keep).polygon([(0,32),(25,23),(33,19),(44,11),(52,9),(61,11),(66,15),(70,21),(92,23),(92,65),(0,65)],fill=1)
            a[:,:,3]*=np.asarray(keep)
            lines=[(29,34,16,47),(43,41,53,51),(54,38,66,45),(61,32,72,36),(67,24,76,26)]
        else:
            a[:,:,3][(X<12)|((X<33)&(Y<36))|((X<26)&(Y>64))]=0
            lines=[(30,46,16,61),(44,67,41,94),(55,68,59,97),(65,64,72,88),(74,58,84,72)]
        dist=[];along=[]
        for x,y,tx,ty in lines:
            dx,dy=tx-x,ty-y
            f=((X-x)*dx+(Y-y)*dy)/(dx*dx+dy*dy)
            along.append(f*np.hypot(dx,dy))
            dist.append((X-x-dx*f.clip(0,1))**2+(Y-y-dy*f.clip(0,1))**2)
        group=np.argmin(dist,axis=0)
        palm=a.copy()
        for k,label in enumerate(['Thumb','Index','Middle','Ring','Little']):
            band=(group==k)&(along[k]>=-1)&(dist[k]<53)
            tip=a.copy()
            tip[:,:,3]*=band
            palm[:,:,3][band&(along[k]>=1.5)]=0
            Image.fromarray(tip).save(w/(name+label+'.png'))
        tile=Image.fromarray(palm)
    tile.save(w/(name+'.png'))
isolate('PalmR','wave-03',(206,269),2,[(154,178),(237,178),(244,225),(241,235),(222,258),(217,268),(207,271),(197,271),(192,262),(154,240)])
isolate('OfferPalm','explain-03',(211,374),1,[(128,349),(190,349),(202,361),(209,365),(214,373),(214,381),(207,386),(193,395),(136,402)])
isolate('ThanksR','bow-03',(275,500),0,[(265,501),(275,502),(285,499),(294,518),(294,551),(290,552),(287,548),(290,571),(283,576),(274,562),(266,535)])
isolate('ThanksL','bow-03',(361,500),0,[(351,499),(362,502),(371,501),(372,534),(365,557),(353,575),(347,570),(349,546),(345,552),(342,550),(342,517)])
with (w/'parameters.txt').open('a') as par:par.write('UpperR -1 1 0\nUpperL -1 1 0\n')
with (w/'parameters.txt').open('a') as par:par.write('Fan 0 1 0\n')

with (w/'parameters.txt').open('a') as par:par.write('LevelR -1 1 0\nLevelL -1 1 0\nLevelLip -1 1 0\n')

with (w/'parameters.txt').open('a') as par:par.write('LockCarry -1 1 0\nLockCurve 0 1 0\n')
with (w/'parameters.txt').open('a') as par:par.write('HeadDip 0 1 0\n')

with (w/'parameters.txt').open('a') as par:par.write('Fold 0 1 0\n')
with (w/'parameters.txt').open('a') as par:par.write('Reach 0 1 0\n')

# Palm facing the camera, cut from the same full-body drawing as the reference.
isolate('FrontPalm','explain-02',(203,363),1,[(158,319),(176,320),(194,340),(200,347),(206,358),(208,366),(205,373),(196,379),(196,392),(156,392)])
with (w/'parameters.txt').open('a') as par:par.write('Front 0 1 0\n')
# Map source illustrations to the reference chart, then isolate the hand
# with a skin/ink matte. No previous model meshes or motion curves are used.
import cv2 as cv
sys.path.insert(0,str(root.parents[1]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import art,refs,phase
def hand_tile(name,i,cx,cy,rot,clip):
    pic=art(refs[i][0][1],phase(i))
    pic=cv.warpAffine(pic,np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024))
    b,g,r=pic.astype(np.int16).transpose(2,0,1)
    alpha=np.uint8(np.clip((r-b-1)*26,0,255))
    area=np.zeros_like(alpha)
    cv.fillPoly(area,[np.int32(clip)],255)
    mask=cv.bitwise_and(alpha,area)
    mat=cv.getRotationMatrix2D((cx,cy),rot,1)
    mat[:,2]+=[52-cx,14-cy]
    tile=cv.warpAffine(np.dstack((pic,mask)),mat,(104,108))
    if name=='SpreadHand':
        rgb=tile[:,:,:3]
        tile[:,:,:3]=cv.addWeighted(rgb,1.65,cv.GaussianBlur(rgb,(3,3),.8),-.65,0)
    cv.imwrite(str(w/(name+'.png')),tile)
hand_tile('NarrowHand',51,150,379,53,[(96,426),(99,407),(138,374),(143,374),(151,374),(159,382),(156,398),(122,424)])
hand_tile('ReleaseHand',137,187,356,107,[(103,353),(127,317),(166,323),(193,341),(194,365),(176,381),(108,382)])
hand_tile('CurlHand',135,199,361,95,[(134,365),(146,318),(182,325),(208,350),(209,374),(171,401),(133,389)])
hand_tile('SpreadHand',132,201,364,75,[(145,383),(157,321),(186,336),(201,349),(207,360),(206,375),(184,398),(152,396)])
import shutil
shutil.copyfile(w/'NarrowHand.png',w/'OpeningOffer.png')

# Sleeve folds in the local coordinates of the rotating joint.
# Separate the visible fingertips on the oblique and partially folded views.
# Endpoints are in the local 104 x 108 wrist tile.
tips={
    'OfferPalm':[(37,49,37,72),(55,58,69,82),(61,53,71,77),(66,47,73,70),(69,40,73,56)],
    'SpreadHand':[(22,36,9,46),(38,46,51,67),(49,44,62,60),(57,41,70,55),(64,34,74,43)],
    'CurlHand':[(31,49,23,65),(47,55,58,72),(54,50,65,65),(62,45,70,57),(66,38,74,43)],
    'ReleaseHand':[(43,51,39,71),(59,64,73,89),(65,59,81,88),(72,53,84,78),(77,49,85,68)]
}
# Side views. Segment endpoints follow visible strokes, including the
# short exposed portions between overlapping fingers.
tips['ThanksR']=[(67,44,68,64),(61,57,65,84),(56,57,60,89),(51,55,55,82),(46,51,51,74)]
tips['ThanksL']=[(103-x,y,103-u,v) for x,y,u,v in tips['ThanksR']]
tips['NarrowHand']=[(65,42,68,60),(61,52,61,72),(56,52,57,78),(52,50,53,72),(48,46,49,65)]
tips['OpeningOffer']=tips['NarrowHand']
tips['RelaxR']=[(25,40,24,60),(9,54,16,77),(13,53,20,74),(16,55,21,70),(17,55,22,65)]
tips['RelaxL']=[(32-x,y,32-u,v) for x,y,u,v in tips['RelaxR']]
for src,dest in [('Hand_L','RelaxR'),('Hand_R','RelaxL')]:
    shutil.copyfile(w/(src+'.png'),w/(dest+'.png'))
for name,segments in tips.items():
    img=np.array(Image.open(w/(name+'.png')).convert('RGBA'))
    y,x=np.indices(img.shape[:2])
    dist=[];along=[]
    for x0,y0,x1,y1 in segments:
        dx,dy=x1-x0,y1-y0
        u=((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy)
        along.append(u*np.hypot(dx,dy))
        dist.append((x-x0-dx*u.clip(0,1))**2+(y-y0-dy*u.clip(0,1))**2)
    nearest=np.argmin(dist,axis=0)
    hand=img.copy()
    union=hand[:,:,3].copy()*0
    for j,n in enumerate(('Thumb','Index','Middle','Ring','Little')):
        region=(nearest==j)&(along[j]>-1.5)&(dist[j]<49)
        digit=img.copy()
        digit[:,:,3]*=region
        assert np.count_nonzero(digit[:,:,3]>100)>6,(name,n)
        hand[:,:,3][region&(along[j]>1.8)]=0
        union=np.maximum(union,digit[:,:,3])
        Image.fromarray(digit).save(w/(name+n+'.png'))
    assert np.array_equal(np.maximum(union,hand[:,:,3]),img[:,:,3])
    Image.fromarray(hand).save(w/(name+'.png'))
def cloth(name,i,center,angle,poly,edge):
    p=refs[i][0][1]
    if i in (130,315):
        rgba=cv.imread(str(p),-1)
        pic=rgba[:,:,:3]
    else:
        pic=cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024))
    region=np.zeros(pic.shape[:2],np.uint8)
    cv.fillPoly(region,[np.int32(poly)],255)
    if i in (130,315):
        region[(rgba[:,:,3]<210)|(pic[:,:,0]<96)|(pic[:,:,2]>pic[:,:,0]+12.)]=0
    else:
        region[(pic[:,:,1]>233)|(pic[:,:,0]<107)]=0
    mask=np.uint8(255*np.clip(cv.distanceTransform(region,cv.DIST_L2,5)/edge,0,1))
    if i==39:
        # Keep dark fold lines and the lower sleeve shadow legible at runtime scale.
        pic=cv.addWeighted(pic,1.5,cv.GaussianBlur(pic,(3,3),.8),-.5,0)
    mat=cv.getRotationMatrix2D(center,angle,1)
    half=64 if name=='TurnCrease' else 48
    mat[:,2]+=np.array([half,half])-center
    tile=cv.warpAffine(np.dstack((pic,mask)),mat,(2*half,2*half))
    cv.imwrite(str(w/(name+'.png')),tile)
cloth('TuckLine',315,(387,335),2,[(365,312),(381,292),(393,299),(390,331),(397,360),(389,376),(373,378),(367,350)],6)
cloth('TurnCrease',47,(200,331),-15,[(161,320),(196,298),(224,304),(220,331),(231,363),(226,383),(215,390),(192,388),(172,371)],2)
cloth('WaveFold',51,(214,329),40,[(183,329),(195,319),(214,311),(228,310),(235,317),(229,333),(217,343),(198,361),(183,364),(168,349)],7)
cloth('BentFold',39,(183,320),-29,[(165,341),(176,321),(196,300),(217,289),(233,311),(222,333),(218,347),(222,374),(204,385),(184,377)],3)
cloth('RoundCuff',130,(203,362),68,[(191,337),(207,325),(219,310),(234,314),(243,330),(248,347),(249,359),(244,375),(235,385),(217,389),(194,384),(197,375),(199,367),(198,356),(196,348),(192,345)],3)
with (w/'parameters.txt').open('a') as par:
    par.write('TuckLine 0 1 0\n')
    par.write('ShoulderFit -1 1 0\n')
    par.write('WaistBend 0 1 0\n')
    par.write('SleeveProfile -1 1 0\nTurnCrease 0 1 0\n')
    par.write('ClothTurn -1 1 0\n')
    par.write('CuffEase -1 1 0\n')
    for n in ('WaveFold','BentFold','RoundCuff','Uncurl','SleeveTuck'):par.write(n+' 0 1 0\n')

with (w/'parameters.txt').open('a') as par:
    for side in 'RL':
        for p in ['ArmTwist','ForeTwist','HandPitch','HandRoll','HandDepth']:
            par.write(f'{p}{side} -1 1 0\n')
        for p in ['CuffOpen','ThumbCurl','IndexCurl','MiddleCurl','RingCurl','LittleCurl']:
            par.write(f'{p}{side} 0 1 0\n')

with (w/'parameters.txt').open('a') as par:
    par.write('SeparateFingersR 0 1 0\nSeparateFingersL 0 1 0\nSleeveRoll 0 1 0\n')

from psd_tools.api.layers import PixelLayer
dest=Path(__file__).resolve().parents[1]
parts=PSDImage.new('RGBA',(640,1024),(0,0,0,0))
extra=[]
for line in data:
    name,n,x,y,width,height,index,show=line.split()
    tile=Image.open(w/(name+'.png')).convert('RGBA')
    def store(label,img):
        PixelLayer.frompil(img,parts,name=label,top=int(y),left=int(x))
    if name in ('Cuff_L','Cuff_R'):
        yy,xx=np.indices((tile.height,tile.width))
        u=xx if name.endswith('_L') else tile.width-1-xx
        lip=yy>=19+.21*(u-13)-.012*(u-13)**2
        for label,mask in [(name,~lip),(name.replace('Cuff','CuffLip'),lip)]:
            rgba=np.array(tile)
            # Back the moving rim with three rows of opaque fabric from the same cut.
            if label==name:
                mask=mask|((yy<22+.21*(u-13)-.012*(u-13)**2)&(rgba[:,:,3]==255))
            rgba[:,:,3]*=mask
            piece=Image.fromarray(rgba)
            piece.save(w/(label+'.png'))
            store(label,piece)
            if label!=name:extra.append(line.replace(name,label,1))
    elif name in ('Hand_L','Hand_R'):
        tag='Relax'+('R' if name.endswith('_L') else 'L')
        rem=np.array(tile)
        for digit in ('Thumb','Index','Middle','Ring','Little'):
            a=np.array(Image.open(w/(tag+digit+'.png')))
            rem[:,:,3][a[:,:,3]>0]=0
            store(tag+digit,Image.fromarray(a))
        store(tag,Image.fromarray(rem))
    else:store(name,tile)
(w/'layers.txt').write_text('\n'.join(data+extra))
parts.save(dest/'nagi-3d-bone-v2.psd')
# Verify visible-only layers after PSD roundtrip.
im=Image.new('RGBA',(640,1024))
for layer in PSDImage.open(dest/'nagi-3d-bone-v2.psd'):
    if layer.name not in owner:
        im.alpha_composite(layer.topil(),(layer.left,layer.top))
orig=Image.open(root.parents[1]/'nagi-fullbody-new-art-v3/art/idle.png')
assert np.array_equal(np.array(im),np.array(orig))
import shutil
shutil.copyfile(w/'compare.png',dest/'preview/cuts.png')
shutil.copyfile(w/'audit.json',dest/'preview/cuts.json')
with (w/'parameters.txt').open('a') as p:
    for sd in 'RL':
        for digit in ('Thumb','Index','Middle','Ring','Little'):
            print(digit+'Fan'+sd,-1,1,0,file=p)
        print('HumerusFit'+sd,-1,1,0,file=p)
        print('RadiusFit'+sd,-1,1,0,file=p)
        print('UpperTaper'+sd,-1,1,0,file=p)
        print('LowerTaper'+sd,-1,1,0,file=p)
        print('Rim'+sd,-1,1,0,file=p)
