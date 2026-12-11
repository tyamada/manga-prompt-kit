"""Create registered paint layers and tracking-expression overlays for every cel."""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

GROUPS = [('wave', 4), ('point', 4), ('palm', 6), ('bow', 4)]


def mask_patch(art, box, mode):
    x, y, w, h = box
    src = art[y:y+h, x:x+w].copy()
    yy, xx = np.indices((h,w), dtype=np.float32)
    u,v = (xx-(w-1)/2)/(w/2), (yy-(h-1)/2)/(h/2)
    boundary = np.clip((1-np.maximum(abs(u),abs(v)))*5,0,1)
    if mode in ('BrowR','BrowL','GazeX','GazeY','MouthForm'):
        delta = np.maximum(0,1-u*u)*np.maximum(0,1-v*v)
        dx = delta*(4 if mode in ('GazeX','MouthForm') else 0)
        dy = delta*(4 if mode in ('GazeY','BrowR','BrowL') else 0)
        variants = [cv2.remap(src,xx+sx*dx,yy+sx*dy,cv2.INTER_LINEAR,
                              borderMode=cv2.BORDER_REPLICATE) for sx in (-1,1)]
        return [(np.dstack((pic[:,:,:3],np.rint(boundary*pic[:,:,3]).astype(np.uint8))),name)
                for pic,name in zip(variants,('Min','Max'))]
    # Keep the outlines outside the selected eye or lip. Interpolate adjacent
    # skin across the feature and add the closed lid or the open lip shapes.
    field = np.clip((1-(u/.92)**2-(v/.87)**2)*5,0,1)
    colors = np.median(src[:,[2,3,w-4,w-3],:3],axis=1)
    valid = (colors[:,0]>225)&(colors[:,1]>163)&(colors[:,0]-colors[:,2]>22)
    if valid.any():
        row = np.arange(h)
        colors=np.stack([np.interp(row,row[valid],colors[valid,k]) for k in range(3)],axis=1)
    else:
        colors=np.broadcast_to([247,198,172],(h,3))
    colors=cv2.GaussianBlur(colors.astype(np.float32).reshape(h,1,3),(1,13),0).reshape(h,3)
    if mode.startswith('Eye'):
        sample = src[round(h*.83):,round(w*.33):round(w*.70),:3]
        red,green,blue=sample.transpose(2,0,1).astype(np.int16)
        skin=(red>225)&(green>162)&(red-blue>30)&(green-blue>8)
        if skin.any():
            colors=np.broadcast_to(np.median(sample[skin],axis=0),(h,3)).copy()
        f=np.clip((1-(u/.99)**2-((v-.05)/.98)**2)*3.4,0,1)
        # Around the pupil and lashes the replacement is opaque. Where the
        # source is already skin, blend in its original tone at the patch edge.
        rgb=src[:,:,:3].astype(np.float32)
        skin_distance=np.linalg.norm(rgb-colors[:,None,:],axis=2)
        field=f*np.clip((skin_distance-6)/34,0,1)
    back = np.rint(src[:,:,:3]*(1-field[:,:,None])+colors[:,None,:]*field[:,:,None]).astype(np.uint8)
    ink = Image.fromarray(np.dstack((back,np.rint(boundary*src[:,:,3]).astype(np.uint8))))
    draw=ImageDraw.Draw(ink)
    if mode.startswith('Eye'):
        pts=[(round(w*.19+w*.62*i/12),round(h*.52+h*.10*(1-((i-6)/6)**2))) for i in range(13)]
        draw.line(pts,fill=(63,36,30,255),width=max(2,h//14),joint='curve')
    else:
        draw.ellipse((w*.23,h*.23,w*.77,h*.74),fill=(104,46,48,255),outline=(105,60,48,255),width=1)
        draw.ellipse((w*.36,h*.53,w*.64,h*.70),fill=(224,134,140,255))
    return [(np.asarray(ink),'')]


def feature(im, idle, box, predicted, size=30):
    x,y,w,h=box
    guess_x,guess_y=predicted
    template=cv2.cvtColor(idle[y:y+h,x:x+w,:3],cv2.COLOR_RGB2GRAY)
    gray=cv2.cvtColor(im[:,:,:3],cv2.COLOR_RGB2GRAY)
    x0,y0=max(0,x+guess_x-size),max(0,y+guess_y-size)
    crop=gray[y0:y+guess_y+h+size,x0:x+guess_x+w+size]
    if crop.shape[0]<h or crop.shape[1]<w:
        return x+guess_x,y+guess_y,w,h
    _, score, _, (u,v)=cv2.minMaxLoc(cv2.matchTemplate(crop,template,cv2.TM_CCOEFF_NORMED))
    return (x0+u,y0+v,w,h) if score>.46 else (x+guess_x,y+guess_y,w,h)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('idle',type=Path)
    ap.add_argument('wave',type=Path)
    ap.add_argument('other',type=Path)
    ap.add_argument('output',type=Path)
    a=ap.parse_args()
    a.output.mkdir(parents=True,exist_ok=True)
    idle=np.asarray(Image.open(a.idle).convert('RGBA'))
    paths=[a.idle]+[(a.wave if group=='wave' else a.other)/f'{group}-{i:02}-aligned.png'
                    for group,count in GROUPS for i in range(1,count+1)]
    rows=[]
    contact=Image.new('RGB',(1120,840),'#f0e9ee')
    boxes={'EyeR':(296,219,75,66),'EyeL':(405,215,78,66),
           'BrowR':(304,182,52,35),'BrowL':(406,178,54,36),'Mouth':(364,306,55,27)}
    for i,p in enumerate(paths):
        art=Image.open(p).convert('RGBA')
        im=np.asarray(art)
        area=art.getbbox()
        name=f'Art{i:02}'
        art.crop(area).save(a.output/f'{name}.png')
        rows.append((i,name,'Base',area[0],area[1]))
        group=p.name.split('-')[0]
        n=int(p.name.split('-')[1]) if i else 0
        # Deep bow has a strongly foreshortened face. Its separate patch
        # positions are registered on the visible lower portion of the face.
        offsets={'wave':(-3,-4),'point':(2,-4),'palm':(-1,-3)}
        prediction=offsets.get(group,(0,0))
        bows = {
            1: {'EyeR':(306,279,57,41),'EyeL':(400,275,61,44),
                'BrowR':(307,248,50,33),'BrowL':(398,246,57,32),'Mouth':(365,344,43,24)},
            2: {'EyeR':(299,380,55,40),'EyeL':(389,374,58,42),
                'BrowR':(302,350,50,29),'BrowL':(392,346,53,28),'Mouth':(354,442,40,25)},
            4: {'EyeR':(301,390,55,40),'EyeL':(390,389,58,40),
                'BrowR':(304,362,50,29),'BrowL':(393,360,52,28),'Mouth':(359,455,40,25)},
        }
        mark=art.copy()
        pen=ImageDraw.Draw(mark)
        locations={}
        # The deepest bow already has shut eyes and the fringe obscures the
        # brows and mouth. Its painted face remains coherent at any input.
        face_boxes = {} if group=='bow' and n==3 else boxes
        for mode,box in face_boxes.items():
            search=15 if mode.startswith('Brow') or mode=='Mouth' else 25
            if group=='bow':
                anchor=bows[n][mode]
            else:
                anchor=box if i==0 else feature(im,idle,box,prediction,search)
            locations[mode]=anchor
            x,y,w,h=anchor
            pen.rectangle((x,y,x+w,y+h),outline='#00bd86',width=2)
            for picture,suffix in mask_patch(im,anchor,mode):
                id_=name+mode+suffix
                Image.fromarray(picture).save(a.output/f'{id_}.png')
                rows.append((i,id_,mode+suffix,x,y))
        # Mouth form and gaze take narrow patches with their neutral state
        # transparent. Model ordering gives blinks precedence over gaze.
        for mode,base in [('MouthForm','Mouth'),('GazeX','EyeR'),('GazeY','EyeR'),
                          ('GazeX','EyeL'),('GazeY','EyeL')]:
            if base not in locations:
                continue
            x,y,w,h=locations[base]
            for picture,suffix in mask_patch(im,(x,y,w,h),mode):
                id_=name+base+mode+suffix
                Image.fromarray(picture).save(a.output/f'{id_}.png')
                rows.append((i,id_,mode+suffix,x,y))
        thumb=mark.crop((260,150,510,515)).resize((154,225))
        xx=(i%7)*159
        yy=(i//7)*273
        contact.paste(thumb,(xx,yy+23),thumb)
        ImageDraw.Draw(contact).text((xx+3,yy+3),p.stem,fill='black')
    (a.output/'sprites.tsv').write_text(''.join('\t'.join(map(str,row))+'\n' for row in rows))
    contact.save(a.output/'face-registration.png')


if __name__=='__main__':
    main()
