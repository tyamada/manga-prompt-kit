"""Retouch overlapping finger lines while keeping the original hand silhouette."""
import argparse
import csv
import json
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

import point_frame_review as review
from audit_transition import arm_renderer

START, END, OFFSET = 269, 274, 253
BOX = (350, 437, 499, 609)
# Starting point, two controls and end for the three visible creases. Match
# the path on the tucked fingers to the relaxed fingers in the original art.
STROKES = {
    269: ([(397,482),(405,490),(418,499),(421,511)],
          [(414,476),(418,484),(433,493),(435,504)],
          [(429,471),(435,477),(447,483),(450,493)]),
    270: ([(405,494),(416,501),(424,513),(429,534)],
          [(420,486),(434,492),(443,510),(448,535)],
          [(438,484),(449,490),(458,501),(463,520)]),
    271: ([(413,515),(423,524),(430,538),(435,561)],
          [(429,505),(442,514),(450,535),(455,552)],
          [(448,500),(460,511),(467,519),(471,537)]),
    272: ([(418,532),(427,543),(429,563),(436,577)],
          [(432,522),(442,532),(451,558),(455,576)],
          [(447,519),(459,528),(466,548),(470,560)]),
    273: ([(415,548),(425,557),(430,572),(438,592)],
          [(431,539),(441,548),(454,568),(456,591)],
          [(448,533),(460,546),(468,560),(472,575)]),
}
WEIGHT = {269:.20,270:.91,271:.95,272:.60,273:.23}
INK = (124,85,70)


def path(points):
    t=np.linspace(0,1,42)[:,None]
    a,b,c,d=np.float32(points)-np.float32(BOX[:2])
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d


def retouch(arm,frame):
    pixels=np.asarray(arm.crop(BOX))
    rgb=pixels[:,:,:3].copy()
    h,w=rgb.shape[:2]
    erase=np.zeros((h,w),np.uint8)
    high_res=np.zeros((h*4,w*4),np.uint8)
    for points in STROKES[frame]:
        line=path(points)
        cv2.polylines(erase,[np.rint(line).astype(np.int32)],False,255,14,cv2.LINE_AA)
        for i,(a,b) in enumerate(zip(line[:-1],line[1:],strict=True)):
            t=i/(len(line)-2)
            width=1.1+0.95*np.sin(np.pi*t)
            strength=round(218*min(t/.20,1.,(1-t)/.24))
            cv2.line(high_res,tuple(np.rint(a*4).astype(int)),tuple(np.rint(b*4).astype(int)),
                     strength,round(width*4),cv2.LINE_AA)
    # Limit edits to the hand interior. Keep both alpha boundaries and the
    # skin-to-sleeve boundary of the existing cel.
    r,g,b,a=pixels.astype(np.int16).transpose(2,0,1)
    skin=(a>=128)&(r>=150)&(g>=110)&(b>=73)&(r-g<=83)&(g-b>=5)
    skin=cv2.morphologyEx(np.uint8(skin),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    inside=cv2.distanceTransform(skin,cv2.DIST_L2,5)
    border=np.clip((inside-2)/4,0,1)
    mask=np.uint8((erase>8)&(border>.05))*255
    cleaned=cv2.inpaint(rgb,mask,4,cv2.INPAINT_TELEA)
    softened=cv2.GaussianBlur(erase.astype(np.float32)/255.,(0,0),2.2)*border
    color=rgb*(1-softened[:,:,None])+cleaned*softened[:,:,None]
    ink=cv2.resize(high_res,(w,h),interpolation=cv2.INTER_AREA)/255.*border
    color=color*(1-ink[:,:,None])+np.asarray(INK)[None,None,:]*ink[:,:,None]
    strength=WEIGHT[frame]
    color=np.uint8(np.rint(np.clip(rgb+(color-rgb)*strength,0,255)))
    rgba=Image.fromarray(np.dstack((color,pixels[:,:,3])))
    result=arm.copy()
    result.paste(rgba,BOX[:2])
    return result,int(np.count_nonzero(np.any(color!=rgb,axis=-1)))


def render(adapter,baseline,previous_cels,output):
    shutil.copytree(previous_cels,output)
    core=review.load_core(adapter)
    model=core.Model(baseline)
    curves=review.motion(core,baseline/'motions/introduction.motion3.json')
    draw_arm=arm_renderer(model)
    proof=Image.new('RGB',(300*(END-START),480),review.BG)
    draw=ImageDraw.Draw(proof)
    log=[]
    with (output/'point-cels.tsv').open('a',newline='') as catalog:
        rows=csv.writer(catalog,delimiter='\t',lineterminator='\n')
        for index,frame in enumerate(range(START,END)):
            t=frame/60
            old,_=draw_arm({name:f(t) for name,f in curves.items()})
            arm,changed=retouch(old,frame)
            assert np.array_equal(np.asarray(old.getchannel('A')),np.asarray(arm.getchannel('A')))
            bounds=arm.getbbox()
            sprite=f'PointArmArt{OFFSET+index}'
            arm.crop(bounds).save(output/'layers'/f'{sprite}.png')
            rows.writerow([sprite,*bounds[:2],bounds[2]-bounds[0],bounds[3]-bounds[1],sprite,'point_arm_art'])
            log.append({'frame':frame,'timeSec':t,'changedPixels':changed,'lineControls':STROKES[frame]})
            stats,_=review.hand_stats(old)
            x,y=round(stats['handCenterX']),round(stats['handCenterY'])
            box=(x-65,y-48,x+85,y+62)
            for row,image in enumerate((old,arm)):
                crop=review.composite(image.crop(box)).resize((300,220),Image.Resampling.LANCZOS)
                proof.paste(crop,(300*index,240*row+17))
                draw.text((300*index+3,240*row+3),f'{t:.3f} s',fill=review.INK)
    (output/'finger-retouch.json').write_text(json.dumps(log,indent=2)+'\n')
    proof.save(output/'finger-detail.jpg',quality=95)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('adapter','baseline','previous_cels','output'):
        parser.add_argument(name,type=Path)
    render(**vars(parser.parse_args()))
