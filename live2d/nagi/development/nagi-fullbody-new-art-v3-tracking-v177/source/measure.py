import csv,sys
import numpy as np
import cv2 as cv
from pathlib import Path
out=Path(__file__).resolve().parents[1]
audit=out.parent/'nagi-fullbody-new-art-v3-tracking-v176/preview/turn-audit/audit.py'
ctx={'__file__':str(audit)}
exec(audit.read_text(encoding='utf8').split('names=[')[0],ctx)
base,work=map(Path,sys.argv[1:])
def raw(v):
 return np.memmap(work/'compare'/f'turn-v{v}.rgb',dtype='uint8',mode='r',shape=(97,960,640,3))
a,b=raw(176),raw(177)
def sharpness(img):
 return round(float(cv.Laplacian(cv.cvtColor(img[110:199,255:385],cv.COLOR_RGB2GRAY),cv.CV_64F).var()),1)
cap=cv.VideoCapture(str(out/'preview/turn-v177.mp4'))
before=ctx['pos'];frames=[cap.read()[1] for i in range(97)]
after=np.array([ctx['measure'](im,n) for n,im in enumerate(frames)])
rows=[];compare=[]
for i in range(97):
 row=[i,f'{i/30:.3f}',sharpness(a[i]),sharpness(b[i])]
 for p in (before,after):
  row.extend(p[i,:6:2])
  row.extend(p[i,:6:2]-p[i-1,:6:2] if i else ['']*3)
 rows.append(row)
 if i in [50,53,56,59,94]:
  ref=np.array(ctx['refs'][i][0]['xy'])
  errors=[(p[i]-ref)[:6:2] for p in (before,after)]
  compare.append([i,f'{i/30:.3f}',*errors[0],*errors[1]])
  print(compare[-1])
for file,header,data in [('positions','F,秒,左瞳差176,右瞳差176,口差176,左瞳差177,右瞳差177,口差177',compare),
 ('trajectory','F,秒,輪郭指標176,輪郭指標177,左瞳X176,右瞳X176,口X176,左瞳移動176,右瞳移動176,口移動176,左瞳X177,右瞳X177,口X177,左瞳移動177,右瞳移動177,口移動177',rows)]:
 with (out/'preview'/(file+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split(','));w.writerows(data)
def card(img,label):
 tile=cv.copyMakeBorder(img[204:386,162:478],29,0,0,0,cv.BORDER_CONSTANT,value=(79,53,35))
 cv.putText(tile,label,(10,20),cv.FONT_HERSHEY_SIMPLEX,.53,(255,255,255),1,cv.LINE_AA)
 return tile
sheet=[]
for n in [23,47,50,56,59,94]:
 ref=ctx['refs'][n][0]
 sheet.append(np.hstack([card(im,f'{label}    F{n}   {n/30:.3f} s') for label,im in [('Art',ref['im']),('v176',ctx['frames'][n]),('v177',frames[n])]]))
cv.imwrite(str(out/'preview/face.png'),np.vstack(sheet))
print([row[:4] for row in rows[47:50]])
def strip(i,arr):
 im=cv.resize(arr[i,88:159,238:402,::-1],None,fx=2,fy=2)
 return cv.putText(im,str(i),(3,18),cv.FONT_HERSHEY_SIMPLEX,.5,(10,110,220),1,cv.LINE_AA)
sheet=np.vstack([np.hstack([strip(i,arr) for i in [0,23,48,72]]) for arr in [a,b]])
cv.imwrite(str(out/'preview/brows.png'),sheet)
assert np.all(np.any(a[:,119:132]!=b[:,119:132],axis=(1,2,3)))
assert all(np.all(np.abs(row[5:])<np.abs(row[2:5])) for row in compare)
assert all(np.all(np.diff(after[lo:hi,:4:2],axis=0)*direction>=0) for lo,hi,direction in [(47,61,1),(91,97,-1)])
