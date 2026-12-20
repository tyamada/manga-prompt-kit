from scan import *
def hands(im):
 b,g,r=im.astype(int).transpose(2,0,1)
 skin=np.uint8((r-g>15)&(r-b>20)&(r>150));skin[:110]=0;skin[575:]=0;skin[110:337,235:405]=0
 _,_,st,c=cv.connectedComponentsWithStats(skin)
 return ' / '.join(f'{x:.1f} {y:.1f}' for x,y in sorted([(x,y) for (x,y),v in zip(c[1:],st[1:]) if v[4]>300]))
cap=cv.VideoCapture(str(out.parent/'psd.mp4'))
rows=[]
for i in range(356):
 assert cap.grab()
 if i not in (28,47,67,141,235,355):continue
 video=cap.retrieve()[1][80:,:640]
 for name,p in refs[i]:rows.append([i,name,hands(norm(p,phase(i))),hands(video),hands(core(i))])
write('hands.csv',[['F','原画','原画の肌領域中心','動画の肌領域中心','Coreの肌領域中心'],*rows])
ids,names=json.loads((w/'names.json').read_text())
maps=np.load(w/'mesh.npy')
lines=[]
for i in (0,421,468):
 img=core(i)
 for x in range(306,340):
    for y in range(192,206):
        if img[y,x,2]<150:lines.append([i,x,y,img[y,x,2],names.get(str(maps[ids.index(i),y,x]),'mix')])
write('chin.csv',[['F','x','y','R','layer'],*lines])
rows=[]
for n in ['Sleeve_L','Sleeve_R','Forearm_L','Forearm_R','Skirt_00','Skirt_08']:
 im=cv.imread(str(out.parents[2]/'original/parts-v3/png'/(n+'.png')),-1)
 for s in cv.connectedComponentsWithStats(np.uint8(im[:,:,3]>64),8)[2][1:]:rows.append([n,*s])
write('islands.csv',[['layer','local_x','local_y','width','height','area'],*rows])
