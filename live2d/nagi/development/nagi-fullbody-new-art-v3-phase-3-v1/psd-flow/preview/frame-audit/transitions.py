from scan import *
from PIL import Image,ImageDraw,ImageFont
old=out.parents[2]/'psd-detail/preview'
font=ImageFont.truetype('meiryo.ttc',15)
for name,starts0,box in [('fingers',[125,134],(90,288,240,453)),('nose',[485,490],(273,125,368,193))]:
 x,y,r,t=box
 scale=2 if name=='fingers' else 3
 W,H=(r-x)*scale,(t-y)*scale
 board=Image.new('RGB',((W+3)*5,(H+28)*4),'#202437')
 pen=ImageDraw.Draw(board)
 for j,root in enumerate((old,out.parent)):
    v=cv.VideoCapture(str(root/'psd.mp4'))
    for i in range(starts0[-1]+5):
        assert v.grab()
        for k,start in enumerate(starts0):
            if start<=i<start+5:
                a,b=(i-start)*(W+3),(2*k+j)*(H+28)
                pen.text((a+3,b+2),('今回' if j else '前版')+f'   F{i}    {i/30:.3f}秒',font=font,fill='#99fadc' if j else 'white')
                crop=v.retrieve()[1][80+y:80+t,x:r,::-1]
                board.paste(Image.fromarray(crop).resize((W,H),Image.Resampling.NEAREST),(a,b+27))
    v.release()
 board.save(out/(name+'.png'))
