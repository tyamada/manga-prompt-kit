"""Register the four commissioned keys and inbetween the bow on a shared clock."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from skeleton import REST, ROOT, pose

CROP=(141,0,715,640)
SIZE=(CROP[2]-CROP[0],CROP[3]-CROP[1])
MOTION_SECONDS=3.78
HOLD_END=2.11
RISING_END=3.48
# Keep quarter-second keys exact. Densify the former drawing change.
TICKS=tuple(sorted(set(range(0,91,2))|set(range(36,57))|{15,75}))
STEPS=len(TICKS)-1
KEYS=(0,15,34,40,52,60,75,90)

# Nominal placement in model-original coordinates, matched to the rendered
# pose at the specified time. Artwork pixels remain a separate source.
ART_TARGETS={
    15:('025',(195,19,650,427)),
    60:('100',(196,97,652,530)),
    75:('125',(187,137,663,580)),
    90:('150',(190,153,669,600)),
}

# Approximate image-space y for the scrunchie, crown parting, eyes and jaw.
# Retain each landmark's actual residual at endpoints.
BANDS={
    0:(68,134,265,378),15:(67,128,262,379),34:(88,124,309,399),
    40:(96,141,324,415),52:(153,246,421,491),60:(189,304,472,528),
    75:(223,382,531,579),90:(234,402,557,598),
}
CY,CX=np.mgrid[:SIZE[1],:SIZE[0]]

def stage_index(t):
    if t<=1.5:
        clock=t
    elif t<=HOLD_END:
        clock=1.5
    elif t<=RISING_END:
        clock=.25+1.25*(RISING_END-t)/(RISING_END-HOLD_END)
    else:
        clock=.25*max(0,(MOTION_SECONDS-t)/(MOTION_SECONDS-RISING_END))
    return float(np.interp(clock*60,TICKS,range(len(TICKS))))

def premult(image):
    rgba=np.asarray(image,dtype=np.float32)/255
    rgba[:,:,:3]*=rgba[:,:,3:4]
    return rgba

def unpremult(a):
    alpha=np.clip(a[:,:,3:4],0,1)
    color=np.clip(a[:,:,:3]/np.maximum(alpha,1/255),0,1)
    return Image.fromarray(np.uint8(np.round(np.concatenate([color,alpha],axis=2)*255)))

def clean(image):
    alpha=np.asarray(image.getchannel('A'))
    _,labels,stats,_=cv2.connectedComponentsWithStats((alpha>127).astype(np.uint8))
    main=(labels==1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))).astype(np.uint8)
    outer=cv2.dilate(main,np.ones((9,9),np.uint8))
    image=image.copy()
    image.putalpha(Image.fromarray(np.where(outer,alpha,0).astype(np.uint8)))
    return image

def register(art,box):
    raw=clean(Image.open(art).convert('RGBA'))
    bbox=raw.getchannel('A').point(lambda a:255 if a>=128 else 0).getbbox()
    raw=raw.crop(bbox).resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(862,700))
    canvas.paste(raw,box[:2])
    return canvas.crop(CROP)

def bands(img,index):
    box=img.getchannel('A').point(lambda a:255 if a>=128 else 0).getbbox()
    y=(0,box[1],*BANDS[index],box[3]+3,SIZE[1])
    x=(box[0]+box[2])/2
    width=box[2]-box[0]
    return np.array(y,dtype=float),x,width

def warp(image,src,dst):
    y,x,w=src
    new_y,new_x,new_w=dst
    source_y=np.interp(CY,new_y,y)
    source_x=(CX-new_x)*w/new_w+x
    return cv2.remap(image,np.float32(source_x),np.float32(source_y),
                     cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)

def gray(p):
    alpha=np.clip(p[:,:,3:4],0,1)
    rgb=np.uint8(np.round(255*np.clip(p[:,:,:3]+(1-alpha)*.84,0,1)))
    return cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)

def mix(src,dst,t):
    return tuple(a*(1-t)+b*t for a,b in zip(src,dst))

def smooth_flow(left,right):
    dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    result=dis.calc(gray(left),gray(right),None)
    result=cv2.GaussianBlur(result,(13,13),2.2)
    mag=np.linalg.norm(result,axis=2,keepdims=True)
    return result*np.minimum(1,14/np.maximum(mag,1e-5))

def adjust(src,flow,t):
    return cv2.remap(src,np.float32(CX-t*flow[:,:,0]),np.float32(CY-t*flow[:,:,1]),
                     cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)

def coherent_mix(a,b,t,face_y):
    a_alpha=np.clip(a[:,:,3:4],0,1)
    b_alpha=np.clip(b[:,:,3:4],0,1)
    av=np.clip(a[:,:,:3]/np.maximum(a_alpha,1/255),0,1)
    bv=np.clip(b[:,:,:3]/np.maximum(b_alpha,1/255),0,1)
    low_a=cv2.GaussianBlur(av,(0,0),4.)
    low_b=cv2.GaussianBlur(bv,(0,0),4.)
    # Progress through one coherent set of fine strokes. In the face
    # and hair, choosing neighboring marks all at once exposes two sets
    # of eyes and strand outlines at the midpoint of larger pose changes.
    across=np.clip((CX/SIZE[0]-.12)/.78,0,1)
    above=np.clip((face_y-CY)/110,0,1)
    delayed=np.clip(.49+(across-.5)*.24+above*.06,.38,.65)
    face=np.exp(-((CX+ CROP[0]-410)/86)**6-((CY-face_y)/72)**6)
    delayed=delayed*(1-face)+.53*face
    detail=np.clip((t-delayed+.022)/.044,0,1)[:,:,None]
    detail=detail*detail*(3-2*detail)
    # Use coherent tone, too, in the face, where an iris and a lid have
    # different average ink even after registration.
    color_weight=t*(1-face[:,:,None])+face[:,:,None]*detail
    ink=low_a*(1-color_weight)+low_b*color_weight+(av-low_a)*(1-detail)+(bv-low_b)*detail
    # Preserve a complete strand if only one drawing contains it.
    ink=np.where((a_alpha<.16)&(b_alpha>=.16),bv,ink)
    ink=np.where((b_alpha<.16)&(a_alpha>=.16),av,ink)
    # Use a whole warped silhouette. Intersecting distance fields from
    # different hair curls would cut the thin strands into fragments.
    alpha=a_alpha if t<=.53 else b_alpha
    return np.concatenate([np.clip(ink,0,1)*alpha,alpha],axis=2)

def jaw_point(image):
    r,g,b,alpha=np.asarray(image,dtype=np.int16).transpose(2,0,1)
    skin=(alpha>=128)&(r>=211)&(g>=152)&(b>=128)&(r-g>12)&(r-g<83)&(g-b>6)&(g-b<48)
    skin&=(CX>=365-CROP[0])&(CX<441-CROP[0])
    y,x=np.nonzero(skin)
    bottom=int(y[-1])
    return np.array((np.median(x[y>=bottom-2]),bottom),dtype=float)

def stabilize_jaw(image,target):
    actual=jaw_point(image)
    delta=target-actual
    if np.max(np.abs(delta))<.4:
        return image
    # Apply registration only around the lower frontal face. Hair at
    # the rear and head-axis motion still come from the original plates.
    source_x=CX.astype(float)
    source_y=CY.astype(float)
    for _ in range(5):
        side=np.clip((115-np.abs(source_x-actual[0]))/72,0,1)
        rise=np.clip((source_y-actual[1]+107)/82,0,1)
        fade=side*rise
        fade=fade*fade*(3-2*fade)
        source_x=CX-delta[0]*fade
        source_y=CY-delta[1]*fade
    moved=cv2.remap(premult(image),np.float32(source_x),np.float32(source_y),
                    cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    return unpremult(moved)


def nearest_key(tick):
    for a,b in zip(KEYS,KEYS[1:]):
        if a<=tick<=b:
            return a,b
    raise ValueError(tick)

def make_plates(front,save,jaw_correction):
    outlines={0:front.crop(CROP)}
    for tick,(name,box) in ART_TARGETS.items():
        outlines[tick]=register(ROOT/'art'/f'kurumi-bow-{name}.png',box)
        outlines[tick].save(ROOT/'verification'/f'registered-{name}.png')
    for tick,name in ((34,'057'),(40,'067'),(52,'087')):
        outlines[tick]=Image.open(ROOT/'art'/f'bow-head-existing-{name}.png').convert('RGBA').crop(CROP)
    art={k:premult(im) for k,im in outlines.items()}
    marks={k:bands(im,k) for k,im in outlines.items()}
    jaws={k:jaw_point(im) for k,im in outlines.items()}
    fields={}
    for start,end in zip(KEYS,KEYS[1:]):
        pos=mix(marks[start],marks[end],.5)
        left=warp(art[start],marks[start],pos)
        right=warp(art[end],marks[end],pos)
        fields[start,end]=(smooth_flow(left,right),smooth_flow(right,left))
    for index,tick in enumerate(TICKS[1:],1):
        t=tick/60
        if tick in outlines:
            image=outlines[tick]
        else:
            a,b=nearest_key(tick)
            phase=(tick-a)/(b-a)
            dest=mix(marks[a],marks[b],phase)
            first=warp(art[a],marks[a],dest)
            second=warp(art[b],marks[b],dest)
            forward,reverse=fields[a,b]
            first=adjust(first,forward,phase*.82)
            second=adjust(second,reverse,(1-phase)*.82)
            image=unpremult(coherent_mix(first,second,phase,dest[0][4]))
        if 41<=tick<=50:
            image=jaw_correction(image,float(np.interp(tick,(41,45,46,50),(10,10.75,11,13))),CROP[0])
        if tick not in outlines:
            target=jaws[a]*(1-phase)+jaws[b]*phase
            image=stabilize_jaw(image,target)
        if tick in (15,34,40,44,46,52,60,75,90):
            image.save(ROOT/'verification'/f'key-head-{tick:02}.png')
        head=pose('bow',t)[0]['Head']
        bind=np.rint(np.array(CROP[:2])-(head[:2]-REST['Head'][:2])).astype(int)
        save(f'BowPaint{index:02}','BowPaintAnchor',190,image,tuple(bind))
    (ROOT/'parts'/'bow-plate-count.txt').write_text(f'{STEPS}\n')
