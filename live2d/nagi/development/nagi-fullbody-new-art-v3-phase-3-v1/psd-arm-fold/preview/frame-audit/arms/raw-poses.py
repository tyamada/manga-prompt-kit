from pathlib import Path
import sys,json,subprocess as sp
d=Path(__file__).resolve().parent
w,cub=map(Path,sys.argv[1:3])
exec((d/'compare.py').read_text(encoding='utf8').split('def write(')[0])
exec('def boundary'+(d/'corner.py').read_text(encoding='utf8').split('def boundary')[1].split('for i in range(51)')[0])
frames=[*range(44,51),*range(128,133),*range(223,228)]
def render(root):
    run=root/'runtime'
    cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
    a=np.array([c['Segments'][1::3] for c in cs]).T
    np.savetxt(w/'raw-poses.csv',a[frames],delimiter=',',fmt='%.7g')
    cmd=[cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar'),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p) for p in sorted(run.glob('texture_*.png'))),w/'raw-poses.csv',','.join(x['Id']for x in cs)]
    return np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,1024,640,3)[:,:,:,::-1]
old=render(d.parents[3]/'psd-arm-curve')
new=render(d.parents[2])
cap=cv.VideoCapture(str(d.parents[3]/'psd-focus/preview/psd.mp4'))
rows=[['F','側','種別','肘折れ角','前腕角','手角','前腕長','前腕幅','肘寄り','中央','袖口寄り']]
tiles=[]
for j,i in enumerate(frames):
    cap.set(cv.CAP_PROP_POS_FRAMES,i)
    oldgray=cv.cvtColor(cap.read()[1][80:,:640],cv.COLOR_BGR2GRAY)
    side=int(i>200)
    k=min(refs,key=lambda x:abs(x-i))
    images=[norm(refs[k][0][1],phase(i)),old[j],new[j]]
    for pic,title in zip(images[1:],('前版','今回')):
        newgray=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)
        u,f,h=[p[0] for p in measure(i,pic,1,side,0)]
        section=profile(pic,f[:2],f[2:4])
        widths=section[:,1]-section[:,0]
        rows.append([i,'左右'[side],title,round(float(corner(trace(pic))),1) if i<100 else '',*np.round([f[4],h[4],f[5],f[6],np.median(widths[:3]),np.median(widths[5:8]),np.median(widths[-3:])],1)])
    if i in (46,47,48,49,130,225):
        x,y=(301,365) if side else (131,291)
        stripe=np.hstack([p[y:y+130,x:x+150]for p in images])
        cv.putText(stripe,f'F{i} / art {k}',(2,14),cv.FONT_HERSHEY_SIMPLEX,.39,(70,60,50),1,cv.LINE_AA)
        tiles.append(stripe)
with (d/'raw-poses.csv').open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,lineterminator='\n').writerows(rows)
cv.imwrite(str(d/'raw-poses.png'),cv.resize(np.vstack(tiles),None,fx=2,fy=2))
