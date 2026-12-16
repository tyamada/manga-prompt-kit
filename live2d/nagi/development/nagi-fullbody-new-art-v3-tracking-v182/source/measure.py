from level import *
base,work=map(Path,sys.argv[1:])
preview=out/'preview'
op=curve('ParamEyeLOpen')
a=curve('ParamAngleX')
def movie(v,k):
 folder=out.parent/out.name.replace('182',str(v))/'preview'
 cap=cv.VideoCapture(str(folder/(f'continuity-v{v}-ritsu.mp4' if k=='continuity' else f'turn-v{v}.mp4')))
 images=[]
 for n in range(567 if k=='continuity' else 97):
  ok,im=cap.read()
  assert ok
  if k=='continuity':
   if n<398 or n>494:continue
   im=cv.resize(im[:384,160:480],(640,768),interpolation=cv.INTER_LANCZOS4)
  images.append(im)
 assert not cap.read()[0]
 return images
def crop(im,label):
 b=im[226:340,181:466].copy()
 for x in (0,265):cv.line(b,(x,51),(x+19,51),(198,150,0),2)
 b=cv.copyMakeBorder(b,23,0,0,0,cv.BORDER_CONSTANT,value=(72,50,25))
 cv.putText(b,label,(8,16),0,.48,(255,255,255),1,cv.LINE_AA)
 return b
with (preview/'eye-height.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['対象','F','区間秒','通し秒','開眼入力','v181左Y','v181右Y','v182左Y','v182右Y'])
 for kind in ['turn','continuity']:
  mask=op==1 if kind=='continuity' else np.ones(97,bool)
  ims=[movie(v,kind) for v in [181,182]]
  for source in ['Core','MP4']:
   before,after=[measure(read(folder,version,kind) if source=='Core' else [cv.cvtColor(im,cv.COLOR_BGR2GRAY) for im in ims[j]],a) for j,(folder,version) in enumerate([(base,181),(work,182)])]
   for n in range(97):w.writerow([kind+' '+source,n,f'{n/30:.3f}',f'{(n+398)/30:.3f}',op[n] if kind=='continuity' else 1,*([*before[n],*after[n]] if mask[n] else ['']*4)])
   print(kind,source,mask.sum(),before[mask].min(0),before[mask].max(0),after[mask].min(0),after[mask].max(0),np.abs(after[mask]-277).mean(0))
  rows=[]
  for n in ([0,12,24,35,53,72,83,91] if kind=='turn' else [0,12,24,35,44,47,50,53,72,83,91,94]):
   rows.append(np.hstack([crop(im[n],f'v{181+j}    F{n:02}    {n/30:.3f} s') for j,im in enumerate(ims)]))
  cv.imwrite(str(preview/(kind+'-eyes.png')),np.vstack(rows))
