"""Register and inbetween the newly drawn deep bow with the standing head."""
import numpy as np
import cv2
from PIL import Image

from skeleton import MOTIONS, REST, ROOT, interpolate, pose
from bow_face_art import make_donor,transfer,match_jaw_profile

# Use the same pitch envelope as the section of the motion being corrected.
DURATION=dict(MOTIONS)['bow']
STEPS=28
CANVAS=(862,1824)
REGION=(143,0,700,641)

def depth(t):
    return float(interpolate(t,[(0,0),(.25,0),(1.48,1),(2.11,1),(3.48,0),(3.78,0)]))

def stage_index(t):
    return float(np.clip(depth(t)*STEPS,0,STEPS))

def premult(image):
    rgb=np.asarray(image,dtype=np.float32)/255
    rgb[:,:,:3]*=rgb[:,:,3:4]
    return rgb

def rgba(buffer):
    alpha=np.clip(buffer[:,:,3:4],0,1)
    color=np.clip(buffer[:,:,:3]/np.maximum(alpha,1/255),0,1)
    return Image.fromarray(np.uint8(np.round(np.concatenate([color,alpha],axis=2)*255)))

def crop_and_register(deep,target):
    # Use the reference illustration's registered outer bounds, with extra
    # underlap where the hair passes over the collar.
    # Use the true main silhouette as the registration boundary. Retain
    # thin antialiased hair strands surrounding the connected head.
    alpha=np.array(deep.getchannel('A'))
    _,labels,stats,_=cv2.connectedComponentsWithStats((alpha>=128).astype(np.uint8))
    main=labels==1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))
    support=cv2.dilate(main.astype(np.uint8),np.ones((9,9),np.uint8))>0
    deep.putalpha(Image.fromarray(np.where(support,alpha,0).astype(np.uint8)))
    return deep.crop(deep.getbbox()).resize((target[2]-target[0],target[3]-target[1]),Image.Resampling.LANCZOS),target[:2]

def registered_asset(file,target,source_eye,target_eye):
    asset=Image.open(ROOT/'art'/file).convert('RGBA')
    bitmap,where=crop_and_register(asset,target)
    yy,xx=np.mgrid[:bitmap.height,:bitmap.width]
    source_y=np.interp(yy,[0,target_eye-target[1],bitmap.height-1],
                          [0,source_eye-target[1],bitmap.height-1])
    bitmap=rgba(cv2.remap(premult(bitmap),np.float32(xx),np.float32(source_y),cv2.INTER_CUBIC))
    canvas=Image.new('RGBA',CANVAS)
    canvas.paste(bitmap,where)
    return canvas

def clean_components(pixels):
    area=np.asarray(pixels.getchannel('A'))
    _,labels,stats,_=cv2.connectedComponentsWithStats((area>=100).astype(np.uint8))
    largest=labels==1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))
    support=cv2.dilate(largest.astype(np.uint8),np.ones((11,11),np.uint8))>0
    pixels.putalpha(Image.fromarray(np.where(support,area,0).astype(np.uint8)))
    return pixels

def place(image,source,target,grid):
    """Warp by monotone vertical bands, keeping eyes and chin coherent."""
    xx,yy=grid
    sy=np.interp(yy,target[:,1],source[:,1])
    center_from=np.interp(yy,target[:,1],source[:,0])
    center_to=np.interp(yy,target[:,1],target[:,0])
    width_from=np.interp(yy,target[:,1],source[:,2])
    width_to=np.interp(yy,target[:,1],target[:,2])
    sx=center_from+(xx-center_to)*width_from/width_to
    return cv2.remap(image,np.float32(sx),np.float32(sy),
                     cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)

