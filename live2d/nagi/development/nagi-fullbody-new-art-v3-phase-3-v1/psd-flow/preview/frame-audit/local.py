from scan import *
prior=out.parents[2]/'psd-detail/preview'
vids=[cv.VideoCapture(str(p/'psd.mp4')) for p in [prior,out.parent]]
rows=[['F','秒','領域','前','後','差','直前との差・前','直前との差・後']]
prev=None
for i in range(142):
 imgs=[v.read()[1][80:,:640] for v in vids]
 if 54<=i<=73 or 125<=i<=141:
    area=np.s_[315:418,166:265] if i<100 else np.s_[289:464,76:242]
    d=[cv.absdiff(im[area],old[area]).mean() for im,old in zip(imgs,prev)]
    refs_i=[norm(p,phase(i))[area] for j in target(i)[1] for label,p in refs[j]]
    a,b=[np.mean([cv.absdiff(im[area],ref).mean() for ref in refs_i]) for im in imgs]
    rows.append([i,'%.3f'%(i/30),'肘周辺' if i<100 else '手周辺',*np.round([a,b,b-a,*d],3)])
 prev=imgs
write('local.csv',rows)
for group in ['肘周辺','手周辺']:
 g=np.array([r[3:]for r in rows[1:] if r[2]==group])
 print(group,g.mean(0),g.max(0))
