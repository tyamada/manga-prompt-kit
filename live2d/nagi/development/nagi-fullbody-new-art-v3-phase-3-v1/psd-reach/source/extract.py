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
data=[]
for i,p in enumerate(psd,1):
    n=p.name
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
with (w/'parameters.txt').open('a') as f:f.write('DepthR 0 1 0\nDepthL 0 1 0\nSeparate 0 1 0\n')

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
    tile.save(w/(name+'.png'))
isolate('PalmR','wave-03',(206,269),2,[(154,178),(237,178),(244,225),(241,235),(222,258),(217,268),(207,271),(197,271),(192,262),(154,240)])
isolate('OfferPalm','explain-03',(211,374),1,[(128,349),(190,349),(202,361),(209,365),(214,373),(214,381),(207,386),(193,395),(136,402)])
isolate('ThanksR','bow-03',(275,500),0,[(265,501),(275,502),(285,499),(294,518),(294,551),(290,552),(287,548),(290,571),(283,576),(274,562),(266,535)])
isolate('ThanksL','bow-03',(361,500),0,[(351,499),(362,502),(371,501),(372,534),(365,557),(353,575),(347,570),(349,546),(345,552),(342,550),(342,517)])
with (w/'parameters.txt').open('a') as par:par.write('UpperR 0 1 0\nUpperL 0 1 0\n')
with (w/'parameters.txt').open('a') as par:par.write('Fan 0 1 0\n')

with (w/'parameters.txt').open('a') as par:par.write('LevelR -1 1 0\nLevelL -1 1 0\nLevelLip -1 1 0\n')

with (w/'parameters.txt').open('a') as par:par.write('LockCarry -1 1 0\nLockCurve 0 1 0\n')
with (w/'parameters.txt').open('a') as par:par.write('HeadDip 0 1 0\n')

with (w/'parameters.txt').open('a') as par:par.write('Fold 0 1 0\n')
with (w/'parameters.txt').open('a') as par:par.write('Reach 0 1 0\n')
