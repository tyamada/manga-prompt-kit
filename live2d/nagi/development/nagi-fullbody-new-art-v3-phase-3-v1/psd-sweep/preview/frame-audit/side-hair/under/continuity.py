import numpy as np,sys,csv
from pathlib import Path
dst=Path(__file__).resolve().parent
q=Path(sys.argv[1])
new,prev=[np.memmap(q/f'{i}.bin',mode='r',dtype=np.uint8,shape=(97,320,240,12))for i in range(2)]
def changes(stack):
 r,g,b=stack[:,46:96,78:166,:3].astype(int).transpose(3,0,1,2)
 m=(r>145)&(r-b>17)&(r-g>8)
 a=m.sum((1,2))
 return a[1:],np.diff(a),(m[1:]^m[:-1]).sum((1,2))
v=list(zip(range(399,495),*changes(prev),*changes(new)))
with (dst/'continuity.csv').open('w',encoding='utf-8-sig',newline='')as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['F','前肌面積','前増減','前入替','後肌面積','後増減','後入替'])
 w.writerows(v)
print(np.array(v)[31:41],np.max(np.abs(np.array(v)),axis=0))
