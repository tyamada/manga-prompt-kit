from pathlib import Path
import csv,cv2 as cv,json,numpy as np
out=Path(__file__).resolve().parent
def read(name):return list(csv.reader((out/(name+'.csv')).read_text('utf-8-sig').splitlines()))[1:]
frames=read('frames')
rows=read('compare')
data=[[f[2],f[3],[]] for f in frames]
for i,sec,kind,j,name,p,*_ in rows:
 assert (out.parents[2]/p).is_file()
 data[int(i)][2].append([j,name,p])
assert len(data)==567 and all(r[2] for r in data)
(out/'data.js').write_text('const records='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
def tiles(name,ids,cols,box,scale):
 pics=[]
 for i in ids:
  frame=images[i]
  pic=cv.resize((frame[148:200,245:405] if name=="eyes" and 221<=i<=223 else frame[box]),None,fx=scale,fy=scale,interpolation=cv.INTER_CUBIC)
  pic=cv.copyMakeBorder(pic,24,0,0,0,cv.BORDER_CONSTANT,value=(70,50,29))
  pics.append(cv.putText(pic,f'F{i}    {i/30:.3f} s',(6,17),0,.46,(255,255,255),1,cv.LINE_AA))
 cv.imwrite(str(out/(name+'.jpg')),np.vstack([np.hstack(pics[j:j+cols]) for j in range(0,len(ids),cols)]),[cv.IMWRITE_JPEG_QUALITY,97])
edges=[15,105,198,287,398,504]
gap=[96,189,278,389,494]
jumps=[20,92,110,181,203,268,292,379,399,494]
blinks=[48,91,134,182,222,292,346,382,447,495,518]
groups=[('switches',[j for i in edges+gap for j in range(i-2,i+2)],4,np.s_[38:214,224:414],1.25),
 ('hair',[j for i in jumps for j in (i-1,i)],4,np.s_[40:228,228:413],1.4),
 ('eyes',[j for i in blinks for j in range(i-1,i+2)],3,np.s_[110:162,245:405],1.7),
 ('ending',[492,493,494,495,496,497,500,503,504,517,518,519],3,np.s_[110:194,245:405],2),
 ('hands',list(range(125,133)),4,np.s_[282:440,81:263],1.5)]
images={}
wanted={128,207,263,324,448,532,552}|set(i for _,ids,*rest in groups for i in ids)
cap=cv.VideoCapture(str(out.parent/'continuity-v179-ritsu.mp4'))
for j in range(27):
 sheet=cv.imread(str(out/f'sheet-{j:02}.jpg'))
 assert sheet.shape==(2880,4480,3)
 for k in range(21):
  i=j*21+k
  ok,v=cap.read()
  y,x=divmod(k,7)
  assert ok and cv.absdiff(v[:,:640],sheet[y*960:y*960+960,x*640:x*640+640]).mean()<3
  if i in wanted:images[i]=v[:,:640].copy()
for args in groups:tiles(*args)


import audit
def panel(pic,label):
 pic=cv.copyMakeBorder(pic,26,0,0,0,cv.BORDER_CONSTANT,value=(64,46,29))
 return cv.putText(pic,label,(6,18),0,.5,(245,245,245),1,cv.LINE_AA)
for n,box in [(128,np.s_[255:432,47:260]),(263,np.s_[410:570,169:473]),(324,np.s_[410:570,158:462])]:
 pics=[panel(images[n][box],f'v179 F{n}')]
 for j,(_,p) in enumerate(audit.refs[n]):
  pics.append(panel(audit.art(p,audit.phase(n))[box],('v85' if not j else {128:'v161',263:'F263',324:'v112'}[n])+' '+p.stem))
 cv.imwrite(str(out/f'art-{n}.png'),cv.resize(np.hstack(pics),None,fx=1.5,fy=1.5,interpolation=cv.INTER_CUBIC))
