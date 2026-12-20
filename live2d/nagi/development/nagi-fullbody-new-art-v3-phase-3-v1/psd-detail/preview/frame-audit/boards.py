from scan import *
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('meiryo.ttc',16)
cache={}
def frame(i):
 n=i//9
 if n not in cache:
    if len(cache)>4:cache.clear()
    cache[n]=cv.imread(str(out/('video-%02d.webp'%n)))
 y,x=divmod(i%9,3)
 return cache[n][y*1024:(y+1)*1024,x*640:(x+1)*640]
def sheet(name,groups,size,z,labels):
 width,height=size
 dest=Image.new('RGB',((width*z+4)*len(labels),len(groups)*(height*z+38)),'#202437')
 draw=ImageDraw.Draw(dest)
 for row,group in enumerate(groups):
    for col,(f,im,x,y) in enumerate(group):
        u=col*(width*z+4);v=row*(height*z+38)
        crop=im[y:y+height,x:x+width]
        dest.paste(Image.fromarray(crop[:,:,::-1]).resize((width*z,height*z),Image.Resampling.NEAREST),(u,v+35))
        draw.text((u+6,v+6),f'{labels[col]} F{f}  {f/30:.3f}s',fill='white',font=font)
 dest.save(out/name,quality=96,subsampling=0)
def pair(i,x,y):
 return [(i,norm(refs[i][0][1],phase(i)),x,y),(i,frame(i),x,y),(i,core(i),x,y)]
sheet('head.png',[pair(i,239,71) for i in [421,445,468]],(165,154),3,['原画','動画','圧縮前'])
sheet('arms.png',[pair(i,106,186) for i in [47,61,67]],(205,273),2,['原画','動画','圧縮前'])
sheet('poses.jpg',[pair(i,5,32)[:2] for i in [47,141,235,355]],(490,572),1,['原画','動画'])
sheet('fragments.png',[[(j,frame(j),x,y) for j in [i-1,i,i+1]]for i,x,y in [(47,385,256),(323,122,254),(356,418,259),(445,373,265)]],(116,173),2,['前','注目','次'])
sheet('mouth.png',[pair(i,277,128) for i in [518,535,551] if i in refs],(90,74),4,['原画','動画','圧縮前'])
sheet('switches.jpg',[[(j,frame(j),194,32) for j in [i-1,i,i+1]] for i in sorted(starts+ends[:-1])],(259,252),1,['前','境界','次'])
sheet('hands.jpg',[[(j,frame(j),x,y) for j in [i-1,i,i+1]]for i,x,y in [(51,43,327),(74,0,263),(118,68,397),(165,64,359)]],(185,180),2,['前','切替','次'])
def delta(n,i):
 return float(np.linalg.norm(pos[n][i,:2]-pos[n][i-1,:2])) if i else 0.
def check(i):
    img=core(i)
    x,y=np.rint(pos['Hair_Crown'][i,:2]).astype(int)
    # Narrow warm lines in the dark fringe above the brow; indicator only.
    b,g,r=img[y+7:y+32,x-32:x+33].astype(int).transpose(2,0,1)
    hot=((r-b>0)&(r>80)&(r<185)&(r>cv.erode(r.astype('float32'),np.ones((3,3),np.uint8))+22))
    l,t=np.rint(pos['Lip_Top'][i,:2]).astype(int)
    red=img[t+9:t+34,l-25:l+26,2].astype(int)
    # Count columns with separate dark strokes and at least one skin pixel between them.
    pairs=0
    for c in red.T:
        d=np.flatnonzero(c<143)
        if len(d)>1 and np.any((np.diff(d)>=2)&(np.diff(d)<=10)):pairs+=1
    return [int(hot.sum()),pairs]
rows=[]
for i in range(567):
 rows.append([i,'%.3f'%(i/30),*[round(delta(n,i),3) for n in ['Face','Nose','Shirt','Shoulder_L','Cuff_L']],*check(i)])
write('focus.csv',[['F','秒','顔移動px','鼻移動px','シャツ移動px','左肩移動px','左袖口移動px','前髪内暖色点','顎下二線候補列'],*rows])
fr=list(csv.reader((out/'frames.csv').open(encoding='utf-8-sig')))[1:]
table=[]
for i in sorted(starts+ends):
 ix=list(range(i-1,min(i+3,567)))
 table.append([i,'%.3f'%(i/30),'開始' if i in starts else '終了',*[max(rows[j][k] for j in ix) for k in range(2,7)],max(int(fr[j][8]) for j in ix)])
write('switches.csv',[['F','秒','境界','顔最大px','鼻最大px','シャツ最大px','左肩最大px','左袖口最大px','足元差の最大画素数'],*table])
print(table)
for i,j in zip(starts,ends):
 print(i,[(max(rows[i:j+1],key=lambda r:r[k])[0],max(r[k] for r in rows[i:j+1]))for k in [-2,-1]])
