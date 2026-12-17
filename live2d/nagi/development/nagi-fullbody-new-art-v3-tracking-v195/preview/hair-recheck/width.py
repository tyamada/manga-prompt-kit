from measure import *
raw=np.memmap(Path(sys.argv[1])/'compare/turn-v195.rgb','uint8','r',shape=(97,960,640,3))
def metrics(im,feat):
 edge=feat[2]
 color=extract(im,feat)
 vals=[]
 for a,b in [(340,362),(376,398)]:
  h=edge[a-160:b-160]
  vals.extend([np.median(h[:,0]),np.median(h[:,1]),np.median(h[:,1]-h[:,0])])
 return [*vals,*color[1][[0,3],4],*feat[0][[11,13,14]]]
cols=['上左','上右','上幅','下左','下右','下幅','分け目の最暗境界%','前髪の最暗境界%','前髪中央X','先端X','先端Y']
rows=[]
for n,frame in enumerate(raw):
 im=cv.resize(frame[:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
 u=metrics(im,features(im,n));d=metrics(frames[n],v[n])
 for j in brackets(n):
  for k,r in enumerate(refs[j]):
   a=metrics(r['im'],art[j][k])
   rows.append([n,n/30,j,r['label'],*u,*d,*a])
   if n in [0,1,43,44,47,50,51,94,95,96] and j==brackets(n)[0]:print(n,np.round(u,1),j,np.round(a,1))
write('width.csv',['F','秒','原画F','原画']+[s+c for s in ('圧縮前','動画','原画') for c in cols],rows)
