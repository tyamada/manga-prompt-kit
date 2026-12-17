from split import *
from PIL import Image,ImageFont,ImageDraw
import subprocess
raw=np.memmap(Path(sys.argv[1])/'compare/turn-v195.rgb','uint8','r',shape=(97,960,640,3))
font=ImageFont.truetype('meiryo.ttc',20);head=ImageFont.truetype('meiryob.ttc',25)
def label(im,x,y,t,b=False,tint=None):
 ImageDraw.Draw(im).text((x,y),t,font=head if b else font,fill=tint or ('#83e6cd' if b else '#e6eff9'))
bg='#101c29'
def tile(im,c):
 vals,tag=trace(im,c)
 c=round(c)
 box=im[170:303,c-108:c+108].copy()
 marked=box.copy()
 for i,col in enumerate(colors):
  piece=marked[29:125,14:175]
  m=tag==i+1
  piece[m]=np.clip(piece[m]*.24+np.array(col)*.76,0,255)
  x,y=vals[i,:2]
  if np.isfinite(x):
   a,b=round(x)-c+108,round(y)-170
   cv.line(marked,(a-3,b+3),(a+3,b+3),col,1)
 return [Image.fromarray(z[:,:,::-1]).resize((480,296),Image.Resampling.LANCZOS) for z in [box,marked]]
D=[];U=[]
for n,im in enumerate(frames):
 x=cv.resize(raw[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
 D.append(tile(im,v[n][0][11]));U.append(tile(x,features(x,n)[0][11]))
R={(n,j):tile(r['im'],art[n][j][0][11]) for n in keys for j,r in enumerate(refs[n])}
def legend(im,y):
 for i,t in enumerate(['長い中央','短い左外（眉側）','短い左内','短い右']):
  label(im,16+i*362,y,'■  '+t,True,tuple(reversed(colors[i])))
def render(n):
 canvas=Image.new('RGB',(1480,928),bg)
 k=min(keys,key=lambda t:abs(n-t))
 for j,(t,pair) in enumerate([(f'原画  F{k}　{k/30:.3f} 秒',R[k,0]),(f'圧縮前  F{n}　{n/30:.3f} 秒',U[n]),(f'単体動画  F{n}　{n/30:.3f} 秒',D[n])]):
  x=12+j*488
  label(canvas,x,8,t,True);canvas.paste(pair[0],(x,52));canvas.paste(pair[1],(x,352))
 legend(canvas,657)
 for j in range(5):
  idx=n+j-2
  if 0<=idx<97:
   x=12+292*j
   label(canvas,x,699,('▼  ' if j==2 else '')+f'F{idx}  {idx/30:.3f} 秒',j==2)
   canvas.paste(U[idx][1].resize((285,176),Image.Resampling.LANCZOS),(x,742))
 return canvas
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1480x928','-r','5','-i','-','-vf','fps=30','-c:v','libx264','-threads','4','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'fringe.mp4')],stdin=subprocess.PIPE)
for n in range(97):proc.stdin.write(render(n).tobytes())
proc.stdin.close()
assert proc.wait()==0
for idx,seq in enumerate([[0,15,50,59,64,83],[16,55,63,85,95,96]]):
 canvas=Image.new('RGB',(1476,1502),bg)
 label(canvas,14,8,'凪 v195　前髪　｜　左から原画、圧縮前、圧縮前の測定範囲　　横線は検出した毛先',True)
 legend(canvas,51)
 for row,n in enumerate(seq):
  k=min(keys,key=lambda t:abs(n-t))
  for j,t in enumerate([R[k,0][0],U[n][0],U[n][1]]):
   y=103+row*232;x=10+488*j
   f=k if not j else n
   label(canvas,x,y,('原画' if not j else 'v195')+f'   F{f}   {f/30:.3f} 秒')
   canvas.paste(t.crop((0,93,480,288)),(x,y+32))
 canvas.save(out/f'fringe-{idx+1}.jpg',quality=96)
for j,seq in enumerate([[13,14,15,16],[61,62,63,64],[82,83,84,85],[93,94,95,96]]):
 if not j:
  canvas=Image.new('RGB',(1480,1530),bg);label(canvas,12,8,'凪 v195　前髪のつながり　｜　上段は圧縮前、下段は検出範囲　　前髪中央に合わせて拡大',True);legend(canvas,51)
 for i,n in enumerate(seq):
  x=12+i*365;y=104+j*355
  label(canvas,x,y,f'F{n}   {n/30:.3f} 秒')
  for h in range(2):canvas.paste(U[n][h].crop((28,77,452,262)).resize((360,157)),(x,y+32+h*159))
canvas.save(out/'adjacent.jpg',quality=96)
