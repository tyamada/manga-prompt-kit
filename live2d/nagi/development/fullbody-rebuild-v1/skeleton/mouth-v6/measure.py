from pathlib import Path
import csv,math,bpy,numpy as np,json,hashlib
D=Path(__file__).resolve().parent
A=D/'../../artwork/mouth-v6'
V=D/'../common-v6'
def read(p):return list(csv.DictReader(p.open(encoding='utf-8-sig')))
def write(p,rows):
 with p.open('w',encoding='utf-8-sig',newline='') as h:csv.writer(h,lineterminator='\n').writerows(rows)
v6=json.loads((V/'skeleton.json').read_text(encoding='utf8'))['poses'][0]
N=v6['nodes'];K=list(N);S=930/169;rest={k:np.array(r['cm'])*S for k,r in N.items()}
def image(path):
 im=bpy.data.images.load(str(path),check_existing=False);w,h=im.size;buf=np.empty(w*h*4,'f')
 im.pixels.foreach_get(buf);bpy.data.images.remove(im)
 rgb=buf.reshape(h,w,4)[::-1]
 return rgb[:,:,:3]*rgb[:,:,3:]+1-rgb[:,:,3:]
