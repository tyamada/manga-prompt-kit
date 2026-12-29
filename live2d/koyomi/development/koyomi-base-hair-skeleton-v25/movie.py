from check import *
from audit import baseline, raster
from PIL import ImageFont
import subprocess
def font(size,bold=False):
    return ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob('*角* W%d.ttc'%(6 if bold else 4)))),size)
out=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','30','-i','-','-an','-pix_fmt','yuv420p','-c:v','libx264','-crf','16','-movflags','+faststart','switch.mp4'],stdin=subprocess.PIPE)
template=Image.new('RGB',(1280,720),'#f5f6fc')
d=ImageDraw.Draw(template)
d.rectangle([0,0,1280,82],fill='#21253e')
d.text((34,41),'小坂こよみ   /   毛束の描画順と色の変化',font=font(29,True),anchor='lm',fill='white')
d.text((1240,41),'通常回転   × 0.125',font=font(20),anchor='rm',fill='#d5d9fb')
d.line([640,110,640,666],fill='#c7cbe3',width=2)
for x0,label,color in [(320,'v24 方式    /    再計算','#505c77'),(960,'v25    /    Cubism Core','#7141a1')]:
    d.text((x0,126),label,font=font(24,True),fill=color,anchor='mm')
num=font(22,True)
small=font(18)
start=np.cumsum([0]+sizes[:len(draw)],dtype='i')
rgba=np.array(colors,'f')
values[params.index('ParamHairMode')]=0
for i,old in enumerate(baseline(0)):
    match=[(k,t) for k,t in enumerate([113.25,164.75,257]) if -15<=i/4-t<15]
    if not match:continue
    k,t=match[0]
    values[params.index('ParamHairTurn')]=i/4
    call('UpdateModel',None,model)
    rgba[:,3]=alpha[:len(draw)]
    pts=np.concatenate([np.ctypeslib.as_array(positions[j],shape=(sizes[j],2)) for j in range(len(draw))])*np.array([512,-512],'f')+512
    state=(start,pts,rgba,np.argsort(orders[:len(draw)]).astype('i'))
    im=template.copy()
    for x0,obj in [(320,old),(960,state)]:
        im.paste(Image.fromarray(raster(*obj,w=512)),(x0-256,152))
    d=ImageDraw.Draw(im)
    d.text((42,685),f'{k+1} / 3     検出角度  {t:.2f}°',font=small,fill='#505c77',anchor='lm')
    d.text((1235,685),f'{i/4:.2f}°',font=num,fill='#482688',anchor='rm')
    d.line([370,685,995,685],fill='#d4d6e1',width=5)
    d.line([370,685,370+625*(i/4-t+15)/30,685],fill='#855ab9',width=5)
    d.line([682,674,682,696],fill='#383458',width=3)
    out.stdin.write(im.tobytes())
out.stdin.close()
assert out.wait()==0
