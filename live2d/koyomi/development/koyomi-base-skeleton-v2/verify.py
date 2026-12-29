from pathlib import Path
import math,json,csv
import numpy as np
base=Path(__file__).resolve().parent
d=json.loads((base/'skeleton.json').read_text())
n=d['nodes']
def read(f):
    with (base/f).open(encoding='utf-8-sig') as fp:return list(csv.reader(fp))[1:]
def rotation(j,a):
    i=np.eye(3);u=i[(j+1)%3];v=i[(j+2)%3]
    s,c=math.sin(math.radians(a)),math.cos(math.radians(a))
    return i+(c-1)*(np.outer(u,u)+np.outer(v,v))+s*(np.outer(v,u)-np.outer(u,v))
def gltf(path):
    data=json.loads(path.read_text())
    out={}
    def visit(idx,parent,xyz,r):
        node=data['nodes'][idx];name=node['name'];assert n[name]['parent']==parent
        x,y,z,w=node['rotation']
        t=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
                    [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
                    [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
        out[name]=xyz+r@(np.array(node['translation'])*d['height'])
        for j in node.get('children',[]):visit(j,name,out[name],r@t)
    visit(0,None,np.zeros(3),np.eye(3))
    return out
def bvh(path):
    lines=path.read_text().splitlines()
    vals=list(map(float,lines[-1].split()));assert len(vals)==234
    out={};stack=[];R={}
    for line in lines:
        code,*args=line.split()
        if code in ('ROOT','JOINT','End'):k=args[0]
        if code=='{':stack.append(k)
        if code=='}':stack.pop()
        if code=='OFFSET' and k!='Site':
            p=stack[-2] if len(stack)>1 else None
            assert p==n[k]['parent']
            out[k]=out.get(p,0)+R.get(p,np.eye(3))@np.array(args,float)
            R[k]=R.get(p,np.eye(3))
        if code=='CHANNELS':
            for a in args[1:]:
                v=vals.pop(0)
                if a.endswith('rotation'):R[k]=R[k]@rotation('XYZ'.index(a[0]),v)
                else:assert v==0
    assert not vals and not stack
    return out
drift=[]
for a,expected in d['positions'].items():
    for fmt,fn in [('bvh',bvh),('gltf',gltf)]:
        pos=fn(base/'poses'/(a.zfill(3)+'.'+fmt))
        assert pos.keys()==n.keys()==expected.keys()
        for k,point in pos.items():
            drift.append(math.dist(point,expected[k]))
            if n[k]['parent']:assert abs(math.dist(point,pos[n[k]['parent']])-n[k]['length'])<.001
            if (int(a)%90==0 or not k.endswith(('.R','.L')) or k.startswith(('Hip','Knee','Ankle','Ball','Toe','Heel','Sole','Eye'))):assert math.dist(point,n[k]['xyz'])<.001
assert max(drift)<.001
assert all(abs(np.linalg.norm(r['axis'])-1)<1e-7 and r['min']<=0<=r['max'] for node in n.values() for r in node['axes'])
rows=read('range-tests.csv')
assert len(rows)==104 and sum(int(r[2]) for r in rows)==2223
for row in rows:assert float(row[3])<1e-5 and float(row[4])<1e-7
count=0
for a,k,x,y,fx,fy,old,u,v,err,px,py in d['projection']:
    assert abs(math.hypot(u-x,v-y)-err)<.001
    if a%90:assert err<old;count+=1
    else:assert abs(err-old)<.01
assert count==24
print('verified 16 poses, max export error',max(drift),'px, 24/24 improvements')
