from fix import *
from cloth import *
import base64
frames=np.sin(np.arange(121)*np.pi/120)**2
def save(path,obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False)+'\n')
def contacts(mesh,parts):
    groups={'shirt':['Fore.R','Hand.R','Fore.L','Hand.L','Thigh.R','Thigh.L'],
            'belt':['Fore.R','Hand.R','Fore.L','Hand.L']}
    for s,t in [('.R','.L'),('.L','.R')]:
        groups['pants'+s]=['Hand.R','Hand.L','Shin'+t,'Thigh'+t]
        groups['sleeve'+s]=['Head','Hand'+t,'Fore'+t]
    out={}
    for k,targets in groups.items():
        v=mesh[k].reshape(len(mesh[k]),-1,3)
        lo=v.min(1);hi=v.max(1)
        for target in targets:
            best=np.full(len(v),np.inf)
            for center,radius in parts[target]:
                mask=(np.maximum(lo-center,center-hi).max(1)<=radius+5)
                if mask.any():
                    best[mask]=np.minimum(best[mask],norm(v[mask]-center[mask,None,:]).min(1)-radius)
            out[k+'/'+target]=best
    return out
def deepest(data):
    a=np.stack(list(data.values()))
    return np.array(list(data))[a.argmin(0)],a.min(0)
def render():
    Path('motions').mkdir(exist_ok=True)
    rows=[];preview={};stats={}
    save('skeleton.json',D|{'version':3,'clothing':'cloth.py','motions':{name:'motions/'+name+'.json' for name in cases}})
    refs={c:garment(*fk({'Pelvis':np.zeros((1,3))}),c) for c in [False,True]}
    for name in list(cases)+list(D['poses']):
        static=name in D['poses']
        if not static:preview[name]=[]
        for c in [False,True]:
            spec=(D['poses'][name] or {'Pelvis':[0,0,0]}) if static else (fixed if c else cases)[name]
            pose,p,r,delta=evaluate(spec,[1] if static else frames,c)
            err=max(np.abs(norm(p[k]-p[n['parent']])-norm(V(n['local']))).max() for k,n in N.items() if n['parent'])
            assert err<.001,err
            if c and not static:
                save('motions/'+name+'.json',{'fps':60,'count':121,'translation':delta.round(7).tolist(),
                     'degrees':{k:a.round(7).tolist() for k,a in pose.items()}})
            b=volume(p,r);mesh=garment(p,r,c)
            pair,dist=deepest(gaps(b));contact,gap=deepest(contacts(mesh,b))
            if c:assert np.allclose(mesh['shirt'][:,-1],mesh['belt'][:,0])
            audits=np.stack([audit(m,refs[c][k]) for k,m in mesh.items()])
            low=audits[:,:,0].min(0);high=audits[:,:,1].max(0);flip=audits[:,:,2].sum(0)
            feet=np.stack([p[k+s][:,1] for k in ['Heel','Sole'] for s in ['.R','.L']])
            if c:assert np.abs(feet.min(0)).max()<1e-6
            for i in range(len(dist)):
                rows.append([name,int(c),i,pair[i],round(dist[i],5),contact[i] if gap[i]<5 else '',round(min(gap[i],5),5),
                             round(low[i],6),round(high[i],6),int(flip[i]),round(feet[:,i].min(),6),'+'.join(k for k,z in zip(mesh,audits) if z[i,0]<.5 or z[i,1]>1.65 or z[i,2])])
            counts=[int(mask.sum()) for mask in [dist<0,gap<0,(low<.5)|(high>1.65),flip>0]]
            stats.setdefault(name,[]).append(counts)
            if not static or sum(counts):print(name,c,counts,pair[dist.argmin()],round(dist.min(),2),round(gap.min(),2),round(low.min(),3),round(high.max(),3),flush=True)
            if not static:
                xyz=np.concatenate([np.stack(list(p.values()),1)]+[a[:,:,::2].reshape(121,-1,3) for a in mesh.values()],1)
                preview[name].append(base64.b64encode(np.rint(xyz[:61:3]*8).astype('<i2').tobytes()).decode())
    with open('audit.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('motion corrected frame nearest_body body_gap garment_target garment_gap_cap5 min_edge_ratio max_edge_ratio reversed_cells floor_y warning_panels'.split())
        w.writerows(rows)
    save('counts.json',stats)
    assert not any(sum(s[1]) for s in stats.values())
    if Path('view.template').exists():
        alerts={name:[[],[]] for name in cases}
        for name,c,i,_,d,_,g,lo,hi,rev,y,_ in rows:
            if name in cases and i%3==0:
                alerts[name][c].append('・'.join(k for k,hit in [('身体',d<0),('貫通',g<0),('伸縮',lo<.5 or hi>1.65),('反転',rev>0),('床',y<0)] if hit))
        data=[preview,{k:n['parent'] for k,n in N.items()},{k:a.shape[1] for k,a in mesh.items()},alerts]
        Path('viewer.html').write_text(Path('view.template').read_text().replace('/*DATA*/',json.dumps(data)))
if __name__=='__main__':render()
