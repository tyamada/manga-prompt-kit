"""Original UV materials for Nagi's VRoid uniform. Run with Blender Python."""
from pathlib import Path
import zlib,struct
import numpy as np
root=Path(__file__).parent
def png(name,rgb,a):
    def chunk(t,b):
        return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    p=np.stack(np.broadcast_arrays(*rgb,255*a),axis=-1).clip(0,255).astype('uint8')
    h,w=p.shape[:2]
    raw=b''.join(b'\0'+row.tobytes() for row in p)
    (root/('nagi-'+name+'.png')).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
def g(x,w):return np.exp(-(x/w)**2)
def grid(w,h):
    y,x=np.mgrid[0:h,0:w].astype('f')
    return 512*(x+.5)/w,512*(y+.5)/w
x,y=grid(1024,512)
f=((x-2)/31.8+.032*np.sin(y*.014+x*.03))%1
k=9*np.cos(f*3.14)-13*g(f-.92,.085)+4*g(f-.1,.06)-7*g(y-125,38)-8*g(y-250,4)
belt= (y<134)
png('pleats',[np.where(belt,v+3*g(y-118,3)-7*g(y-132,2),c+k) for v,c in zip((32,31,46),(57,56,78))],1)
x,y=grid(512,512)
u=abs(x-256)
k=9*np.cos(y*.021)+6*np.cos(x*.057)-19*g(y-280-.52*u,19)+13*g(y-251-.52*u,22)-14*g(u-12,6)-14*g(y-492,15)
k=np.where((u<47)&(y<189),13*np.cos((x-250)*.05)-17*g(y-173,14)-15*g(y-22,14)+10*g(y-65,9),k)
k=np.where((u>125)&(y<296),-25*g(u-181,17)+11*g(u-210,15)-15*g(y-283,11),k)
png('bow',[32+.7*k,98+k,118+1.13*k],1)
x,y=grid(2048,2048)
u=abs(x-256)
sleeve=y<105.8
body=(u<158)&(y<268)&(y>=105.8)&~((u<18)&(y<120))&~((u<18)&(y<136-.92*u))
s=(u>71)&(y>=1.6)
s|=(u<=71)&(y>61)
mask=np.where(sleeve,s,body)
shade=5+7*g(u-68,21)+13*g(y-189+.11*u,7)*g(u-71,31)+11*g(y-258+.43*u,4)*g(u-52,25)
shade+=17*g(u-4,.6)+6*g(u-5,1.5)+17*g(y-135+.53*u,2)*g(u-14,15)
for v in (143,174,206,240):
    d=np.hypot(u,y-v)
    shade+=np.where(d<2.8,13+6*(y-v),0)+36*g(d-2.8,.42)-23*g(np.hypot(x-255,y-v+1),.87)
for v in (26,42,66,84,114,140):
    fold=248-u-v-.35*(y-51)
    shade+=g(u-130,47)*g(fold,3.7)*14
a=5+16*g(y-6,9)+11*g(y-99,9)+19*g(u-233,1.4)+7*(u>233)
for v,j in [(107,-.37),(129,.45),(159,-.49),(195,.55),(211,-.38),(223,.34)]:
    a+=g(u-v-j*(y-50),5)*g(y-(27 if j>0 else 74),24)*19
k=np.where(sleeve,a,shade)
png('blouse',[249-k,248-k,255-k*.68],mask.astype('f'))
x,y=grid(2048,2048)
d=abs(x-256)
mask=((d<134)&(y>=297)&(y<358))|((d<95)&(y>=358)&(y<404))|((d>=133.25)&(y>=388))
k=4*np.cos(x*.103)+2*np.sin(x*3.14)-8*g(y-394,1.2)+5*g(y-390,1)-6*g(y-488,14)
png('socks',[57+k,55+k,76+k],mask.astype('f'))
x,y=grid(1024,512)
u=(x%256)-128
v=y-130
r=np.hypot(u/56,v/66)
# The original iris atlas has mirrored halves and a separate glint layer.
k=65+66*np.tanh((v+8)/32)+32*g(v-36,17)-39*g(r-.94,.075)
k=np.where(np.hypot(u/14,(v+5)/24)<1,6,k)
k+=26*g(r-.64,.05)*g(v-42,18)
k=np.where(r>.87,k*(1-.8*np.clip((r-.87)/.06,0,1)),k)
png('iris',[k,k,k],np.clip(60*(1-r),0,1))