def join_paint(a,b,phase,grid,center):
    # At the eyes and fringe keep one coherent drawing, instead of mixing
    # an open iris and a closed lid. Hair color is blended at low frequency
    # while sharp ink comes from the nearer source.
    ar,br=np.clip(a[:,:,3:4],0,1),np.clip(b[:,:,3:4],0,1)
    av=np.clip(a[:,:,:3]/np.maximum(ar,.005),0,1)
    bv=np.clip(b[:,:,:3]/np.maximum(br,.005),0,1)
    low_a=cv2.GaussianBlur(av,(0,0),3.0)
    low_b=cv2.GaussianBlur(bv,(0,0),3.0)
    choose_current=phase<.5
    anchor,low_anchor=(av,low_a) if choose_current else (bv,low_b)
    xx,yy=grid
    face=np.exp(-((xx-center[0])/100)**6-((yy-center[1])/74)**6)[:,:,None]
    low_weight=phase*(1-face)+face*(0 if choose_current else 1)
    alpha=ar if choose_current else br
    result=(low_a*(1-low_weight)+low_b*low_weight+anchor-low_anchor)
    # Use the unblended color on narrow hairline pixels where only one
    # texture has paint, so black padding cannot produce a dark fringe.
    result=np.where((ar<.18)&(br>=.18),bv,result)
    result=np.where((br<.18)&(ar>=.18),av,result)
    return np.concatenate((np.clip(result,0,1)*alpha,alpha),axis=2)

def center_mid_bow(image,depth):
    """Correct the lateral registration without changing pitch or drawing height."""
    amount=float(interpolate(depth,[(0,0),(.23,0),(.34,8),(.50,18),
                                    (.61,14),(.77,5),(.93,0),(1,0)]))
    if amount==0:
        return image
    top,bottom=image.getbbox()[1::2]
    py,px=np.mgrid[:image.height,:image.width]
    y_weight=np.clip((py-top)/(bottom-top),0,1)
    y_weight=.52+.48*y_weight
    source=px.astype(float)
    def smoothstep(t):
        t=np.clip(t,0,1)
        return t*t*(3-2*t)
    # Front hair, crown and jaw move together. In the ponytail the middle
    # locks move with the scrunchie, tapering to zero at the outer contour.
    # Iterate the inverse so each scanline remains smooth and monotonic.
    for _ in range(6):
        x=source+REGION[0]
        back=smoothstep((x-447)/116)
        tip=smoothstep((x-557)/96)
        shift=amount*((1-back)*y_weight+back*.58)*(1-tip)
        source=px-shift
    return rgba(cv2.remap(premult(image),np.float32(source),np.float32(py),
                          cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT))

def align_bow_centerline(image,stage):
    """Align the frontal crown and jaw to the fixed projected head axis."""
    if stage<2 or stage>24:
        return image
    top,bottom=image.getbbox()[1::2]
    y0=top+int((bottom-top)*.59)
    pixels=np.asarray(image,dtype=np.int16)
    x0=REGION[0]
    red,green,blue,alpha=pixels[y0:,365-x0:441-x0].transpose(2,0,1)
    skin=(alpha>=128)&(red>=211)&(green>=152)&(blue>=128)&(
        red-green>12)&(red-green<83)&(green-blue>6)&(green-blue<48)
    yy,xx=np.nonzero(skin)
    # The plate exposes the chin through this part of the bow. If its ink
    # is hidden in an edited pose, skip the sample instead of moving hair.
    if not len(yy):
        return image
    jaw_x=float(np.median(xx[yy>=yy.max()-2]))+365
    axis=float(REST['Head'][0])
    # Crown parting displacements measured on the previous plates. The
    # crown and chin can have different errors in a hand-painted pose.
    crown=float(np.interp(stage,(1,2,3,4,6,7,9,11,12,14,16,19,21,23,25),
                         (0,3,7,16,18,17,11,7,6,4,4,6,4,1,0)))
    weight=float(interpolate(stage,[(1,0),(3,1),(19,1),(24,0)]))
    jaw=(axis-jaw_x)*weight
    crown*=weight
    py,px=np.mgrid[:image.height,:image.width]
    height=np.clip((py-top)/(bottom-top),0,1)

    def smoothstep(q):
        q=np.clip(q,0,1)
        return q*q*(3-2*q)

    jaw_weight=smoothstep((height-.48)/.37)
    front_amount=((1-jaw_weight)*crown+jaw_weight*jaw)*(.76+.24*smoothstep(height/.38))
    linked=(.55*crown+.45*jaw)*.55
    sx=px.astype(np.float32)
    for _ in range(6):
        x=sx+x0
        posterior=smoothstep((x-454)/106)
        outer=smoothstep((x-554)/101)
        dx=((1-posterior)*front_amount+posterior*linked)*(1-outer)
        sx=px-dx
    return rgba(cv2.remap(premult(image),np.float32(sx),np.float32(py),
                          cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT))

