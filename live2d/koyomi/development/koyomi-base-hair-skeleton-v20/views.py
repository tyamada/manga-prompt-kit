import runpy
d=runpy.run_path('all-hair.py')
import cv2,numpy as np
def draw(i):
    im,_=d['frame'](0,i,d['template'](0),d['view'][i],0,d['q'][i],d['h'][i,9])
    return cv2.resize(im[173:919,44:940],(240,200))
cv2.imwrite('views.jpg',np.vstack([np.hstack([draw(i) for i in range(k,k+360,90)]) for k in range(0,1440,360)])[:,:,::-1])
