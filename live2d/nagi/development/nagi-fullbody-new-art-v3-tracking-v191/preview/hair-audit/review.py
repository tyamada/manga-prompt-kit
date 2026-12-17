from hair import *
from PIL import Image,ImageDraw,ImageFont
import subprocess
large=ImageFont.truetype('meiryob.ttc',26);small=ImageFont.truetype('meiryo.ttc',21)
ink='#172638';text='#eef4ff';mint='#76e9d5'
def overlay(a,b,one,two):
 result=(b*.56+np.array([25,17,13])).astype('uint8')
 m=shape(one).astype(bool);n=shape(two).astype(bool)
 result[m]=(208,232,34);result[n]=(47,144,255);result[m&n]=(250,250,255)
 return result
def triplet(n,j,k):
 r=refs[j][k];a=r['im'];b=frames[n]
 return (a,b,overlay(a,b,art[j][k],v[n]))
def board(n,j,k):
 canvas=Image.new('RGB',(1536,830),ink)
 pen=ImageDraw.Draw(canvas)
 pen.text((24,20),f'瀬尾 凪　/　髪の輪郭　　F{n:02}　 {n/30:.3f} 秒',font=large,fill=text)
 pen.text((1506,24),'水色  原画　／　橙  v191　／　白  一致部',font=small,fill=mint,anchor='rt')
 for i,im in enumerate(triplet(n,j,k)):
  canvas.paste(Image.fromarray(im[64:744,64:576,::-1]),(512*i,121))
  pen.text((512*i+24,75),[f'原画 F{j}   '+refs[j][k]['label'],'v191    単体','髪色の境界'][i],fill=mint if i==1 else text,font=large)
 return canvas
def sheet(name,nums,box,w):
 x,y,dx,dy=box
 h=round(w*dy/dx)
 page=Image.new('RGB',(3*w,len(nums)*(h+45)),ink)
 d=ImageDraw.Draw(page)
 for i,n in enumerate(nums):
  for j,im in enumerate(triplet(n,n,0)):
   tile=cv.resize(im[y:y+dy,x:x+dx],(w,h),interpolation=cv.INTER_CUBIC)
   page.paste(Image.fromarray(tile[:,:,::-1]),(j*w,i*(h+45)+45))
   d.text((j*w+12,i*(h+45)+7),[f'原画 F{n}    {n/30:.3f} 秒','v191','輪郭比較'][j],font=small,fill=mint if j==1 else text)
 page.save(out/name,quality=96,subsampling=0)
sheet('head.jpg',[0,17,23,50,64,72,83,94],(142,78,360,276),465)
sheet('rear.jpg',[9,35,56,59,67,72,80,88],(130,264,385,195),480)
sheet('locks.jpg',[0,23,26,72,75,78,94],(184,365,285,317),398)
sheet('summary.jpg',[23,50,72,88],(139,87,368,589),351)
# Show below the waist only where a full-height drawing is available.
raw=np.memmap(Path(sys.argv[1])/'compare/turn-v191.rgb','uint8','r',shape=(97,960,640,3))
page=Image.new('RGB',(1024,4*348),ink);d=ImageDraw.Draw(page)
for i,n in enumerate([0,17,64,96]):
 r=refs[n][-1];src=cv.imread(str(mid/r['file']),-1)
 if src.shape[2]==4:src=((src[:,:,:3].astype(float)*src[:,:,3:]+244*(255.-src[:,:,3:]))/255).astype('uint8')
 x,y,w,h=r['geo'];sc=h/src.shape[0]
 a=cv.warpAffine(src,np.array([[sc,0,x],[0,sc,y-556]]),(640,300),borderValue=(244,244,244))
 b=cv.resize(raw[n,278:428,160:480,::-1],(640,300),interpolation=cv.INTER_LANCZOS4)
 for j,im in enumerate([a,b]):
  page.paste(Image.fromarray(im[:,64:576,::-1]),(512*j,348*i+44))
  d.text((512*j+12,348*i+8),[f'原画 F{n}　'+r['label'],'v191    圧縮前'][j],font=small,fill=text)
page.save(out/'lower.jpg',quality=96)
with subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1536x830','-r','5','-i','-','-vf','fps=30','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'review.mp4')],stdin=subprocess.PIPE) as p:
 for n in range(97):
  j=min(keys,key=lambda x:abs(n-x))
  p.stdin.write(board(n,j,0).tobytes())
assert p.returncode==0
cap=cv.VideoCapture(str(out/'review.mp4'))
assert sum(cap.read()[0] for _ in range(583))==582
