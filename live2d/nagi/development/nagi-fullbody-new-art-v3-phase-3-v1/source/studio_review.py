from pathlib import Path
import numpy as np,cv2 as cv,csv,sys,subprocess,json
from PIL import Image,ImageDraw,ImageFont
src=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]/'preview'/'studio'
out.mkdir(exist_ok=True)
start=355
v=cv.VideoCapture(str(src))
poses=[(0,0,0),(0,7,0),(0,-7,0),(0,0,0),(0,0,7),(0,0,-7),(0,0,0),(-12,7,7),(12,-7,-7),(0,0,0)]
# Screen-space landmarks measured on the reference image, left and right as seen by viewer.
points={'eye_l':(265,420),'eye_r':(453,420),'brow_l':(266,377),'brow_r':(413,377),
        'mouth':(360,562),'ear_l':(138,446),'ear_r':(567,446),'chin':(357,637)}
xy=np.float32(list(points.values())).reshape(-1,1,2)
v.set(cv.CAP_PROP_POS_FRAMES,start+14)
ref=cv.cvtColor(v.read()[1],cv.COLOR_BGR2GRAY)
v.set(cv.CAP_PROP_POS_FRAMES,start)
def track(frame):
    grey=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
    nxt,status,err=cv.calcOpticalFlowPyrLK(ref,grey,xy,None,winSize=(45,35),maxLevel=3)
    # Narrow band for the lower brow stroke to avoid the eye and upper line.
    brow,_,_=cv.calcOpticalFlowPyrLK(ref,grey,xy[2:4],None,winSize=(31,17),maxLevel=3)
    nxt[2:4]=brow
    return (nxt-xy).reshape(-1,2)
font=ImageFont.truetype('meiryob.ttc',20)
small=ImageFont.truetype('meiryo.ttc',15)
sheet=Image.new('RGB',(3*420,3*430),'#17243a')
draw=ImageDraw.Draw(sheet)
rows=[];holds=[]
ff=sys.argv[2]
enc=subprocess.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-s','688x912','-pix_fmt','rgb24','-r','30','-i','-','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(out/'vts-yz.mp4')],stdin=subprocess.PIPE)
for i in range(450):
    ok,b=v.read()
    assert ok and b.shape==(820,688,3)
    k,t=divmod(i,45)
    x,y,z=poses[k]
    title=f'X {x:+}    Y {y:+}    Z {z:+}'
    if k in (0,1,2,3,4,5,6,9) and t<29:
        delta=track(b)
        rows.append([i,k,x,y,z,*np.round(delta.flatten(),2)])
    frame=Image.fromarray(cv.cvtColor(b,cv.COLOR_BGR2RGB))
    if t==14 and k<9:
        left,top=k%3*420,k//3*430
        draw.text((left+210,top+22),title,anchor='mm',font=font,fill='white')
        sheet.paste(frame.crop((44,120,644,670)).resize((416,381),Image.Resampling.LANCZOS),(left+2,top+44))
    board=Image.new('RGB',(688,912),'#17243a')
    board.paste(frame,(0,50))
    pen=ImageDraw.Draw(board)
    pen.text((18,24),'VTube Studio   /   フェーズ3 v1',anchor='lm',font=font,fill='#88e8ce')
    pen.text((670,24),title if t<30 or k==9 else '移動中',anchor='rm',font=font,fill='white')
    pen.text((344,890),'瀬尾凪   /   こまいろ日和・校内くらし試作部   /   CC BY 4.0',anchor='mm',font=small,fill='white')
    enc.stdin.write(board.tobytes())
enc.stdin.close()
assert enc.wait()==0
subprocess.run([ff,'-v','error','-xerror','-i',str(out/'vts-yz.mp4'),'-f','null','-'],check=True)
sheet.save(out/'poses.jpg',quality=96,subsampling=0)
header=['frame','pose','X','Y','Z']+[f'{p}_{axis}' for p in points for axis in ('dx','dy')]
for k in [0,1,2,3,4,5,6,9]:
    mid=np.median([r for r in rows if r[1]==k and 6<=r[0]%45<=23],axis=0)
    holds.append([int(mid[1]),*map(int,mid[2:5]),*mid[5:].round(2)])
    print(' '.join(map(str,holds[-1])))
for f,h,rr in [('samples',header,rows),('holds',header[1:],holds)]:
    with (out/(f+'.csv')).open('w',newline='') as fp:
        csv.writer(fp,lineterminator='\n').writerows([h,*rr])
