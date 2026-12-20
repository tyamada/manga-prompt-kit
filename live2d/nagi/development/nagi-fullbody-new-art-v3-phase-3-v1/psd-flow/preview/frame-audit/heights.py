from scan import *
old=Path(sys.argv[2])
previous=list(csv.reader((out.parents[2]/'psd-detail/preview/frame-audit/heights.csv').open(encoding='utf-8-sig')))[1:]
centers=collections.defaultdict(list)
for line in (old/'centres.txt').read_text().splitlines():
 if line.startswith('center,'):
    _,key,x,y,o=line.split(',')
    centers[key].append(float(y))
def top(a):
    m=a[640*1024*3:].reshape(1024,640)[:141,230:416]>64
    return np.flatnonzero(m.any(1))[0]
keys=['Hair_Crown','Iris_L','Iris_R','Lip_Top']
rows=[['F','秒','頭頂前','頭頂後',*keys,'中心高差0.0001未満']]
for i in range(567):
    rows.append([i,'%.3f'%(i/30),int(previous[i][3]),top(raw[i]),*[round(pos[key][i,1]-centers[key][i],5)for key in keys],int(all(abs(pos[key][i,1]-centers[key][i])<.0001 for key in keys))])
write('heights.csv',rows)
a=np.array(rows[1:],float)
print('max deviations',abs(a[:,2]-a[:,3]).max(),abs(a[:,4:-1]).max(0),'count',np.count_nonzero(a[:,2]!=a[:,3]),'centers',sum(a[:,-1]))
for l,h in zip(starts,ends):
 print(l,'max',abs(a[l:h+1,4:-1]).max(0),'centers',sum(a[l:h+1,-1]))
