from scan import *
from PIL import Image,ImageDraw,ImageFont
prior=out.parents[2]/'psd-motion/preview/frame-audit'
def read(root,f):
 return list(csv.reader((root/f).open(encoding='utf-8-sig')))[1:]
r0,r1=[read(p,'references.csv')for p in (prior,out)]
f0,f1=[read(p,'frames.csv')for p in (prior,out)]
g0,g1=[read(p,'focus.csv')for p in (prior,out)]
assert len(r0)==len(r1)==967 and len(f0)==len(f1)==567
assert [r[:-1]for r in r0]==[r[:-1]for r in r1]
def diff(rs):
 v=collections.defaultdict(list)
 for row in rs:v[int(row[0])].append(float(row[-1]))
 return np.array([np.mean(v[i])for i in range(567)])
a,b=diff(r0),diff(r1)
write('change.csv',[['F','秒','動作','旧RGB差','新RGB差','新－旧','旧独立片','新独立片','旧顎下候補','新顎下候補','旧前髪候補','新前髪候補']]+[[i,*f1[i][1:3],*np.round([a[i],b[i],b[i]-a[i]],4),f0[i][10],f1[i][10],g0[i][-1],g1[i][-1],g0[i][-2],g1[i][-2]]for i in range(567)])
for n,l,h in zip(jp,starts,ends):
 ix=slice(l,h+1)
 print(n,round(a[ix].mean(),3),round(b[ix].mean(),3),sum(b[ix]<a[ix]),'/',h-l+1,'max new',l+np.argmax(b[ix]))
for f,g in [(f0,g0),(f1,g1)]:
 print('frag max / frames >=40',max(int(row[10])for row in f),sum(int(row[10])>=40 for row in f))
 print('jaw,hair,step',[(i,g[i][-1],g[i][-2],g[i][6])for i in [28,47,67,141,235,323,421,445,458,468]])
 print('speed peak',max(float(row[6])for row in g))
print('ref counts',len(set(v[5]for v in r1)))
def panel(name,ids,box,scale):
 x,y,x1,y1=box
 w,h=(x1-x)*scale,(y1-y)*scale
 sheet=Image.new('RGB',((w+3)*3,(h+36)*len(ids)),'#202437')
 pen=ImageDraw.Draw(sheet)
 for row,i in enumerate(ids):
    ims=[norm(refs[i][0][1],phase(i))]
    for root in (prior,out):
        yy,xx=divmod(i%9,3)
        img=cv.imread(str(root/('video-%02d.webp'%(i//9))))
        ims.append(img[yy*1024:(yy+1)*1024,xx*640:(xx+1)*640])
    for col,(label,img) in enumerate(zip(['原画','修正前','修正後'],ims)):
        offset=(col*(w+3),row*(h+36))
        pen.text((offset[0]+5,offset[1]+5),f'{label}   F{i}   {i/30:.3f}s',fill='#a4efdf' if col==2 else 'white',font=ImageFont.truetype('meiryo.ttc',16))
        sheet.paste(Image.fromarray(img[y:y1,x:x1,::-1]).resize((w,h),Image.Resampling.NEAREST),(offset[0],offset[1]+34))
 sheet.save(out/name)
panel('face-change.png',[421,445,468,535],(243,69,401,216),2)
panel('pose-change.png',[47,141,235,355],(0,25,511,604),1)
panel('sleeve-change.png',[47,67],(95,129,299,435),2)
panel('rim-change.png',[47,355],(366,230,512,445),2)
