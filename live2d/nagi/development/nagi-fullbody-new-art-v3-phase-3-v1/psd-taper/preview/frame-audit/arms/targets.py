from pathlib import Path
import cv2 as cv,numpy as np,sys
d=Path(__file__).resolve().parent
sys.path.insert(0,str(d.parents[4]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,phase,art
def norm(p,i):
 if p.parent.name=='art' and p.parent.parent.name=='nagi-fullbody-new-art-v3':
    im=cv.imread(str(p),-1).astype(float)
    return np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 return cv.warpAffine(art(p,phase(i)),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
caps=[cv.VideoCapture(str(p/'preview/psd.mp4')) for p in [d.parents[3]/'psd-sleeve-depth',d.parents[2]]]
from PIL import Image,ImageDraw,ImageFont
out=[]
for i in range(325):
 for cap in caps:assert cap.grab()
 if i not in (36,39,46,47,61,130,225,304,324):continue
 ref=norm(refs[i][0][1],i)
 pics=[ref]+[cap.retrieve()[1][80:,:640]for cap in caps]
 x,y={46:(201,347),47:(201,347),36:(197,383),39:(201,359),61:(215,309),130:(208,351),225:(382,452),304:(391,307),324:(391,307)}[i]
 tiles=[]
 for tag,pic in zip(['原画','前版','今回'],pics):
    tile=Image.new('RGB',(320,343),'#21283d')
    tile.paste(Image.fromarray(pic[y-77:y+77,x-80:x+80,::-1]).resize((320,308),Image.Resampling.LANCZOS),(0,35))
    start=15 if i<97 else 105 if i<190 else 198 if i<279 else 287
    ImageDraw.Draw(tile).text((8,5),f'{tag}　F{i}　{(i-start)/30:.3f}秒',font=ImageFont.truetype('meiryo.ttc',17),fill='white')
    tiles.append(np.asarray(tile)[:,:,::-1])
 out.append(np.hstack(tiles))
assert cv.imwrite(str(d/'targets.png'),np.vstack(out))
