from pathlib import Path
import cv2 as cv,numpy as np,csv,json,sys
base,work=map(Path,sys.argv[1:3])
out=Path(__file__).resolve().parents[1]
dest=out/'preview'
source=out.parent/out.name.replace('186','183')/'preview/nagi-vr'
tmp=base/'nagi-vr'
d=np.load(tmp/'screen.npz')
eyes=d['v'][0,d['iris']]
origin=(eyes.min(0)+eyes.max(0))/2
scale=1079.880517814267
def read(folder,ver):
 return np.memmap(folder/f'compare/continuity-v{ver}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[398:495]
raw=read(work,186)
old=read(Path(sys.argv[3]),185)
def imgs(n):
 a=cv.resize(raw[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4)
 im=cv.imread(str(tmp/f'matched-{n+1:04}.png'))
 k=scale*.381/600
 b=cv.warpAffine(im,np.array([[k,0,324-300*k],[0,k,277-300*k+(origin[2]-1.501)*scale]]),(640,432),flags=cv.INTER_LANCZOS4)
 return a,b

import subprocess
movie=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-s','1440x448','-r','15','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','13','-movflags','+faststart',str(dest/'v185-v186-alpha44.mp4')],stdin=subprocess.PIPE)
grid=[]
for n in range(97):
 a,b=imgs(n)
 prev=cv.resize(old[n,:216,160:480,::-1],(640,432),interpolation=cv.INTER_LANCZOS4)
 panels=[]
 for title,img in zip(['v185','v186','VR alpha44'],[prev,a,b]):
  panel=cv.copyMakeBorder(img[28:428,80:560],48,0,0,0,cv.BORDER_CONSTANT,value=(80,94,16) if title=='v186' else (63,44,30))
  cv.putText(panel,f'{title}   F{n:02d}   {n/30:.3f}s',(18,32),cv.FONT_HERSHEY_DUPLEX,.77,(255,255,255),1,cv.LINE_AA)
  panels.append(panel)
 movie.stdin.write(np.hstack(panels).tobytes())
 if n in [12,35,56,60,65,82,84,88]:
  cells=[]
  for title,img in zip(['v185','v186','VR alpha44'],[prev,a,b]):
   cell=cv.copyMakeBorder(img[207:408,140:508],35,0,0,0,cv.BORDER_CONSTANT,value=(63,44,30))
   cv.putText(cell,f'{title}    {n/30:.3f}s',(15,24),cv.FONT_HERSHEY_DUPLEX,.61,(255,255,255),1,cv.LINE_AA)
   cells.append(cell)
  grid.append(np.hstack(cells))
movie.stdin.close()
assert movie.wait()==0
cv.imwrite(str(dest/'comparison.jpg'),np.vstack(grid),[cv.IMWRITE_JPEG_QUALITY,96])
