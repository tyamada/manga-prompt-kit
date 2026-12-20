from pathlib import Path
import csv,cv2 as cv,numpy as np
out=Path(__file__).resolve().parent
def scan(root):
 cap=cv.VideoCapture(str(root/'psd.mp4'))
 rows=[]
 last=None
 for i in range(567):
    ok,pic=cap.read()
    assert ok
    cut=pic[80+114:80+610,:640].copy()
    if last is not None:
        d=cv.absdiff(last,cut)
        rows.append([round(d[:,:300].mean(),4),round(d[:,340:].mean(),4)])
    last=cut
 assert not cap.read()[0]
 cap.release()
 return np.array(rows)
x=scan(out.parents[3]/'psd-sleeve-depth/preview')
y=scan(out.parents[1])
with (out/'steps.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F前','F後','画面左前版','画面右前版','画面左今回','画面右今回'])
 for i,(a,b) in enumerate(zip(x,y)):w.writerow([i,i+1,*a,*b])
for l,r in [(15,96),(105,189),(198,278),(287,389),(398,494),(504,566)]:
 print(l,[(int(l+1+v[l:r,0].argmax()),v[l:r,0].max()) for v in (x,y)],y[l-1],y[r] if r<566 else None)
