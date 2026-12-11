"""Register adjacent drawings using hand/arm anchors and image correspondence."""
import argparse
import json
from pathlib import Path
import struct

import cv2
import numpy as np
from PIL import Image

GROUPS=[(0,1,2,3,4,0),(0,5,6,7,8,0),(0,9,10,11,12,13,14,0),(0,15,16,17,18,15,0)]
SCALE=.38
W,H=832,1760


def preview(path):
    rgba=np.asarray(Image.open(path).convert('RGBA'))
    alpha=rgba[:,:,3:4]/255
    flat=(rgba[:,:,:3]*alpha+237*(1-alpha)).astype(np.uint8)
    return cv2.resize(cv2.cvtColor(flat,cv2.COLOR_RGB2GRAY),(round(W*SCALE),round(H*SCALE)))


def joint_positions(pose):
    joints=pose['joints_px']
    name=pose['id']
    move_y=17 if name.startswith('palm') else 0
    result=[]
    for feature in ('shoulder','elbow','cuff','wrist'):
        x,y=joints[f'{feature}_R']
        if feature=='shoulder' and name.startswith(('wave','point','palm')):
            y+=20 if name.startswith(('wave','point')) else 4
        else:
            y+=move_y
        result.append((x,y))
    return np.asarray(result,dtype=np.float32)*SCALE


def registration(src,dst,source_joints,target_joints,use_arm):
    y,x=np.indices(src.shape,dtype=np.float32)
    guide=np.zeros((*src.shape,2),np.float32)
    weight=np.zeros(src.shape,np.float32)
    if use_arm:
        for i,(a,b) in enumerate(zip(source_joints,target_joints)):
            radius=(44,52,48,53)[i]*SCALE
            score=np.exp(-((x-a[0])**2+(y-a[1])**2)/(2*radius**2))
            score[:,round(350*SCALE):]=0
            guide+=score[:,:,None]*(b-a)
            weight+=score
        guide/=np.maximum(weight[:,:,None],1)
    # DIS initialized at the registered joints reduces long-arm matching errors.
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dis.setFinestScale(1)
    dis.setVariationalRefinementIterations(7)
    result=dis.calc(src,dst,guide.copy())
    # Long arm changes can exceed dense image matching's capture radius.
    # Map along the drawn bone axes and retain width perpendicular to them.
    if use_arm:
        distance=np.full(src.shape,np.inf,np.float32)
        rigid=np.zeros_like(result)
        for a,b,c,d in zip(source_joints[:-1], source_joints[1:],
                           target_joints[:-1], target_joints[1:]):
            v=b-a
            target=d-c
            length=max(np.linalg.norm(v),1)
            unit=v/length
            target_unit=target/max(np.linalg.norm(target),1)
            side=np.array([-unit[1],unit[0]])
            target_side=np.array([-target_unit[1],target_unit[0]])
            px,py=x-a[0],y-a[1]
            progress=np.clip((px*unit[0]+py*unit[1])/length,0,1)
            cross=px*side[0]+py*side[1]
            bx,by=a[0]+progress*v[0],a[1]+progress*v[1]
            dist=np.hypot(x-bx,y-by)
            closer=dist<distance
            along=(x-bx)*unit[0]+(y-by)*unit[1]
            rigid[:,:,0]=np.where(closer,c[0]+progress*target[0]+cross*target_side[0]+along*target_unit[0]-x,rigid[:,:,0])
            rigid[:,:,1]=np.where(closer,c[1]+progress*target[1]+cross*target_side[1]+along*target_unit[1]-y,rigid[:,:,1])
            distance=np.minimum(distance,dist)
        influence=np.clip((70*SCALE-distance)/(44*SCALE),0,1)
        # Do not pull the front of the shirt away with an overlapping forearm.
        x_stop=max(274,source_joints[-1,0]/SCALE+36)
        influence*=np.clip((x_stop*SCALE-x)/(32*SCALE),0,1)
        influence*=np.clip((np.hypot(x-source_joints[0,0],y-source_joints[0,1])-16*SCALE)/(50*SCALE),0,1)
        influence=influence*influence*(3-2*influence)
        result=result*(1-influence[:,:,None])+rigid*influence[:,:,None]
    result=cv2.GaussianBlur(result,(11,11),0)
    result[y>1430*SCALE]=0
    norms=np.maximum(1,np.linalg.norm(result,axis=2)/(475*SCALE))
    return result/norms[:,:,None]/SCALE


