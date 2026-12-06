"""Cut the palm and downward eye shapes from the three-column-peak pose artwork."""
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

root=Path(sys.argv[1])
out=Path('layers')
palm=Image.open(root/'gesture-present.png').convert('RGBA')
points=[(738,303),(745,301),(754,301),(764,296),(776,293),(783,293),
        (793,296),(801,302),(803,309),(803,316),(798,322),(785,328),
        (772,328),(759,324),(750,321),(739,318),(735,316),(736,314),(742,313),
        (750,313),(755,308),(747,309),(740,308),(738,307)]
mask=Image.new('L',palm.size)
ImageDraw.Draw(mask).polygon(points,fill=255)
palm.putalpha(mask.filter(ImageFilter.GaussianBlur(.65)))
theta=np.deg2rad(-76)
matrix=1.37*np.array([[np.cos(theta),-np.sin(theta)],[np.sin(theta),np.cos(theta)]])
# The source wrist matches the center of the cuff, in WristR local space.
src=np.array([799,311])
dst=np.array([297-241,748-727])
mat=np.column_stack((matrix,dst-matrix@src))
source=np.array(palm,dtype=np.float32)/255
source[:,:,:3]*=source[:,:,3:]
pixels=cv2.warpAffine(source,mat,(114,135),flags=cv2.INTER_CUBIC)
pixels[:,:,:3]/=np.maximum(pixels[:,:,3:],1e-7)
Image.fromarray(np.uint8(np.clip(pixels,0,1)*255)).save(out/'HandRPalmUp.png')

bow=Image.open(root/'gesture-thanks.png').convert('RGBA')
for side,box,size in [('R',(839,205,874,228),(53,40)),('L',(898,205,929,228),(55,43))]:
    eye=bow.crop(box).resize(size,Image.Resampling.LANCZOS)
    alpha=Image.new('L',size)
    ImageDraw.Draw(alpha).rounded_rectangle((1,1,size[0]-2,size[1]-2),radius=9,fill=255)
    eye.putalpha(alpha.filter(ImageFilter.GaussianBlur(2)))
    eye.save(out/f'EyeDown{side}.png')
