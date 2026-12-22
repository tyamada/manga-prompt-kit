"""Use the new head drawings for localized jaw and cheek inbetweens."""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image


def skin_mask(pixels):
    r,g,b,a=np.asarray(pixels,dtype=np.int16).transpose(2,0,1)
    return (a>=110)&(r>=202)&(g>=140)&(b>=114)&(r-g>11)&(r-g<90)&(g-b>4)&(g-b<55)


def face_region(image,center,top,bottom):
    mask=skin_mask(image)
    y,x=np.ogrid[:mask.shape[0],:mask.shape[1]]
    extent=(y>=top)&(y<=bottom)&(abs(x-center)<mask.shape[1]*.29)
    closed=cv2.morphologyEx((mask&extent).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    _,labels=cv2.connectedComponents(closed)
    seed=labels[max(top,bottom-54):bottom-9,round(center)-20:round(center)+21]
    hits=seed[seed>0]
    if hits.size==0:
        raise ValueError('No connected face area')
    return (labels==np.bincount(hits).argmax()).astype(np.uint8)


def jaw(image,x0):
    mask=skin_mask(image)
    yy,xx=np.nonzero(mask[:,365-x0:441-x0])
    iy=int(yy.max())
    return float(np.median(xx[yy>=iy-2]))+365-x0,iy


def premult(image):
    a=np.asarray(image,dtype=np.float32)/255
    a[:,:,:3]*=a[:,:,3:4]
    return a


def unpremult(a):
    alpha=np.clip(a[:,:,3:4],0,1)
    rgb=np.clip(a[:,:,:3]/np.maximum(alpha,1/255),0,1)
    return Image.fromarray(np.uint8(np.round(np.concatenate((rgb,alpha),axis=2)*255)))


def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)


def make_donor(file,registered_width,cx_hint,chin_band,scale_y):
    image=Image.open(file).convert('RGBA')
    bounds=image.getchannel('A').point(lambda v:255 if v>=128 else 0).getbbox()
    image=image.crop(bounds)
    image=image.resize((registered_width,round(image.height*registered_width/image.width)),
                       Image.Resampling.LANCZOS)
    skin=skin_mask(image)
    center=round(image.width*cx_hint)
    window=skin[round(image.height*chin_band[0]):round(image.height*chin_band[1]),center-37:center+38]
    y,x=np.nonzero(window)
    chin=round(image.height*chin_band[0])+int(y.max())
    center=center-37+float(np.median(x[y>=y.max()-2]))
    region=face_region(image,center,max(0,chin-126),chin+5)
    art=np.asarray(image).copy()
    # Retain the fine original jaw ink and a single antialiased edge.
    outline=cv2.dilate(region,np.ones((5,5),np.uint8))
    art[:,:,3]=np.where(outline>0,art[:,:,3],0)
    return premult(art),region,center,chin,scale_y


def width_range(mask,y,center):
    x=np.flatnonzero(mask[int(np.clip(round(y),0,mask.shape[0]-1))])
    if x.size<3:
        return center-3,center+3
    return float(x[0]),float(x[-1])


