from pathlib import Path
import numpy as np,cv2 as cv,csv
out=Path(__file__).resolve().parents[1]
preview=out/'preview'
def decode(p):
 cap=cv.VideoCapture(str(p))
 frames=np.array([cap.read()[1] for _ in range(63)])
 assert frames.shape==(63,768,640,3) and not cap.read()[0]
 return frames
a=decode(out.parent/(out.name[:-3]+'178')/'preview/mouth-v178.mp4')
b=decode(preview/'mouth-v179.mp4')
def lip(im):
 y,x=np.where(im[326:361,302:350,1]<185)
 return int(np.ptp(x)+1),int(np.ptp(y)+1)
def diff(im,ref):
 return round(float(cv.absdiff(im[326:361,302:350],ref[326:361,302:350]).mean()),2)
rows=[]
for n in range(63):
 rows.append([n,f'{n/30:.3f}',*lip(a[n]),*lip(b[n]),*[diff(im[n],im[max(0,n-1)]) for im in [a,b]]])
with (preview/'mouth.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 w=csv.writer(stream,lineterminator='\n')
 w.writerow(['F','秒','v178幅','v178高さ','v179幅','v179高さ','v178口前コマ差','v179口前コマ差'])
 w.writerows(rows)
def panel(im,label,eye):
 crop=im[232:300,249:403] if eye else im[327:360,292:360]
 pic=cv.resize(crop,(308,136 if eye else 150),interpolation=cv.INTER_CUBIC)
 pic=cv.copyMakeBorder(pic,27,0,0,0,cv.BORDER_CONSTANT,value=(76,50,29))
 return cv.putText(pic,label,(8,20),0,.56,(255,255,255),1,cv.LINE_AA)
def ref(code):
 src=cv.imread(str(out.parent/f'nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-{code}.png'))
 return cv.warpAffine(src,np.float32([[1,0,66],[0,1,82]]),(640,768))
result=[]
for n,code in [(28,'100'),(48,'018')]:
 r=ref(code)
 result.append(np.hstack([panel(im,label,False) for im,label in [(r,'Art '+code),(a[n],f'v178 F{n}'),(b[n],f'v179 F{n}')]]))
 print(n,lip(r),lip(a[n]),lip(b[n]),diff(a[n],r),diff(b[n],r))
cv.imwrite(str(preview/'focus.png'),np.vstack([np.hstack([panel(im[14],label,True) for im,label in [(a,'v178 F14'),(b,'v179 F14'),(b,'v179 F15')]])]+result))
for name,frames in [('eyes',range(10,18)),('maximum',[23,24,25,26,27,28,36,37,38,39,40,41]),('closing',range(44,52))]:
 panels=[panel(b[n],f'v179 F{n}',name=='eyes') for n in frames]
 cv.imwrite(str(preview/(name+'.png')),np.vstack([np.hstack(panels[i:i+4]) for i in range(0,len(panels),4)]))
with (preview/'art-check.csv').open('w',encoding='utf-8-sig',newline='') as stream:
 w=csv.writer(stream,lineterminator='\n')
 w.writerow(['F','秒','原画','原画幅','原画高さ','v178口RGB平均絶対差','v179口RGB平均絶対差'])
 for n in [*range(28,37),48]:
  code='018' if n==48 else '100'
  r=ref(code)
  d,e=diff(a[n],r),diff(b[n],r)
  assert e<d
  w.writerow([n,f'{n/30:.3f}',code,*lip(r),d,e])
assert rows[49][-1]<rows[49][-2]
