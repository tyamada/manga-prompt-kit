from scan import *
import subprocess as sp
cub,jdk=[Path(p).resolve() for p in sys.argv[2:4]]
lib=cub/'lib/Live2DCubismCore.jar'
run=out.parents[1]/'runtime'
src=(w/'RenderComparison.java').read_text(encoding='utf8').replace('RenderComparison','MeshMap').replace('Arrays.fill(image,BG);','Arrays.fill(image,0);').replace('image[n]=0xff000000|red<<16|green<<8|blue;','if(alpha>64)image[n]=i+1;').replace('var vertices = draw.getVertexPositions();','var vertices = draw.getVertexPositions();for(int k=0;k<draw.getCount();k++)System.err.println("part,"+(k+1)+","+draw.getIds()[k]);')
(w/'MeshMap.java').write_text(src,encoding='utf8')
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',lib,'-d',w,w/'MeshMap.java'],check=True)
cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
ids=[0,22,28,47,79,83,122,141,217,235,311,323,341,356,421,439,445,450,468,535]
np.savetxt(w/'peak.csv',np.loadtxt(w/'seq.csv',delimiter=',')[ids],delimiter=',',fmt='%.7g')
res=sp.run([cub/'jre/bin/java.exe','-Xmx2g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(lib),'MeshMap',next(run.glob('*.moc3')),','.join(str(p) for p in sorted(run.glob('texture_*.png'))),w/'peak.csv',','.join(c['Id'] for c in cs)],capture_output=True,check=True)
names={int(i):n for _,i,n in (s.split(',') for s in res.stderr.decode(errors='replace').splitlines()if s.startswith('part,'))}
maps=np.frombuffer(res.stdout,np.uint8).reshape(len(ids),-1)[:,:640*1024*3].reshape(-1,1024,640,3)[:,:,:,2]
np.save(w/'mesh.npy',maps)
(w/'names.json').write_text(json.dumps([ids,names]))
rows=[]
for i,m in zip(ids,maps):
 _,labels,st,_=cv.connectedComponentsWithStats(np.uint8(cov(i)>64),8)
 for j in range(1,len(st)):
    x,y,b,h,area=st[j]
    if area<4 or area==st[1:,4].max():continue
    top=collections.Counter(names.get(k,'mix') for k in m[labels==j])
    rows.append([i,x,y,b,h,area,' '.join(n+'='+str(c)for n,c in top.most_common())])
write('fragments.csv',[['F','x','y','width','height','area','top_layer_alpha_over64'],*rows])
print([r for r in rows if r[5]>=35][:14])
