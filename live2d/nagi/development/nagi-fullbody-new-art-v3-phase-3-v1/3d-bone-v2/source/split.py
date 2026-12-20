"""Partition the visible samples of idle.png. No paint, resampling or old rig inputs."""
from pathlib import Path
import csv, hashlib, json, colorsys
import numpy as np
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

import sys
out=Path(sys.argv[1])
src=Path(__file__).resolve().parents[3]/'nagi-fullbody-new-art-v3/art/idle.png'
im=Image.open(src)
assert im.mode=='RGBA' and im.size==(640,1024)
a=np.array(im)
r,g,b,alpha=a.astype(int).transpose(2,0,1)
y,x=np.indices(alpha.shape)
vis=alpha>0
ids=np.zeros_like(alpha)
names=['Transparent']
def put(name,mask):
    if name not in names:names.append(name)
    ids[mask&vis]=names.index(name)
def line(t,*coords):
    return np.interp(t,coords[::2],coords[1::2])
def X(*p):return line(y,*p)
def Y(*p):return line(x,*p)
def rect(l,t,h,k):return (x>=l)&(x<=h)&(y>=t)&(y<=k)
def band(l,h):return (x>=l)&(x<h)

# Back hair has several visible islands separated by sleeves and shoulders.
put('Hair_Back_Center',vis)
for s,u in [('L',x),('R',639-x)]:
    side=u<320
    put('Hair_Back_Main_'+s,side&(u<X(95,280,150,267,205,263,250,255,360,248,470,242)))
    put('Hair_Back_Edge_'+s,side&(u<X(100,258,160,255,200,252,250,241,300,226,350,211,390,202,420,202,440,207)))
    put('Hair_Back_Wisp_'+s,side&(y>=316)&(u<X(315,215,350,204,380,199,405,198,421,199,435,203)))
    leg=side&(y>=540)&(u>=240)
    put('Thigh_'+s,leg)
    put('Calf_'+s,leg&(y>=685))
    put('Sock_'+s,leg&(y>=line(u,255,747,265,753,280,755,294,753,304,748)))
    put('Shoe_'+s,leg&(y>=line(u,266,936,274,926,282,921,290,921,298,925,304,934)))
hem=Y(220,560,230,566,248,573,274,578,275,576,304,580,305,578,313,580,335,580,336,578,363,579,364,576,387,575,388,572,406,570,407,567,419,561)
sk=(y>=386)&(y<hem)&(x>=X(385,272,403,270,430,257,470,241,515,229,560,219))&(x<=X(385,370,403,371,430,384,470,399,515,411,560,419))
sk|=(y>450)&(y<582)&(x>=217)&(x<=421)&(r<116)&(np.minimum(x,639-x)>X(450,237,500,223,560,216))
put('Waist',sk)
p=sk&(y>=Y(270,402,290,406,320,407,355,405,372,402))
# Each major fold runs from waist to its own hem.
edge=[0]+[X(405,i,480,j,575,k) for i,j,k in [(278,248,230),(294,263,248),(310,287,275),(312,308,304),(331,334,336),(349,357,364),(362,378,388),(370,394,407)]]+[640]
for i,(l,h) in enumerate(zip(edge,edge[1:])):put('Skirt_%02d'%i,p&band(l,h))
# Split blouse and arms along the sleeve seam, excluding exposed back hair.
cloth=(y>=205)&(y<Y(260,376,271,387,283,389,320,390,367,389,380,376))&band(250,390)&(r>97)&(b>=r-4)
cloth|=band(267,375)&(y>=255)&(y<386)&(r>80)
put('Shirt',cloth)
for s,u in [('L',x),('R',639-x)]:
    outer=X(244,234,270,226,300,223,330,222,370,219,383,215,405,213,443,202,470,193,520,186)
    inner=X(244,235,290,255,320,255,337,260,355,258,386,252,410,251,442,242,464,236,488,231,504,221,525,214,555,216,580,211,601,201)
    arm=(u>=outer-2)&(u<=inner)&(y>=245)&(y<=602)&((r>95)|(y>=460))
    arm|=(u<220)&(y>=475)&(y<606)
    put('Sleeve_'+s,arm)
    put('Forearm_'+s,arm&(y>=line(u,212,382,225,388,247,397)))
    put('Hand_'+s,arm&(y>=line(u,192,519,202,523,214,526)))
    put('Cuff_'+s,arm&(y>=line(u,194,496,206,500,221,503))&(y<line(u,192,519,202,523,214,526)))
    put('Shoulder_'+s,(r>96)&(u>=232)&(u<291)&(y>=224)&(y<line(u,230,243,254,288,269,264,290,248))&~arm)
    put('Collar_'+s,(r>100)&(y>=205)&(y<=line(u,288,229,295,257,309,239,320,249))&(u>=289)&(u<320))
