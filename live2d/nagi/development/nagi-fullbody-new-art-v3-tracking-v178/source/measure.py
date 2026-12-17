from pathlib import Path
import sys,csv,numpy as np,cv2 as cv
out=Path(__file__).resolve().parents[1]
art=out.parent/'nagi-fullbody-new-art-v3-mouth-midpoints-v1/art'
a,b=[np.memmap(Path(d)/f'compare/continuity-v{v}.rgb',dtype='uint8',mode='r',shape=(567,960,640,3))[504:,:384,160:480] for d,v in zip(sys.argv[1:],(177,178))]
def panel(img,label):
 s=cv.resize(img[124:187,118:206,::-1],(352,252),interpolation=cv.INTER_CUBIC)
 s=cv.copyMakeBorder(s,32,0,0,0,cv.BORDER_CONSTANT,value=(70,52,32))
 return cv.putText(s,label,(10,22),cv.FONT_HERSHEY_SIMPLEX,.53,(255,255,255),1,cv.LINE_AA)
rows=[];sheet=[]
for file in sorted(art.glob('mouth-*.png')):
 n=round(int(file.stem[6:10])*.03)
 im=cv.imread(str(file),-1)
 target=cv.resize(im[:,:,:3],(320,384),interpolation=cv.INTER_AREA)[:,:,::-1]
 for label,sl in [('mouth',np.s_[163:180,153:173]),('blink',np.s_[130:152,127:199])]:
    if label=='blink' and n not in (9,11,13,15):continue
    diff=[float(np.abs(x[n][sl].astype(float)-target[sl]).mean()) for x in (a,b)]
    rows.append([n,f'{n/30:.3f}',file.name,label,*np.round(diff,3)])
    print(n,label,*np.round(diff,2))
 sheet.append(np.hstack([panel(x,f'{name}   F{n}   {n/30:.3f} s') for x,name in [(target,'Art'),(a[n],'v177'),(b[n],'v178')]]))
assert len(rows)==16
for j in range(2):
 cv.imwrite(str(out/'preview'/f'art-{j+1}.png'),np.vstack(sheet[j*6:(j+1)*6]))
with (out/'preview/art-check.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','秒','原画','対象','v177 RGB平均絶対差','v178 RGB平均絶対差'])
 w.writerows(rows)
