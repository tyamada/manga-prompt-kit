from model import *
import runpy,cv2,sys
d=runpy.run_path('all-hair.py')
frame=d['frame'];state=frame.__globals__
state['cropping']=True
def raw(rows,i,m,p):
    x=[[sheet(r)] for r in rows]
    for j,b in p[i]:x[j].append(sheet(b))
    for j,b in enumerate(sockets(rows,m)):x[j].append(sheet(b))
    return [np.concatenate(z) for z in x],None
pic=d['template'](0)
report=[['mode','angle','scale','method','pixels_over_12','largest_component','peak_rgb','dark_over_12']]
def compare(mode,i,m,g,scale,x0=448,y0=373):
    state['screen']=lambda r: (d_screen(r)-[2*x0,2*y0,0])*scale+[896,746,0]
    imgs=[]
    for label,fn in [('reference',raw),('v21',bundles),('v22',painted)]:
        state['painted']=fn
        canvas,_=frame(0,i,pic,m[i],g[i],q[i],h[i,9])
        x=canvas[173:919,44:940];imgs.append(x)
        if label=='reference':continue
        delta=imgs[0].astype(int)-x
        diff=np.max(abs(delta),2)
        mask=(diff>12).astype(np.uint8)
        n,_,st,_=cv2.connectedComponentsWithStats(mask,8)
        size=st[1:,4].max() if n>1 else 0
        report.append([mode,yaw[i],scale,label,mask.sum(),size,diff.max(),(delta.max(2)>12).sum()])
    return imgs
d_screen=state['screen']
for mode,g in [('normal',np.zeros(N)),('lift',((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4),('full',np.ones(N))]:
    q,L,h,p,m=model(g)
    state.update(q=q,h=h,patch=p)
    for i in range(0,N,20):
        imgs=compare(mode,i,m,g,1)
        if i==260:
            diff=np.max(abs(imgs[0].astype(int)-imgs[1]),2)
            y,x=np.unravel_index(diff.argmax(),diff.shape)
            print(mode,i,x,y,report[-2:],flush=True)
            def save(images,label):
                cv2.imwrite('seam-'+mode+label+'.png',np.hstack(images)[:,:,::-1])
            save([cv2.resize(v[y-80:y+80,x-80:x+80],(480,480),interpolation=cv2.INTER_NEAREST) for v in imgs],'-pixels')
            for factor in [2,4,8]:
                crops=compare(mode,i,m,g,factor,x,y)
                save([img[133:613,208:688] for img in crops],'-'+str(factor)+'x')
    write('visibility.csv',report)
    print(mode,np.array([v[4:] for v in report[1:] if v[3]=='v22']).max(0),flush=True)