put('Neck',band(307,339)&(y>=180)&(y<Y(307,216,314,224,321,231,324,238,328,228,338,216)))
rib=rect(288,227,358,293)&(r<114)&(b>r+18)&(g>r+15)
put('Ribbon_Knot',rib)
for s,u in [('L',x),('R',646-x)]:
    rr=rib&(u<323)&~rect(318,245,327,254)
    put('Ribbon_Loop_'+s,rr)
    put('Ribbon_Tail_'+s,rr&(y>line(u,289,270,300,267,310,262,319,255)))

# Hair over the shirt and the two distinct ends on each side.
for s,lo,hi,tip in [
 ('L',X(142,272,220,273,260,265,300,260,336,272,355,290),X(142,286,192,291,240,291,305,285,340,297,355,295),X(280,281,306,279,326,284,342,293)),
 ('R',X(142,359,192,352,245,352,307,360,340,349,355,352),X(142,371,220,371,275,381,317,383,339,374,355,358),X(280,364,306,366,326,361,342,350))]:
    lock=band(lo,hi)&(y>=143)&(y<=354)&(r<155)
    put('Hair_Fall_'+s,lock)
    put('Hair_Fall_Inner_'+s,lock&(y>=276)&((x>=tip) if s=='L' else (x<tip)))
    put('Hair_Fall_End_'+s,lock&(y>=317)&((x<tip) if s=='L' else (x>=tip)))
# Visible skin, including the ink on the chin.
face=band(X(85,310,111,288,142,282,168,284,177,288,185,296,194,307,202,321),
          X(85,336,112,355,142,362,168,360,177,357,185,349,194,339,202,324))&(y>=85)&(y<=202)
put('Face',face)
for s,ear in [('L',band(265,274)&(x>=X(142,269,148,266,157,267,166,273))),('R',band(370,378)&(x<X(142,374,150,378,157,377,166,370)))]:
    put('Ear_'+s,ear&(y>=142)&(y<=165)&(r>=91))
put('Nose',rect(320,161,325,172))
put('Lip_Top',rect(315,179,330,181))
put('Lip_Bottom',rect(315,182,330,185))
for s,u in [('L',x),('R',644-x)]:
    eye=(u>=283)&(u<=311)&(y>=140)&(y<=156)&(y>=line(u,283,145,291,142,299,140,305,141,311,145))&(y<=line(u,283,146,289,152,296,155,303,156,311,150))
    put('White_'+s,eye)
    put('Iris_'+s,eye&(((u-299.6)/6.7)**2+((y-148.0)/7.2)**2<1))
    put('Lash_Lower_'+s,eye&(y>=151)&(r<150)&((u<294)|(u>=306)|(y>=155)))
    put('Lash_Upper_'+s,eye&(y<=line(u,283,146,291,145,298,144,305,145,311,148))&(r<181))
    put('Lid_'+s,(u>=287)&(u<312)&(y>=137)&(y<142)&(r<228)&~eye)
# Crown, root, side locks and fringe follow hand-placed pixel boundaries.
put('Hair_Crown',(y<94)&(y<Y(255,105,277,91,294,82,312,72,325,69,341,77,356,88,383,107)))
for s,l,h in [('L',X(82,282,110,273,144,272,168,274,188,277,200,290),X(82,296,109,288,144,285,162,286,177,286,200,291)),
              ('R',X(82,349,110,357,144,360,162,358,177,359,200,354),X(82,362,110,371,144,372,168,370,188,365,200,354))]:
    put('Hair_Temple_'+s,band(l,h)&(y>=82)&(y<199)&(r<135)&~rect(284,144,360,146))
    u=x if s=='L' else 644-x
    put('Hair_Cheek_'+s,(u>=X(148,282,160,285,169,288,174,294))&(u<=X(149,285,160,287,169,291,174,295))&(y>=149)&(y<=174)&(r<173))
