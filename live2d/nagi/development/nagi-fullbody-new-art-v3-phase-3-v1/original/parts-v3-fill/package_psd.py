"""PSD serialization and independent readback checks for Fill.java."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from pathlib import Path
import csv,json,hashlib
root=Path(__file__).resolve().parent
stage=root/'stage'
src=root.parent/'parts-v3/nagi-v3-visible.psd'
ref=Image.open(root.parents[2]/'nagi-fullbody-new-art-v3/art/idle.png')
orig=PSDImage.open(src)
assert len(orig)==79
units={}
owner={}
idx=np.zeros((1024,640),int)
for i,p in enumerate(orig,1):
    tile=p.topil()
    idx[p.top:p.bottom,p.left:p.right][np.asarray(tile)[:,:,3]>0]=i
    units[p.name]=(i*2,tile,p.left,p.top,True)
    owner[p.name]=p.name
psd=PSDImage.new('RGBA',ref.size,(0,0,0,0))
psd._background_color=None
with (root/'supplements.csv').open('w',encoding='utf8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['layer','moves_with','after_index','default','x','y','width','height','pixels'])
    for slot,name,parent,scope in csv.reader((stage/'manifest.csv').open()):
        key='Add_'+name
        assert parent in units
        owner[key]=parent
        tile=Image.open(stage/(name+'.png')).convert('RGBA')
        show=scope!='switch'
        if show:
            slots=[]
            for token in scope.split():
                parts=list(map(int,token.split('-')))
                slots.extend(range(parts[0],parts[-1]+1))
            assert min(slots)>int(slot)
            inside=np.isin(idx,slots)&(np.asarray(ref)[:,:,3]>=240)
            tile=Image.fromarray(np.where(inside[:,:,None],np.asarray(tile),np.uint8(0)))
        box=tile.getbbox()
        assert box,name
        l,t,h,k=box
        tile=tile.crop(box)
        units[key]=(2*int(slot)+1,tile,l,t,show)
        w.writerow([key,parent,slot,int(show),l,t,h-l,k-t,np.count_nonzero(np.asarray(tile)[:,:,3])])
for key,(_,tile,l,t,show) in sorted(units.items(),key=lambda j:j[1][0]):
    p=PixelLayer.frompil(tile,psd,name=key,top=t,left=l)
    p.visible=show
dst=root/'nagi-v3-underpaint.psd'
psd.save(dst)
doc=PSDImage.open(dst)
assert len(doc)==len(units)
layers=[]
for p in doc:
    _,tile,l,t,show=units[p.name]
    read=p.topil()
    assert (l,t,show)==(p.left,p.top,p.visible)
    assert np.array_equal(np.asarray(tile),np.asarray(read)),p.name
    layers.append((p.name,read,l,t,show))
def stack(skip=(),add=True,enable=(),added_only=False):
    buf=Image.new('RGBA',ref.size)
    for key,tile,l,t,show in layers:
        if key not in enable and (not show or owner[key].startswith(skip)):continue
        if key in ('Brow_L','Brow_R') and 'Add_BrowEnd_L' in enable:continue
        if key.startswith('Add_'):
            if not add:continue
        elif added_only:continue
        buf.alpha_composite(tile,(l,t))
    return buf
base=stack(add=False)
assert np.array_equal(np.array(base),np.array(ref))
on=stack()
on.save(root/'on.png')
stack(added_only=True).save(root/'under.png')
def metrics(im,ref):
    d=abs(np.array(im,dtype=int)-np.array(ref,dtype=int))
    return dict(pixels=int((d.max(2)>0).sum()),max_channels=d.max((0,1)).tolist(),mean_abs=round(float(d.mean()),5))
report=dict(original_layers=len(orig),extra_layers=len(doc)-len(orig),active_extra=sum(z[-1] for z in layers)-len(orig),
            original_psd_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
            original_only=metrics(base,ref),with_fills=metrics(on,ref))
def matte(im):
    return Image.alpha_composite(Image.new('RGBA',ref.size,(244,245,248,255)),im).convert('RGB')
report['on_light']=metrics(matte(on),matte(ref))
report['silhouette_change']=int(((np.array(on)[:,:,3]>0)!=(np.array(ref)[:,:,3]>0)).sum())
assert not report['silhouette_change']
stats={}
for name,prefix,box in [
    ('bangs','Hair_Bang',(285,110,360,151)),
    ('fall_L',('Hair_Fall_L','Hair_Fall_Inner_L','Hair_Fall_End_L'),(270,244,294,317)),
    ('fall_R',('Hair_Fall_R','Hair_Fall_Inner_R','Hair_Fall_End_R'),(351,244,375,317)),
    ('ribbon','Ribbon_',(293,235,355,288))]:
    mask=np.isin(idx,[i for i,p in enumerate(orig,1) if p.name.startswith(prefix)])
    underneath=np.asarray(stack(skip=prefix))[:,:,3]
    l,t,h,k=box
    stats[name]={}
    for dx in (-3,3):
        holes=(mask&~np.roll(mask,dx,axis=1))[t:k,l:h]
        alpha=underneath[t:k,l:h][holes]
        stats[name][str(dx)]=[int(holes.sum()),int((alpha==0).sum()),int((alpha<240).sum())]
report['before_empty_after_empty_after_under240']=stats
print(report)
(root/'checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
font=ImageFont.truetype('meiryo.ttc',16)
def panel(fname,items,box,zoom):
    l,t,h,k=box
    w=(h-l)*zoom
    canvas=Image.new('RGB',(w*len(items),(k-t)*zoom+54),'#f4f5f8')
    d=ImageDraw.Draw(canvas)
    for i,(title,im) in enumerate(items):
        d.text((i*w+w//2,27),title,font=font,fill='#242443',anchor='mm')
        canvas.paste(matte(im).crop(box).resize((w,(k-t)*zoom),Image.Resampling.NEAREST),(w*i,54))
    canvas.save(root/fname)
panel('compare.png',[('全身原画 v3',ref),('補完を表示',on),('補完層だけを表示',stack(added_only=True))],(160,0,480,1024),1)
hide=('Hair_Bang','Hair_Fall','Hair_Cheek','Ribbon_')
panel('reveal.png',[('前髪・胸元の髪・リボンを非表示',stack(hide,False)),('同じ条件で補完を表示',stack(hide,enable=[k for k in units if 'Blend' in k or 'BrowEnd' in k]))],(228,72,416,361),3)

blink=stack(('White','Lash','Lid','Iris'),enable=['Add_ClosedLid_L','Add_ClosedLid_R'])
opened=stack(('Lip_',),enable=['Add_OpenCavity','Add_Tongue','Add_Teeth'])
panel('switch.png',[('待機',on),('閉眼線',blink),('口内・歯・舌',opened)],(266,120,378,204),3)
