from pathlib import Path
import sys,subprocess as sp,json,csv
import numpy as np
import cv2 as cv
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
rt=root/'runtime'
out=root/'preview/idle-audit'
out.mkdir(exist_ok=True)
work,cub,jdk=map(lambda x:Path(x).resolve(),sys.argv[1:])
work.mkdir(exist_ok=True)
dev=root.parents[1]
renderer=dev/'nagi-fullbody-new-art-v1/source/RenderComparison.java'
text=renderer.read_text('utf-8-sig').replace('H = 960','H = 1024')
(work/'RenderComparison.java').write_text(text,encoding='utf8')
lib=cub/'lib/Live2DCubismCore.jar'
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',lib,'-d',work,work/'RenderComparison.java'],check=True)
refs=json.loads(next(rt.glob('*.model3.json')).read_text('utf8'))['FileReferences']
curves=json.loads((rt/'motions/Breathing.motion3.json').read_text())['Curves']
samples=[0,33,66,99,132]
np.savetxt(work/'idle.csv',np.array([c['Segments'][1::3] for c in curves]).T[samples],delimiter=',')
cmd=[cub/'jre/bin/java.exe','-Djava.library.path='+str(cub/'dll64'),'-cp',str(work)+';'+str(lib),'RenderComparison',rt/refs['Moc'],','.join(str(rt/t) for t in refs['Textures']),work/'idle.csv',','.join(c['Id'] for c in curves)]
frames=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,1024,640,3)
assert np.array_equal(frames[0],frames[-1])
bg=(244,245,248)
art=Image.open(dev/'nagi-fullbody-new-art-v3/art/idle.png').convert('RGBA')
assert art.size==(640,1024)
a=np.array(Image.alpha_composite(Image.new('RGBA',art.size,bg+(255,)),art).convert('RGB'))
b=frames[0]
images=[a,b]
navy='#19263a'
mint='#81ead4'
def font(s):return ImageFont.truetype('meiryob.ttc',s)
def label(draw,x,y,t,size=19,c='white'):
    draw.text((x,y),t,font=font(size),anchor='lm',fill=c)
def edgepair(a,b):
    def edges(im):
        return cv.Canny(cv.GaussianBlur(cv.cvtColor(im,cv.COLOR_RGB2GRAY),(3,3),.6),35,90)>0
    l,r=edges(a),edges(b)
    im=np.full(a.shape,[24,34,49],np.uint8)
    im[l]=[255,160,93];im[r]=[85,222,233];im[l&r]=[255,255,255]
    return im
def board(name,title,box,scale,both=False):
    x,y,r,bottom=box
    width,height=int((r-x)*scale),int((bottom-y)*scale)
    n=2 if both else 3
    sheet=Image.new('RGB',(width*n+4*(n-1),height+104),navy)
    pen=ImageDraw.Draw(sheet)
    label(pen,16,25,title,21)
    labels=['全身原画 v3','フェーズ3 v1　新作','輪郭の重ね合わせ']
    for i,im in enumerate([*images,edgepair(a,b)][:n]):
        pos=i*(width+4)
        label(pen,pos+16,77,labels[i],19,mint if i==1 else 'white')
        piece=Image.fromarray(im[y:bottom,x:r]).resize((width,height),Image.Resampling.NEAREST if i==2 else Image.Resampling.LANCZOS)
        sheet.paste(piece,(pos,104))
    if not both:
        for i,(text,color) in enumerate([('原画','#ffa05d'),('新作','#55dee9'),('一致','white')]):
            label(pen,sheet.width-244+i*80,26,'● '+text,15,color)
    sheet.save(out/(name+'.png'))