def skirt_registration(flow, source, target):
    """Match the lower skirt using the dark garment bounds at each row."""
    def profile(path):
        a=np.asarray(Image.open(path).convert('RGBA')).astype(np.int16)
        r,g,b,op=a.transpose(2,0,1)
        navy=(b>r+10)&(b>g+7)&(r<105)&(op>128)
        navy[:690]=False
        navy[1070:]=False
        navy[:,:160]=False
        navy[:,665:]=False
        _,lab,stats,_=cv2.connectedComponentsWithStats(navy.astype('uint8'))
        skirt=lab==(1+np.argmax(stats[1:,4]))
        yy=np.flatnonzero(skirt.any(axis=1))
        left=[];right=[];valid=[]
        for y in yy:
            xs=np.flatnonzero(skirt[y])
            if len(xs)>105:
                left.append(xs.min());right.append(xs.max());valid.append(y)
        return np.array(valid),np.array(left),np.array(right),int(yy[-1])

    sy,sl,sr,sh=profile(source)
    ty,tl,tr,th=profile(target)
    fy,fx=np.indices(flow.shape[:2],dtype=np.float32)
    y,x=fy*H/flow.shape[0],fx*W/flow.shape[1]
    offset=(th-sh)*np.clip((y-775)/160,0,1)
    left,right=[np.interp(y,sy,d) for d in (sl,sr)]
    a,b=[np.interp(y+offset,ty,d) for d in (tl,tr)]
    u=np.clip((x-left)/np.maximum(1,right-left),0,1)
    target_dx=(a-left)*(1-u)+(b-right)*u
    lateral=np.clip((34-np.maximum(np.maximum(left-x,x-right),0))/34,0,1)
    span=np.clip((y-770)/114,0,1)*np.clip((sh+55-y)/40,0,1)
    weight=np.clip(lateral*span,0,1)
    weight=weight*weight*(3-2*weight)
    result=flow.copy()
    result[:,:,0]=flow[:,:,0]*(1-weight)+weight*target_dx
    result[:,:,1]=flow[:,:,1]*(1-weight)+weight*offset
    return result


def point_arm_mask(original_assets, record, canvas_shape):
    part=record['parts']['right-arm']
    x,y,X,Y=part['bounds_px']
    a=np.asarray(Image.open(original_assets/part['file']).convert('RGBA'))[:,:,3]
    mask=np.zeros(canvas_shape,dtype=np.uint8)
    mask[y:Y,x:X]=a>0
    # Keep the cuff and forearm with the hand, blending only at the upper sleeve.
    mask=cv2.dilate(mask,np.ones((23,23),np.uint8))
    yy,xx=np.indices(canvas_shape)
    shx,shy=record['joints_px']['shoulder_R']
    ex,ey=record['joints_px']['elbow_R']
    # Choose the distal side of a cut across the upper sleeve.
    axis=np.array([ex-shx,ey-shy])
    projection=((xx-shx)*axis[0]+(yy-shy)*axis[1])/max(np.linalg.norm(axis),1)
    face_clear=np.interp(yy[:,0],[0,280,384,420,560,630,680,735,1040,1080],
                         [0,183,186,215,236,245,224,174,174,0])[:,None]
    outside_torso=(xx<face_clear)&(yy>278)
    return ((mask>0)&(projection>59))|outside_torso


