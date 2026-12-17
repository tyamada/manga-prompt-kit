from split import *
raw=np.memmap(Path(sys.argv[1])/'compare/turn-v195.rgb','uint8','r',shape=(97,960,640,3))
rows=[]
for n in keys[:-1]:
 x=cv.resize(raw[n,:384,160:480,::-1],(640,768),interpolation=cv.INTER_LANCZOS4)
 arr=[(refs[n][0]['im'],art[n][0][0][11]),(x,features(x,n)[0][11]),(frames[n],v[n][0][11])]
 for t in [-12,6,14]:
  a,b,c=[trace(im,h,threshold=t)[0] for im,h in arr]
  for i,part in enumerate(names):rows.append([n,part,t,a[i,1],b[i,1],c[i,1],b[i,1]-a[i,1],a[i,3],b[i,3]])
write('threshold.csv',['F','束','青と赤の差の下限','原画Y','圧縮前Y','動画Y','圧縮前と原画の差','原画幅240','圧縮前幅240'],rows)
for name in names:
 for t in [-12,6,14]:
  a=np.array([z[3:] for z in rows if z[1]==name and z[2]==t])
  print(name,t,np.isfinite(a[:,3]).sum(),np.nanmedian(a,axis=0),np.sum(a[:,3]<0))
parts=read('hair-recheck/steps.csv')
stats=[]
for k in dict.fromkeys(r['部位'] for r in parts):
 a=[z for z in parts if z['部位']==k]
 def col(key):return np.array([float(z[key] or 'nan') for z in a])
 for tag in ['前から色変化%','前から補正後明度差']:
  x=col(tag);b=col('圧縮前で'+tag)
  for n in np.argsort(x[1:])[:-4:-1]+1:
   stats.append([k,tag,n,n/30,x[n],b[n],x[n-1],x[n+1] if n<96 else np.nan])
write('peaks.csv',['部位','指標','F','秒','動画','圧縮前','前の区間','次の区間'],stats)
