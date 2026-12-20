from render import *

import json,hashlib
out=Path(__file__).resolve().parents[1]
p=out/'preview'
run=out/'runtime'
poses=[(0,0,0),(0,-7,0),(0,7,0),(0,0,-7),(0,0,7),(-16,0,0),(16,0,0),(-12,7,7),(12,-7,-7)]
a=render(['AngleX','AngleY','AngleZ'],poses)
Image.fromarray(np.vstack([np.hstack(row[ :,15:279,190:454]) for row in np.split(a,3)])).save(p/'angles.png')
counts=[int(np.any(f!=a[0],axis=2).sum()) for f in a]
assert min(counts[1:])>1000
log=dict(canvas=[640,1024],inputs=poses,changed_pixels=counts)
(p/'angles.json').write_text(json.dumps(log,indent=2)+'\n')
paths=[f for f in run.rglob('*') if f.is_file()]
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
(p/'runtime.sha256').write_text(''.join(digest(f)+'  '+f.relative_to(out).as_posix()+'\n' for f in sorted(paths)),encoding='utf8')
print(counts)
