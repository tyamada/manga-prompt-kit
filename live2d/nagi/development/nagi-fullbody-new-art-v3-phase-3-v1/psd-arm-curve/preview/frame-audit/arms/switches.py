from pathlib import Path
import cv2 as cv, numpy as np
dst=Path(__file__).resolve().parent
cap=cv.VideoCapture(str(dst.parents[1]/'psd.mp4'))
shots=[]
cases=[(51,152,381),(78,96,419),(120,165,425),(164,190,410),(130,202,365),(134,201,366)]
for i in range(567):
 assert cap.grab()
 for f,x,y in cases:
    if f-2<=i<=f+2:
        im=cap.retrieve()[1][80:,:640]
        a=im[y-84:y+128,x-96:x+96].copy()
        a=cv.copyMakeBorder(a,28,0,0,4,cv.BORDER_CONSTANT,value=(55,38,25))
        cv.putText(a,f'F{i}   {(i-(15 if i<100 else 105))/30:.3f}s',(6,20),0,.53,(230,244,245),1,cv.LINE_AA)
        shots.append(a)
assert len(shots)==30 and not cap.read()[0]
cv.imwrite(str(dst/'switches.png'),np.vstack([np.hstack(shots[i:i+5]) for i in range(0,30,5)]))
