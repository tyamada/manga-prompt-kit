from scan import *
old=Path(sys.argv[2])
previous=np.memmap(old/'raw.bin',mode='r',dtype=np.uint8,shape=raw.shape)
centers=collections.defaultdict(list)
for line in (old/'centres.txt').read_text().splitlines():
 if line.startswith('center,'):
    _,key,x,y,o=line.split(',')
    centers[key].append(float(y))
def top(a):
    m=a[640*1024*3:].reshape(1024,640)[:141,230:416]>64
    return np.flatnonzero(m.any(1))[0]
keys=['Hair_Crown','Iris_L','Iris_R','Lip_Top']
rows=[['F','秒','頭頂前','頭頂後',*keys,'ピクセル一致']]
for i in range(567):
    rows.append([i,'%.3f'%(i/30),top(previous[i]),top(raw[i]),*[round(pos[key][i,1]-centers[key][i],5)for key in keys],int(np.array_equal(previous[i],raw[i]))])
write('heights.csv',rows)
a=np.array(rows[1:],float)
print('max deviations',abs(a[:,2]-a[:,3]).max(),abs(a[:,4:-1]).max(0),'count',np.count_nonzero(a[:,2]!=a[:,3]),'exact',sum(a[:,-1]))
for l,h in zip(starts,ends):
 print(l,'max',abs(a[l:h+1,4:-1]).max(0),'exact',sum(a[l:h+1,-1]))