def transfer(image,donor,amount,x0,width_scale):
    if amount==0:
        return image
    base=premult(image)
    skin=skin_mask(image)
    cx,cy=jaw(image,x0)
    region=face_region(image,cx,max(0,cy-115),cy+5)
    drawn,drawn_mask,dx,dy,y_scale=donor
    y,x=np.mgrid[:image.height,:image.width]
    rise=cy-y
    # Keep the visible eye, nose and mouth from the approved shot. Use the
    # actual newly drawn texture and outline on the cheeks and lower jaw.
    donor_y=dy-rise/y_scale
    donor_x=dx+(x-cx)/width_scale
    art=cv2.remap(drawn,np.float32(donor_x),np.float32(donor_y),cv2.INTER_CUBIC)
    skin_donor=cv2.remap(drawn_mask,np.float32(donor_x),np.float32(donor_y),cv2.INTER_NEAREST)
    # Average neighboring scanlines before projecting the contour.
    # This keeps the thin jaw ink smooth where antialiasing or a strand
    # breaks one measured skin row.
    start=max(0,cy-69)
    stop=min(image.height,cy+1)
    profiles=[]
    for row in range(start,stop):
        l,r=width_range(region,row,cx)
        dl,dr=width_range(skin_donor,row,cx)
        if min(r-l,dr-dl)<8:
            dl,dr=l,r
        influence=amount*float(smooth((69-(cy-row))/25))
        profiles.append((l,r,np.clip((dl-l)*influence,-14,14),np.clip((dr-r)*influence,-14,14)))
    profile=cv2.GaussianBlur(np.array(profiles,dtype=np.float32),(1,13),2.4)
    x_src=x.astype(float)
    for row,(l,r,left_shift,right_shift) in enumerate(profile,start):
        h=cy-row
        tip=smooth(h/8)
        l2=l+left_shift*tip
        r2=r+right_shift*tip
        ray=x[row]-cx
        new_half=np.where(ray>=0,r2-cx,cx-l2)
        old_half=np.where(ray>=0,r-cx,cx-l)
        relative=np.abs(ray)/np.maximum(new_half,1)
        weight=smooth((relative-.34)/.64)*(1-smooth((relative-1.04)/.28))
        x_src[row]=x[row]+weight*ray*(np.maximum(old_half,1)/np.maximum(new_half,1)-1)
    warped=cv2.remap(base,np.float32(x_src),np.float32(y),cv2.INTER_CUBIC)
    warped_region=cv2.remap(region,np.float32(x_src),np.float32(y),cv2.INTER_NEAREST)
    hull=cv2.dilate(region|warped_region,np.ones((9,9),np.uint8))
    side=smooth((np.abs(x-cx)-25)/30)
    near_chin=1-smooth((rise-4)/17)
    area=smooth((63-rise)/21)*np.maximum(side,near_chin)
    warp_mix=cv2.GaussianBlur(hull.astype(np.float32),(5,5),.9)
    composite=base*(1-warp_mix[:,:,None])+warped*warp_mix[:,:,None]
    donor_alpha=np.clip(art[:,:,3],0,1)
    common=(donor_alpha>.95)&(base[:,:,3]>.95)&skin&(np.abs(x-cx)<43)&(rise>25)&(rise<55)
    if np.count_nonzero(common)>20:
        tone=np.median((base[:,:,:3]-art[:,:,:3])[common],axis=0)
        art[:,:,:3]+=np.clip(tone,-.075,.075)*art[:,:,3:4]
    # The drawn surface is mixed inside the registered cheek. Its contour
    # geometry, already used above, need not be double-exposed at the edge.
    active=cv2.erode(skin_donor & warped_region,np.ones((9,9),np.uint8)).astype(np.float32)
    paint=cv2.GaussianBlur(active,(5,5),.9)*area*amount*.86
    paint*=np.minimum(donor_alpha,composite[:,:,3])
    return unpremult(composite*(1-paint[:,:,None])+art*paint[:,:,None])


def match_jaw_profile(image,stage,x0):
    """Keep the jaw's contour continuous across the change of bow drawings."""
    strength=float(np.interp(stage,(1,2,3,4,5,10,13,15,17,19),
                             (0,.26,.72,.95,1,1,1,.64,.27,0)))
    if strength==0:
        return image
    cx,cy=jaw(image,x0)
    region=face_region(image,cx,max(0,cy-105),cy+3)
    yy,xx=np.mgrid[:image.height,:image.width]
    sx=xx.astype(np.float32)
    source=premult(image)
    # Widths are measured at heights above the same chin point. This
    # removes the flat, wide jaw early on and carries enough cheek width
    # through the later texture change, without resizing the head.
    heights=(0,4,8,15,25,38,52,64,76,85)
    key_profiles=((3,(10,26,40,66,94,119,140,151,156,158)),
                  (7,(10,25,42,66,96,120,141,151,156,158)),
                  (10,(10,25,43,67,96,121,141,150,155,157)),
                  (11,(10,25,44,69,106,123,140,149,155,157)),
                  (12,(10,25,44,70,111,123,141,150,156,158)),
                  (14,(10,26,44,69,101,125,144,152,157,158)),
                  (19,(10,26,44,70,100,124,141,146,149,150)))
    goal=np.array([np.interp(stage,[i for i,_ in key_profiles],[w[j] for _,w in key_profiles])
                   for j in range(len(heights))])
    start=max(0,cy-83)
    stop=min(image.height,cy+1)
    contour=np.array([width_range(region,y,cx) for y in range(start,stop)],dtype=np.float32)
    filtered=cv2.GaussianBlur(contour,(1,9),1.65)
    for y,(l,r) in enumerate(filtered,start):
        h=cy-y
        blend=float(smooth(h/7)*smooth((83-h)/23))*strength
        width=float(np.interp(h,heights,goal))
        if not blend or r-l<6:
            continue
        left_move=blend*np.clip(cx-width/2-l,-20,20)
        right_move=blend*np.clip(cx+width/2-r,-20,20)
        run=xx[y]-cx
        for sign,edge,move in ((-1,l,left_move),(1,r,right_move)):
            mask=run*sign>0
            former=abs(edge-cx)
            updated=max(3,former+sign*move)
            protected=min(23,former*.42,updated*.42)*float(smooth((h-13)/17))
            outer=max(former,updated)+30
            distance=np.abs(run[mask])
            mapped=np.interp(distance,(0,protected,updated,outer),(0,protected,former,outer))
            sx[y,mask]=cx+sign*np.where(distance<outer,mapped,distance)
    # Smooth the displacement field, then resample once. Compositing two
    # registered contours can leave a double line where the cheek narrows.
    displacement=cv2.GaussianBlur(sx-np.float32(xx),(11,13),1.9)
    maps=(np.float32(xx)+displacement,yy.astype(np.float32))
    return unpremult(cv2.remap(source,*maps,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT))