put('Hair_Bang_LeftOuter',band(X(70,311,88,294,106,286,135,283,144,285),X(70,319,100,310,115,305,132,296,144,286))&(y>=70)&(y<144)&(r<150))
put('Hair_Bang_LeftInner',band(X(72,317,106,307,130,300,143,294),X(72,323,100,316,117,313,132,306,143,296))&(y>=72)&(y<=143)&(r<163))
put('Hair_Bang_Right',band(X(70,326,90,337,98,339,120,355,134,359),X(70,332,90,349,112,359,134,362))&(y>=70)&(y<=135)&(r<165))
put('Hair_Bang_Center',band(X(69,321,98,315,128,315,148,315,153,313),X(69,327,92,339,116,339,136,331,148,322,153,315))&(y>=69)&(y<=153)&(r<161))
put('Hair_Bang_Sliver_L',band(X(105,315,130,313,148,310),X(105,318,130,317,148,311))&(y>=105)&(y<=147)&(r<158))
put('Hair_Bang_Sliver_R',band(X(108,335,130,333,148,329),X(108,340,130,338,148,330))&(y>=108)&(y<=147)&(r<158))
for s,u in [('L',x),('R',644-x)]:
    put('Brow_'+s,(u>=285)&(u<=313)&(abs(y-line(u,285,133,293,131,303,131,313,134))<=1.6)&(r<155)&(r<g+42))
assert np.array_equal(ids>0,vis)

# Constrain stray boundary samples to their nearest plausible owner.
import cv2
def group(*prefixes):
    return np.isin(ids,[i for i,n in enumerate(names) if n.startswith(prefixes)])
def attach(pixels,choices):
    if not pixels.any():return
    _,labels=cv2.distanceTransformWithLabels((~choices).astype('uint8'),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    lut=np.zeros(labels.max()+1,int)
    lut[labels[choices]]=ids[choices]
    ids[pixels]=lut[labels[pixels]]
back=group('Hair_Back')
attach(back&(y>=458),group('Skirt','Forearm','Cuff'))
attach(back&(y>=230)&(y<458)&(r>104),group('Shirt','Shoulder','Sleeve','Forearm','Collar'))
attach(back&(y>=249)&(y<395)&band(271,374),group('Shirt','Hair_Fall','Ribbon','Waist'))
attach(back&(y>=70)&(y<94)&band(284,356),group('Hair_Crown','Hair_Bang','Hair_Temple'))
attach(group('Hair_Fall_Inner')&(y>341),group('Hair_Fall_End','Shirt'))
attach(group('Hair_Back_Wisp')&(y>=431)&(r>90),group('Forearm'))
attach(group('Hair_Back')&(y>=386)&(y<=453)&(np.minimum(x,639-x)<198)&(r>85),group('Forearm'))
# The brow crosses a fringe. Only assign the dark stroke, not the entire lock.
attach(group('Brow')&(r>48)&(b>r+12),group('Hair_Bang','Hair_Temple'))
attach(group('Face')&(r<110)&(y<=137),group('Hair_Bang','Hair_Temple'))
attach(group('Hair_Back')&(y>203)&(y<244)&band(289,355)&(r>100),group('Collar','Neck'))
# Remove isolated islands along mask boundaries while preserving fine ink details.
for i,name in enumerate(names[1:],1):
    if not name.startswith(('Hair_Back','Hair_Fall','Hair_Temple','Shirt','Shoulder','Sleeve','Forearm','Thigh','Skirt','Collar')):continue
    count,lab,stats,_=cv2.connectedComponentsWithStats((ids==i).astype('uint8'))
    small=(stats[:,4]<12)
    small[0]=False
    attach(small[lab],vis&(ids!=i))
attach(group('Hair_Back')&band(248,390)&(y>=260)&(y<321),group('Shirt','Sleeve'))
attach(group('Hair_Fall')&(y>=234)&(y<=270)&(g>r+20)&band(289,358),group('Ribbon'))
# Store layers in back-to-front order for later underpainting.
def rank(n):
    for i,grouping in enumerate([('Transparent',),('Hair_Back',),('Thigh','Calf','Sock','Shoe'),('Neck',),('Skirt','Waist'),('Shirt','Shoulder','Sleeve','Forearm','Hand','Cuff'),('Collar',),('Ribbon_Tail',),('Ribbon_Loop',),('Ribbon_Knot',),('Ear',),('Face',),('White',),('Iris',),('Lash','Lid','Nose','Lip'),('Hair_Fall','Hair_Crown'),('Hair_Temple','Hair_Cheek'),('Hair_Bang',),('Brow',)]):
        if n.startswith(grouping):return i
    raise ValueError(n)
ordered=sorted(names,key=rank)
ids=np.array([ordered.index(n) for n in names])[ids]
names=ordered

def palette(i):
    return tuple(int(255*z) for z in colorsys.hsv_to_rgb((i*.618)%1,.6,.96))
key=np.array([(0,0,0)]+[palette(i) for i in range(1,len(names))],np.uint8)
Image.fromarray(key[ids]).save(out/'regions.png')
psd=PSDImage.new('RGBA',im.size,(0,0,0,0))
psd._background_color=None  # retain transparency in the merged compatibility preview
layers=out/'png'
layers.mkdir(exist_ok=True)
with (out/'layers.csv').open('w',encoding='utf8',newline='') as f:
    wr=csv.writer(f,lineterminator='\n')
    wr.writerow(['order','part','x','y','width','height','pixels','map_rgb'])
    for i,name in enumerate(names[1:],1):
        yy,xx=np.where(ids==i)
        assert len(xx),name
        l,t,h,k=map(int,[xx.min(),yy.min(),xx.max()+1,yy.max()+1])
        arr=a[t:k,l:h].copy()
        arr[ids[t:k,l:h]!=i]=0
        layer=Image.fromarray(arr)
        layer.save(layers/(name+'.png'))
        PixelLayer.frompil(layer,psd,name=name,top=t,left=l)
        wr.writerow([i,name,l,t,h-l,k-t,len(xx),'#%02x%02x%02x'%palette(i)])
psd.save(out/'nagi-v3-visible.psd')
check=PSDImage.open(out/'nagi-v3-visible.psd')
assert [p.name for p in check]==names[1:]
stack=Image.new('RGBA',im.size)
covered=np.zeros_like(ids)
for p in check:
    piece=p.topil()
    assert np.array_equal(np.array(piece),np.array(Image.open(layers/(p.name+'.png')))),p.name
    covered[p.top:p.bottom,p.left:p.right]+=np.array(piece)[:,:,3]>0
    stack.alpha_composite(piece,(p.left,p.top))
assert np.array_equal(covered,vis)
stack.save(out/'reassembled.png')
diff=np.abs(a.astype(int)-np.asarray(stack))
print(len(check),sum(s.startswith('Hair_') for s in names),np.count_nonzero(diff.max(2)),diff.max())
assert diff.max()==0

# Probe coverage, not a simulated motion. Compare source occupancy with a
# horizontal translation of a group while keeping all other parts stationary.
stats={}
for n,prefix,box in [
    ('bangs','Hair_Bang',(285,110,360,151)),
    ('fall_L','Hair_Fall_L',(270,244,294,317)),
    ('fall_R','Hair_Fall_R',(351,244,375,317)),
    ('ribbon','Ribbon_',(293,235,355,288))]:
    mask=group(prefix)
    if n.startswith('fall'):mask|=group('Hair_Fall_Inner_'+n[-1],'Hair_Fall_End_'+n[-1])
    l,t,h,k=box
    stats[n]={'box_xyxy_exclusive':box}
    for dx in (-3,3):
        holes=mask & ~np.roll(mask,dx,axis=1)
        stats[n][str(dx)]=int(holes[t:k,l:h].sum())
report=dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),size=im.size,
            layers=len(check),hair_layers=sum(s.startswith('Hair_') for s in names),
            visible=int(vis.sum()),unassigned=int((vis&(covered==0)).sum()),
            overlaps=int((covered>1).sum()),different_pixels=int((diff.max(2)>0).sum()),
            max_rgba=diff.max((0,1)).tolist(),coverage_probe=stats)