def round_bow_jaw(image,stage):
    """Restore cheek and jaw width at the two tight sections of the bow."""
    strength=float(np.interp(stage,(3,4,5,6,7,8,9,10,11,12,13,14,15,16,18),
                             (0,.50,.95,.73,.30,0,0,.40,.90,1,1,.96,.82,.56,0)))
    if strength==0:
        return image
    pixels=np.asarray(image,dtype=np.int16)
    x0=REGION[0]
    top,bottom=image.getbbox()[1::2]
    face_start=top+int((bottom-top)*.59)
    red,green,blue,alpha=pixels[face_start:,365-x0:441-x0].transpose(2,0,1)
    skin=(alpha>=128)&(red>=211)&(green>=152)&(blue>=128)&(
        red-green>12)&(red-green<83)&(green-blue>6)&(green-blue<48)
    rows,cols=np.nonzero(skin)
    if not len(rows):
        return image
    floor=face_start+rows.max()
    center=float(np.median(cols[rows>=rows.max()-2]))+365-x0
    y,x=np.mgrid[:image.height,:image.width]
    sy=y.astype(float)
    sx=x.astype(float)
    # Keep both the facial center and the nose/mouth ink stable. Widen the
    # lower cheeks and ease the flanks of the jaw below their old
    # contour while retaining the central chin and the foremost hair.
    for _ in range(7):
        width=sx-center
        rise=floor-sy
        radius=np.abs(width)
        taper=np.clip((128-radius)/46,0,1)
        face=np.clip((104-rise)/28,0,1)*np.clip((rise+8)/14,0,1)
        # The tip itself widens gently below the mouth. A strong lift
        # along the edges would turn the old point into a scalloped line.
        protect=np.clip((rise-19)/18,0,1)
        protect=protect*protect*(3-2*protect)
        width_gain=.15*np.exp(-((rise-43)/32)**2)+.23*np.exp(-((rise-9)/18)**2)
        horizontal=width*strength*width_gain*(1-protect*np.exp(-(radius/23)**4))*taper*face
        vertical=strength*1.2*np.exp(-((rise-14)/22)**2)*(
            1-np.exp(-(radius/33)**2))*taper*face
        sx=x-horizontal
        sy=y-vertical
    # Transfer the revised lower-face area without pulling nearby,
    # disconnected side locks through the face deformation.
    coords=(np.float32(sx),np.float32(sy))
    source=premult(image)
    warped=cv2.remap(source,*coords,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT)
    red,green,blue,alpha=pixels.transpose(2,0,1)
    face_skin=((alpha>=115)&(red>=204)&(green>=143)&(blue>=116)&
               (red-green>12)&(red-green<89)&(green-blue>5)&(green-blue<54))
    face_skin&=(y>=floor-103)&(y<=floor+5)&(np.abs(x-center)<112)
    # Highlights on a detached hair strand can share the skin palette.
    # Follow the component that contains the lower central cheek instead.
    _,labels=cv2.connectedComponents(face_skin.astype(np.uint8))
    seed=labels[max(0,floor-32):floor-9,round(center)-16:round(center)+17]
    ids=seed[seed>0]
    if not len(ids):
        return image
    source_mask=(labels==int(np.argmax(np.bincount(ids)))).astype(np.uint8)
    moved_mask=cv2.remap(source_mask,*coords,cv2.INTER_NEAREST,borderMode=cv2.BORDER_CONSTANT)
    composite_area=cv2.dilate(source_mask|moved_mask,np.ones((7,7),np.uint8))
    blend=cv2.GaussianBlur(composite_area.astype(np.float32),(5,5),1.0)[:,:,None]
    return rgba(source*(1-blend)+warped*blend)


def build_plates(front,save):
    from four_key_bow import make_plates
    make_plates(front,save,match_jaw_profile)