def bottom_skirt_mask(art, x, y):
    r,g,b,a=art.astype(np.int16).transpose(2,0,1)
    x_axis=np.arange(art.shape[1])+x
    y_axis=np.arange(art.shape[0])+y
    region=(b>r+10)&(b>g+7)&(r<105)&(a>120)
    region &= (x_axis[None,:]>=165)&(x_axis[None,:]<=645)
    region &= (y_axis[:,None]>=790)&(y_axis[:,None]<=1060)
    _,lab,stats,_=cv2.connectedComponentsWithStats(region.astype('uint8'))
    skirt=lab==(1+np.argmax(stats[1:,4]))
    for row in np.flatnonzero(skirt.any(axis=1)):
        x0,x1=np.flatnonzero(skirt[row])[[0,-1]]
        skirt[row,x0:x1+1]=True
    return cv2.dilate(skirt.astype('uint8'),np.ones((7,7),np.uint8))>0


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('previous_build','input','manifest','build'):p.add_argument(key,type=Path)
    a=p.parse_args()
    a.build.mkdir(parents=True,exist_ok=True)
    inputs=[a.input/'idle.png']+[a.input/('wave' if group=='wave' else 'other')/f'{group}-{i:02}-aligned.png'
            for group,count in [('wave',4),('point',4),('palm',6),('bow',4)] for i in range(1,count+1)]
    names=['idle']+[x.name.removesuffix('-aligned.png') for x in inputs[1:]]
    manifest={p['id']:p for p in json.loads(a.manifest.read_text())['poses']}
    original_assets=a.manifest.parent
    joints=[joint_positions(manifest[name]) for name in names]
    pictures=[preview(path) for path in inputs]
    flows={}
    for group in GROUPS:
        for u,v in zip(group[:-1],group[1:]):
            for src,dst in ((u,v),(v,u)):
                if (src,dst) not in flows:
                    flows[src,dst]=registration(pictures[src],pictures[dst],joints[src],joints[dst],
                                                   max(src,dst)<15)
    rows=(a.previous_build/'sprites.tsv').read_text().splitlines()
    expanded=[]
    for node,cel in enumerate([cel for group in GROUPS for cel in group]):
        previous=next_node=None
        offset=0
        for group in GROUPS:
            if offset<=node<offset+len(group):
                pos=node-offset
                previous=group[pos-1] if pos else None
                next_node=group[pos+1] if pos<len(group)-1 else None
                break
            offset+=len(group)
        for line in rows:
            key,name,kind,x,y=line.split('\t')
            if int(key)!=cel:continue
            src=a.previous_build/(name+'.png')
            dst=a.build/(f'Art{node:02}'+name[5:]+'.png')
            if kind=='Base' and (6<=node<=11 or node in (25,26)):
                # Align.py protected the hand itself in the registered input.
                # Use the original hand mask to separate it from the full cel.
                original=np.asarray(Image.open(src).convert('RGBA')).copy()
                cx,cy=int(x),int(y)
                if node in (25,26):
                    selected=bottom_skirt_mask(original,cx,cy)
                    feature='Hem'
                else:
                    selected=point_arm_mask(original_assets,manifest[names[cel]],(H,W))
                    selected=selected[cy:cy+original.shape[0],cx:cx+original.shape[1]]
                    feature='Hand'
                selected&=original[:,:,3]>0
                hand_rgba=original.copy()
                hand_rgba[~selected]=0
                original[selected]=0
                ix,iy=cx,cy
                Image.fromarray(original).save(dst)
                hand_name=dst.stem+feature
                Image.fromarray(hand_rgba).save(a.build/(hand_name+'.png'))
                expanded.append((node,hand_name,feature,ix,iy))
            elif not dst.exists():
                dst.hardlink_to(src)
            expanded.append((node,dst.stem,kind,x,y))
        for other,suffix in ((previous,'L'),(next_node,'R')):
            if other is not None:
                field=flows[cel,other]
                if (node==25 and suffix=='R') or (node==26 and suffix=='L'):
                    field=skirt_registration(field,inputs[cel],inputs[other])
                data=field.astype('>f4')
                (a.build/f'flow{node:02}{suffix}.bin').write_bytes(
                    struct.pack('>ii',data.shape[1],data.shape[0])+data.tobytes())
    (a.build/'sprites.tsv').write_text(''.join('\t'.join(map(str,row))+'\n' for row in expanded))

if __name__=='__main__':main()