(out/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
# Comparison panel and indexed hair map. No redrawing of artwork.
from PIL import ImageDraw,ImageFont
font=ImageFont.truetype('meiryo.ttc',17)
panel=Image.new('RGB',(960,1092),'#f3f4f8')
d=ImageDraw.Draw(panel)
for i,(name,part) in enumerate([('全身原画 v3',im),('PSD から再合成',stack),('分割領域',Image.fromarray(key[ids]))]):
    left=320*i
    d.text((left+160,29),name,font=font,fill='#242443',anchor='mm')
    tile=part.crop((160,0,480,1024))
    panel.paste(tile,(left,52),tile if i<2 else None)
panel.save(out/'compare.png')
hair=Image.new('RGB',(1000,942),'#f3f4f8')
d=ImageDraw.Draw(hair)
d.text((24,18),'瀬尾 凪   /   全身原画 v3    髪の分割範囲（画面基準）',font=font,fill='#242443')
mask=group('Hair_')
diagram=np.full_like(key[ids],230)
diagram[~vis]=[246,247,251]
diagram[mask]=key[ids][mask]
hair.paste(Image.fromarray(diagram[40:460,180:460]).resize((560,840),Image.Resampling.NEAREST),(20,68))
for j,i in enumerate(i for i,s in enumerate(names) if s.startswith('Hair_')):
    top=69+j*35
    d.rectangle((600,top,625,top+24),fill=palette(i))
    d.text((638,top),f'{i:02}   '+names[i],font=font,fill='#242443')
hair.save(out/'hair-map.png')
