from check import *
from preview import read
from PIL import ImageFont
out=Image.new('RGB',(1200,850),'#f5f6fc')
pen=ImageDraw.Draw(out)
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',23)
rows=[]
def seam(im,base,i):
    # Probe both sides of each internal boundary, excluding the outer edges.
    pixels=np.asarray(im)
    worst=0
    for n in names[13:]:
        band=base[n+'Band0'][1][i,1:].reshape(17,3,2)[-1]
        rgb=list(bytes.fromhex(palette[n][1:]))
        for a,b in zip(band,band[1:]):
            length=norm(a-b)
            if length<10:continue
            t=np.arange(3,length-3,.5)
            p=a+(b-a)*t[:,None]/length
            perp=(b-a)[::-1]*[-2,2]/length
            def hits(x):
                u,v=np.rint(x).astype(int).T
                return (pixels[v,u]==rgb).all(1)
            changes=hits(p+perp)^hits(p-perp)
            ends=np.where(~np.r_[False,changes,False])[0]
            worst=max(worst,(np.diff(ends).max()-1)/4)
    return worst
for s in range(3):
    base=read(D/'base',s)
    values[params.index('ParamHairMode')]=s
    for a0 in [125,130,135,140,145,180,215,220,225,230,235]:
        i=a0*2
        values[params.index('ParamHairTurn')]=a0
        call('UpdateModel',None,model)
        im=Image.new('RGB',(1024,1024),'#f5f6fc')
        d=ImageDraw.Draw(im)
        for n,(col,m1) in sorted(base.items(),key=lambda t:t[1][1][i,0]):
            v1=m1[i,1:].reshape(-1,3,2)
            for a1,b1 in zip(v1,v1[1:]):
                for j in range(2):
                    d.polygon(list(map(tuple,[a1[j],a1[j+1],b1[j]])),col)
                    d.polygon(list(map(tuple,[b1[j],a1[j+1],b1[j+1]])),col)
        new=render()
        rows.append([s,a0,seam(im,base,i),seam(new,base,i)])
        if s==0 and a0 in [135,180,225]:
            x=(a0-135)//45*400
            for y,pic in enumerate([im,new]):
                out.paste(pic.crop((132,28,892,788)).resize((400,400),Image.Resampling.LANCZOS),(x,y*425+25))
                pen.text((x+128,2+y*425),f'v{23+2*y}   /   {a0}°',fill='#273557',font=font)
out.save('rear.png')
with open('rear.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['mode','angle','before_px','after_px'])
    writer.writerows(rows)
print(rows)
