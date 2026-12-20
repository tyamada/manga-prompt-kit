from scan import *
prior=out.parents[2]/'psd-motion/preview'
vids=[cv.VideoCapture(str(p/'psd.mp4')) for p in [prior,out.parent]]
bands={'頭頂・前髪':(248,46,400,128),'眉周辺':(266,128,380,139),'両目周辺':(266,139,380,159),'鼻周辺':(284,159,362,174),'口周辺':(287,174,358,190),'横髪・耳左':(232,97,284,228),'横髪・耳右':(362,97,414,228)}
rows=[['F','秒','部位','前','後','差']]
cache={}
for i in range(495):
 for v in vids:assert v.grab()
 if i<398:continue
 imgs=[v.retrieve()[1][80:,:640] for v in vids]
 pairs=[]
 for j in target(i)[1]:
    for label,p in refs[j]:
        if p not in cache:cache[p]=norm(p,4)
        pairs.append([cv.absdiff(cache[p],im) for im in imgs])
 for name,(x,y,r,t) in bands.items():
    a,b=np.mean([[im[y:t,x:r].mean() for im in pair] for pair in pairs],axis=0)
    rows.append([i,'%.3f'%(i/30),name,*np.round([a,b,b-a],3)])
write('regions.csv',rows)
for name in bands:
 a=np.array([r[3:] for r in rows[1:] if r[2]==name])
 print(name,len(a),a.mean(0).round(2),sum(a[:,2]<0))