board('full','瀬尾凪　待機姿　｜　同一座標・呼吸開始時',(140,0,500,1024),1)
board('face','顔と前髪　｜　輪郭・目・眉・鼻・口',(233,43,411,215),3)
board('upper','髪・襟・リボン・肩・袖　｜　胸元から腰まで',(177,190,463,445),2)
board('lower','手・スカート・脚・靴　｜　同じ高さで比較',(164,444,476,992),1.5)
board('eyes','目と眉　｜　顔にかかる前髪を含む',(260,113,382,178),6,True)
def stats(im,dy):
    r,g,bl=im.astype(float).transpose(2,0,1)
    yy,xx=np.indices(g.shape)
    fg=np.max(np.abs(im.astype(float)-bg),axis=2)>17
    skin=(r>175)&(r-g>16)&(r>bl+16)
    dark=(r<100)&(g<100)
    data={}
    def bounds(key,m):
        y,x=np.where(m)
        data[key]=[x.min(),x.max(),y.min(),y.max(),np.mean(x),np.mean(y)]
    bounds('body',fg)
    for y in [75,100,125,150,190,220,245,300,380,400,431,500,760,960]:
        bounds('outer_'+str(y),fg&(yy==y))
    for y in [175,180,185,190]:
        bounds('cheek_'+str(y),skin&(yy==y)&(xx>270)&(xx<370))
    bounds('ribbon',(g>r+14)&(bl>r+20)&(yy>225)&(yy<290))
    for side,x0,x1 in [('left',289,309),('right',335,353)]:
        bounds('iris_'+side,(bl-r>34)&(bl-g>26)&(xx>=x0)&(xx<x1)&(yy>=144+dy)&(yy<157+dy))
    bounds('nose',(r<209)&(yy>=161+dy)&(yy<=172+dy)&(xx>=317)&(xx<=326))
    bounds('mouth',(r<205)&(yy>176+dy)&(yy<186+dy)&(xx>=310)&(xx<=332))
    for side,x0,x1 in [('left',160,222),('right',418,480)]:
        bounds('hand_'+side,skin&(yy>=510)&(yy<615)&(xx>=x0)&(xx<x1))
    for y in [620,665]:
        bounds('leg_left_'+str(y),skin&(yy==y)&(xx<320))
        bounds('leg_right_'+str(y),skin&(yy==y)&(xx>=320))
    for side,x0,x1 in [('left',220,320),('right',320,420)]:
        bounds('shoe_'+side,fg&(yy==960)&(xx>=x0)&(xx<x1))
    wide=(dark[:,232:408].sum(1)>=8)[:,None]
    bounds('hem',dark&wide&(yy>=545)&(yy<=590)&(xx>=219)&(xx<=420))
    chin=dark&(yy>=194+dy)&(yy<=204+dy)&(xx>=311)&(xx<=331)
    bounds('chin',chin&(yy==np.where(chin)[0].max()))
    strand=dark&(yy>=143+dy)&(yy<=159+dy)&(xx>=307)&(xx<=327)
    bounds('fringe_end',strand&(yy==np.where(strand)[0].max()))
    return data
with (out/'landmarks.csv').open('w',newline='',encoding='utf8') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['source','region','x_min','x_max','y_min','y_max','mean_x','mean_y','span_x','span_y'])
    for index,im in zip(['art']+['frame_'+str(i) for i in samples],[a,*frames]):
        for k,(x0,x1,y0,y1,cx,cy) in stats(im,{'frame_33':-1,'frame_66':-3,'frame_99':-1}.get(index,0)).items():
            writer.writerow([index,k,x0,x1,y0,y1,round(cx,2),round(cy,2),x1-x0+1,y1-y0+1])

# Baseline is the original Phase 3 rig, retrieved only for comparison.
prev=work/'before'
prev.mkdir(exist_ok=True)
def baseline(f):
    return sp.check_output(['git','show','2a9921e1:./'+f],cwd=root)
for f in [refs['Moc'],*refs['Textures']]:
    (prev/f).write_bytes(baseline('runtime/'+f))
oldcmd=cmd.copy()
oldcmd[5]=prev/refs['Moc']
oldcmd[6]=','.join(str(prev/t) for t in refs['Textures'])
before=np.frombuffer(sp.check_output(oldcmd),np.uint8).reshape(-1,1024,640,3)
def three(name,rect,scale):
    l,t,r,bottom=rect
    width,height=int((r-l)*scale),int((bottom-t)*scale)
    sheet=Image.new('RGB',(width*3+8,height+62),navy)
    pen=ImageDraw.Draw(sheet)
    for i,(frame,caption) in enumerate(zip([a,before[0],b],['全身原画 v3','修正前','修正後'])):
        x=i*(width+4)
        label(pen,x+20,30,caption,23,mint if i==2 else 'white')
        sheet.paste(Image.fromarray(frame[t:bottom,l:r]).resize((width,height),Image.Resampling.LANCZOS),(x,62))
    sheet.save(out/(name+'.png'))
three('three-full',(152,18,488,1004),1.2)
three('three-face',(235,42,409,215),3)
three('three-uniform',(172,193,468,532),1.6)
def pick(im,dy):
    st=stats(im,dy)
    def width(k):return st[k][1]-st[k][0]+1
    return [st['body'][2],st['chin'][2],st['mouth'][5],st['body'][3],width('outer_125'),
        width('cheek_175'),width('cheek_180'),*st['iris_left'][4:],*st['iris_right'][4:],*st['nose'][4:],
        *st['fringe_end'][4:],width('ribbon'),st['ribbon'][3]-st['ribbon'][2]+1,
        st['hand_left'][3],st['hand_right'][3],st['hem'][3],
        st['leg_right_665'][0]-st['leg_left_665'][1]-1,st['shoe_right'][4]-st['shoe_left'][4]]
with (out/'changes.csv').open('w',encoding='utf8',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['frame','source','top','chin','mouth','floor','hair125','cheek175','cheek180','iris_l_x','iris_l_y','iris_r_x','iris_r_y','nose_x','nose_y','fringe_x','fringe_y','ribbon_w','ribbon_h','finger_l','finger_r','hem','knees_gap','shoe_spacing'])
    writer.writerow(['-','art',*np.round(pick(a,0),2)])
    for i,sample in enumerate(samples):
        dy=[0,-1,-3,-1,0][i]
        old,new=pick(before[i],dy),pick(frames[i],dy)
        assert old[:4]==new[:4],(sample,old[:4],new[:4])
        writer.writerow([sample,'before',*np.round(old,2)])
        writer.writerow([sample,'after',*np.round(new,2)])
