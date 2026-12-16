import numpy as np,cv2 as cv,sys,csv,json
from pathlib import Path
out=Path(__file__).resolve().parents[1]
def read(folder,version,kind):
 raw=np.memmap(folder/f'compare/{kind}-v{version}.rgb',dtype='uint8',mode='r',shape=(567 if kind=='continuity' else 97,960,640,3))
 if kind=='continuity':raw=raw[398:495]
 return [cv.cvtColor(cv.resize(im[:192,160:480],(640,384),interpolation=cv.INTER_LANCZOS4),cv.COLOR_RGB2GRAY) for im in raw]
def curve(name):
 m=json.loads((out/'runtime/motions/ContinuityCheck.motion3.json').read_text(encoding='utf8'))
 c=next(c for c in m['Curves'] if c['Id']==name)
 return np.array(c['Segments'][1::3][398:495])
def measure(images,angle):
 result=[]
 for n,im in enumerate(images):
  row=[]
  for mid,side in [(282,-1),(368,1)]:
   a=angle[n];cx=round(325+3.35*a+side*(42-.035*a*a))
   t=images[0][261:293,mid-16:mid+16]
   m=cv.matchTemplate(im[236:311,cx-32:cx+32],t,cv.TM_CCOEFF_NORMED)
   _,score,_,(x,y)=cv.minMaxLoc(m)
   if not 0<y<len(m)-1:row.append(0);continue
   l,c,r=m[y-1:y+2,x]
   dy=.5*(l-r)/(l+r-2*c)
   row.append(round(float(y+252+dy),2))
  result.append(row)
 return np.array(result)
