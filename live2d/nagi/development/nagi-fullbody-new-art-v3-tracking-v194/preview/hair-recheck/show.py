from measure import *
from PIL import Image,ImageDraw,ImageFont
import subprocess
font=ImageFont.truetype('meiryo.ttc',19)
bold=ImageFont.truetype('meiryob.ttc',24)
def label(im,x,y,t,b=False):
 ImageDraw.Draw(im).text((x,y),t,font=bold if b else font,fill='#86ead8' if b else '#eef4ff')
def panels(im,feat):
 cat=extract(im,feat)[0]
 coded=(im*.25).astype('uint8')
 coded[cat>0]=np.array([[54,27,22],[130,81,62],[171,155,86],[87,224,255]],'uint8')[cat[cat>0]-1]
 return Image.fromarray(im[:,:,::-1]),Image.fromarray(coded[:,:,::-1])
original={n:panels(refs[n][0]['im'],art[n][0]) for n in keys}
video=[panels(im,v[i]) for i,im in enumerate(frames)]
bg='#101b29'
groups=[('左の外縁',18,(125,233,246,370)),('左の外縁',30,(125,233,246,370)),('耳前・左',15,(140,255,278,368)),('耳前・右',82,(360,230,502,370)),('右の襟',35,(350,396,458,495)),('後ろ髪',44,(139,285,502,438)),('後ろ髪',51,(139,285,502,438)),('右の毛先',62,(345,569,451,674)),('左の光沢',61,(132,113,389,241)),('右の光沢',65,(337,125,485,232)),('前髪',53,(196,100,455,268)),('待機復帰',95,(132,85,506,424))]
for j in range(3):
 canvas=Image.new('RGB',(1432,1770),bg)
 label(canvas,16,9,'凪 v194　｜　左端は原画、右３列は動画　　下段は髪の４色分類（暗い順に紺・青・緑・黄）',True)
 for row,(part,n,box) in enumerate(groups[j*4:j*4+4]):
  k=min(keys,key=lambda z:abs(z-n))
  for col,(idx,pair) in enumerate([(k,original[k])]+[(f,video[f]) for f in range(n-1,n+2)]):
   x=10+col*355;y=49+row*429
   label(canvas,x+4,y,part+('　原画 ' if not col else '　動画 ')+f'F{idx}  {idx/30:.3f}秒')
   for m,a in enumerate(pair):
    crop=a.crop(box);s=min(349/crop.width,191/crop.height)
    tile=crop.resize((round(crop.width*s),round(crop.height*s)),Image.Resampling.NEAREST if m else Image.Resampling.LANCZOS)
    canvas.paste(tile,(x+(349-tile.width)//2,y+34+m*193+(191-tile.height)//2))
 canvas.save(out/f'focus-{j+1}.jpg',quality=96)
proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1560x976','-r','5','-i','-','-vf','fps=30','-c:v','libx264','-threads','4','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'color-motion.mp4')],stdin=subprocess.PIPE)
for n in range(97):
 canvas=Image.new('RGB',(1560,976),bg)
 k=min(keys,key=lambda f:abs(f-n))
 for j,(f,pair) in enumerate([(k,original[k]),(n,video[n])]):
  label(canvas,12+j*776,9,('最寄りの原画' if not j else '凪 v194')+f'　F{f}　{f/30:.3f} 秒',True)
  for m,a in enumerate(pair):
   x=8+j*776+m*386
   canvas.paste(a.crop((130,78,510,442)),(x,56))
   canvas.paste(a.crop((130,444,510,678)),(x,424))
 for j in range(5):
  f=n-2+j
  if 0<=f<97:
   x=9+j*310
   label(canvas,x,675,('▼ ' if j==2 else '')+f'F{f}　{f/30:.3f}秒',j==2)
   canvas.paste(video[f][1].crop((166,108,472,352)),(x,714))
 label(canvas,421,12,'暗 → 紺・青・緑・黄 → 明')
 label(canvas,1195,12,'顔の左右往復　1/6 倍速')
 proc.stdin.write(canvas.tobytes())
proc.stdin.close()
assert proc.wait()==0
