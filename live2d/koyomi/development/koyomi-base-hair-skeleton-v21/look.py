from model import *
import runpy,cv2
d=runpy.run_path('all-hair.py')
frame=d['frame'];state=frame.__globals__
def raw(rows,i,m,p):
    x=[[sheet(r)] for r in rows]
    for j,b in p[i]:x[j].append(sheet(b))
    for j,b in enumerate(sockets(rows,m)):x[j].append(sheet(b))
    return [np.concatenate(z) for z in x],None
pic=d['template'](0)
report=[['mode','angle','width','pixels_over_12','largest_component','peak_rgb','light_leak']]
for mode,g in [('normal',np.zeros(N)),('lift',((1-np.cos(4*np.pi*np.arange(N)/N))/2)**1.4),('full',np.ones(N))]:
    q,L,h,p,m=model(g)
    state.update(q=q,h=h,patch=p)
    worst=-1
    for i in range(0,N,20):
        imgs=[]
        for width in [0,.009,.00012]:
            lib.setWidth(ct.c_double(width));state['bundles']=bundles if width else raw
            canvas,_=frame(0,i,pic,m[i],g[i],q[i],h[i,9])
            x=canvas[173:919,44:940];imgs.append(x)
            if not width:continue
            diff=np.max(abs(imgs[0].astype(int)-x),2)
            mask=(diff>12).astype(np.uint8)
            n,_,st,_=cv2.connectedComponentsWithStats(mask,8)
            size=st[1:,4].max() if n>1 else 0
            leaks=((x.min(2)>235)&(imgs[0].min(2)<195)).sum()
            report.append([mode,yaw[i],width,mask.sum(),size,diff.max(),leaks])
        if mask.sum()>worst:
            worst=mask.sum()
            y,z=np.unravel_index(diff.argmax(),diff.shape)
            if not worst:y,z=360,450
            y=np.clip(y,80,665);z=np.clip(z,80,815)
            crops=[v[y-80:y+80,z-80:z+80] for v in imgs]
            preview=np.hstack([cv2.resize(v,(432,432),interpolation=cv2.INTER_NEAREST) for v in crops])
            cv2.imwrite('seam-'+mode+'.png',preview[:,:,::-1])
            angle=i/4
    print(mode,worst,angle,flush=True)
    write('visibility.csv',report)
