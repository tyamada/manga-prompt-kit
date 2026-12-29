"""Render the authored v22 scene without culling any of the 21 locks."""
from model import *
from PIL import Image,ImageFont,ImageDraw,ImageColor
from functools import lru_cache
import cv2,sys
cv2.setNumThreads(2)
out=home/'all-hair-v22.mp4'
path=tmp.name+'/draw.so'
subprocess.run(['c++','-std=c++17','-O3','-shared','-fPIC','all-hair.cpp','-o',path],check=True)
draw=ct.CDLL(path).draw
draw.restype=None
q,l,h,patch,_=model(np.zeros(N))
colors=np.array([ImageColor.getrgb(palette[n]) for n in names]+[(227,231,241),(202,213,228),(115,68,134)],np.uint8)
ink='#202a45';muted='#53627e';accent='#6145b3'
@lru_cache(None)
def font(s,bold=True):
    return ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob('*角* W%d.ttc'%(6 if bold else 4)))),s)
def label(d,x,y,text,s,c=ink,bold=True,anchor='lm'):
    d.text((x,y),text,font=font(s,bold),fill=c,anchor=anchor)
def template(stage):
    pic=Image.new('RGB',(1920,1080),'#f5f6fc');d=ImageDraw.Draw(pic)
    label(d,56,54,'小坂こよみ',40)
    label(d,298,55,'ヘアー骨格 v22',30,muted)
    d.rounded_rectangle((570,30,710,78),24,fill='#e5dff8')
    label(d,640,55,'全 21 束',23,accent,anchor='mm')
    label(d,808,55,['01　通常回転','02　肩の上げ下げと前後傾','03　原画の8方向'][stage],29,accent)
    for x,title,sub in [(38,'立体表示','手前の面を表示'),(974,'透過表示','全毛束と物理骨格')]:
        d.rounded_rectangle((x,103,x+908,929),25,fill='white',outline='#dfe4f1',width=2)
        label(d,x+30,144,title,27)
        label(d,x+875,144,sub,21,muted,False,'rm')
    x=55
    for group,numbers in [('前髪',range(5)),('短い横髪',range(5,9)),('長い横髪',range(9,13)),('後ろ髪',range(13,21))]:
        label(d,x,969,group,20,muted)
        for a in numbers:
            d.rounded_rectangle((x,992,x+17,1016),5,fill=palette[names[a]])
            label(d,x+24,1006,names[a],20)
            x+=89 if a in range(5,13) else 77
        x+=44
    label(d,55,1052,'K O Y O M I    /    H A I R    2 2',16,muted)
    label(d,1860,1052,'色は毛束の識別用です。頭皮・肩・襟の形状と奥行きは推定です。',18,muted,False,'rm')
    return np.array(pic)
W,H=896,746
S=2
def screen(r):
    return (r*[1.49,-1.49,1.49]+[W/2,334,0])*S
def line(im,v,c,thick,closed=False):
    cv2.polylines(im,[np.rint(v[:,:2]).astype('i')],closed,c,thick,cv2.LINE_AA)
def frame(stage,i,base,m,g,axes,lr):
    source=h[i].copy();source[9]=lr
    rows=source
    rows[9]=lr;rows[13,0]=source[13,0]
    groups=[[screen(r@m.T)] for r in rows]
    for n,r in enumerate(sockets(rows,m)):groups[n].append(screen(r@m.T))
    for n,r in panels(rows,i,m,patch):groups[n].append(screen(r@m.T))
    skin=screen(V@m.T)
    coat=screen(body(48*g))
    cover=cap_mask()
    pieces=[skin[F[~cover]],skin[F[cover]],coat];ids=[21,23,22]
    axis=screen(axes@m.T)
    primary,_=painted(rows,i,m,patch)
    for n,group in enumerate(groups):
        pieces.append(screen(primary[n]@m.T));ids.append(n)
    pts=np.ascontiguousarray(np.concatenate(pieces))
    tags=np.repeat(np.array(ids,np.int32),list(map(len,pieces)))
    assert len(groups)==21 and np.isfinite(pts).all()
    hull=np.concatenate([pts.reshape(-1,3),axis.reshape(-1,3)])
    margin=min(hull[:,0].min(),hull[:,1].min(),W*S-hull[:,0].max(),H*S-hull[:,1].max())/S
    if not globals().get("cropping",False):assert margin>1,(stage,i,margin)
    left=np.full((H*S,W*S,3),255,np.uint8);right=left.copy()
    grid=(213,219,233)
    rings=skin[1:-1].reshape(60,48,3)
    for v in rings[::4]:line(right,v,grid,2,True)
    for v in rings[:,::4].transpose(1,0,2):line(right,v,grid,2)
    for v in coat.reshape(3,14,32,2,3,3):
        for strip in v[::2]:line(right,strip[:,0,0],grid,2,True)
        for col in v[:,::4,0,0].transpose(1,0,2):line(right,col,grid,2)
    draw(ptr(pts),ptr(tags),len(tags),ptr(colors),ptr(left),ptr(right),W*S,H*S)
    for a,group in enumerate(groups):
        dark=tuple(int(k*.67) for k in colors[a])
        for r in group:line(right,np.concatenate((r[:,0],r[::-1,2])),dark,2,True)
    for a,v in enumerate(axis):
        col=tuple(map(int,colors[a]))
        line(right,v,(45,43,78),7);line(right,v,col,4)
        for pt in np.rint(v[:,:2]).astype('i'):
            cv2.circle(right,tuple(pt),6,(44,47,73),-1,cv2.LINE_AA)
            cv2.circle(right,tuple(pt),4,col,-1,cv2.LINE_AA)
    canvas=base.copy()
    for x,im in [(44,left),(980,right)]:
        canvas[173:173+H,x:x+W]=cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA)
    tag=Image.fromarray(canvas[:100,1310:].copy());d=ImageDraw.Draw(tag)
    label(d,18,54,'回転',22,muted)
    label(d,245,54,f'{i/4:.1f}°',32,ink,True,'rm')
    label(d,295,54,'肩上げ',22,muted)
    label(d,548,54,f'{g*100:.0f}%',32,ink,True,'rm')
    canvas[:100,1310:]=np.asarray(tag)
    return canvas,margin
def main():
    global q,h,patch
    preview='preview' in sys.argv
    if not preview:
        enc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','60','-i','-','-an','-vcodec','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    log=[['video_frame','stage','model_frame','yaw','lift','pitch','locks','extra_strips','min_margin']]
    for stage in range(3):
        base=template(stage)
        g=((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4 if stage==1 else np.zeros(N)
        angles=rot(yaw,g*pitch)
        q,l,h,patch,angles=model(g)
        ax,lr=q[:,9],h[:,9]
        for i in ([0,360,720,1080] if preview else range(0,N,180 if stage==2 else 2)):
            axes=q[i].copy();axes[9]=ax[i]
            im,margin=frame(stage,i,base,angles[i],g[i],axes,lr[i])
            if preview:
                cv2.imwrite(sys.argv[2]+f'/{stage}-{i}.jpg',cv2.resize(im,(960,540))[:,:,::-1])
                continue
            for _ in range(90 if stage==2 else 1):
                enc.stdin.write(memoryview(im))
                log.append([len(log)-1,stage+1,i,i/4,g[i],pitch[i]*g[i],21,sum(abs((i-k*180+720)%1440-720)<180 for k,_,_ in extras),round(margin,3)])
            if i%360==0:print(stage,i,flush=True)
    if not preview:
        enc.stdin.close()
        assert enc.wait()==0 and len(log)==2161
        write('all-hair-frames.csv',log)
if __name__=='__main__':main()
