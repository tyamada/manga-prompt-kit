from pathlib import Path
import json, math, csv, hashlib
root=Path(__file__).parent
d=json.loads((root/'skeleton.json').read_text())
g=json.loads((root/'koyomi.gltf').read_text())
b=(root/'idle.bvh').read_text().splitlines()
N=d['nodes']
assert len(N)==len(g['nodes'])==77
assert len(b[-1].split())==sum(int(row.split()[1]) for row in b if 'CHANNELS' in row)==234
assert not any(map(float,b[-1].split()))
frames={};stack=[]
for line in b:
    words=line.split()
    if words[0] in ['JOINT','ROOT','End']:name=words[1]
    elif words[0]=='{':stack.append(name)
    elif words[0]=='}':stack.pop()
    elif words[0]=='OFFSET' and stack[-1]!='Site':
        assert (stack[-2] if len(stack)>1 else None)==N[stack[-1]]['parent']
        frames[stack[-1]]=[x+float(y) for x,y in zip(frames[stack[-2]] if len(stack)>1 else [0]*3,words[1:])]
assert not stack
rest={}
def visit(idx,parent,p):
    node=g['nodes'][idx];name=node['name']
    assert name not in rest and N[name]['parent']==parent
    rest[name]=[x+d['height']*y for x,y in zip(p,node['translation'])]
    for child in node.get('children',[]):visit(child,name,rest[name])
visit(0,None,[0,0,0])
assert N.keys()==rest.keys()==frames.keys()
for name,n in N.items():
    if name.endswith('.R'):
        x,y,z=n['xyz'];assert [-x,y,z]==N[name[:-1]+'L']['xyz']
    if name.startswith(('Sole.','Heel.')):assert n['xyz'][1]==0
    if n['parent']:assert abs(math.dist(n['xyz'],N[n['parent']]['xyz'])-n['length'])<.003
for a,c in d['cameras'].items():
    assert hashlib.sha256((root.parent/'koyomi-base-art-v1'/'art'/(a.zfill(3)+'.png')).read_bytes()).hexdigest()==c['sha256']
assert len(d['observations'])==100
for a,name,x,y,fx,fy,err,u,v,gap in d['observations']:
    assert abs(math.hypot(x-fx,y-fy)-err)<.006
    t=math.radians(a);c=d['cameras'][str(a)]
    X,Y,Z=N[name]['xyz']
    assert math.dist([u,v],[c['cx']+(X*math.cos(t)-Z*math.sin(t))*c['scale'],c['sole']-Y*c['scale']])<.003
for fmt,pts in [('BVH',frames),('glTF',rest)]:
    delta=max(math.dist(pts[k],N[k]['xyz']) for k in N)
    assert delta<.01
    print(fmt,len(pts),round(delta,6))
print('8 inputs, 100 projections, 76 links, bilateral symmetry and ground contact OK')
