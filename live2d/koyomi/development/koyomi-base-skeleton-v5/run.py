from sequence import *
from concurrent.futures import ProcessPoolExecutor
def clips():
    for f in sorted((v3/'motions').glob('*.json')):
        m=json.loads(f.read_text())
        yield f.stem,pack({k:V(a) for k,a in m['degrees'].items()}),V(m['translation'])
    t=np.arange(121)/120
    for name,spec in [
        ('crossArms',both({'Clavicle':[19,-6],'Shoulder':[-24,29,37],'Elbow':[119,45],'Wrist':[-32,14]})),
        ('deepBend',both({'Hip':[103,-12,30],'Knee':[130],'Shoulder':[-9,24,11],'Elbow':[88,60]})|{'Spine':[16,11,-8],'Waist':[12,8,7]}),
        ('nearFace',{'Head':[20,-29,18],'Neck':[17,-19,12],'Shoulder.R':[-16,48,45],'Elbow.R':[140,31],'Wrist.R':[42,16]}),
        ('turnStep',{'Waist':[14,10,-9],'Chest':[12,14,-9],'Hip.R':[105,-20,31],'Knee.R':[127],'Shoulder.L':[-23,54,66],'Elbow.L':[104,70]}),
        ('sweep',{'Waist':[8.109144825686863,4.463925869521321,4.229304904470949],'Chest':[6.217831820913078,4.787348711980593,3.1515129888971405],'Head':[11.379300133687325,17.5187840529501,11.165292605211805],'Shoulder.R':[24.406300148907075,-8.147271333945083,34.739112276612445],'Elbow.R':[128.82905699351247,-52.76869518750126],'Wrist.R':[49.61315857419702,-12.684783073017986],'Hip.R':[55.304407311127626,16.62996907583931,1.287646160117526],'Knee.R':[77.98129077295118],'Shoulder.L':[73.35283103435651,-29.965617038589983,-23.550067167826437],'Elbow.L':[92.12942890705435,75.13437037859597]}),
        ('grip',both({'Wrist':[58,17],'ThumbBase':[43,-33,40],'IndexBase':[78,18],'MiddleBase':[76,-9],'RingBase':[80,12],'LittleBase':[77,-21],**{f+'Prox':[52 if f=='Thumb' else 90] for f in fingers}}))]:
        pose={k:np.sin(np.pi*t[:,None])**2*V(v)*(1-(.35 if name=='sweep' else .20)*np.sin(2*np.pi*t[:,None]+i)**2) for i,(k,v) in enumerate(spec.items())}
        yield name,pack(pose),np.zeros((121,3))
def process(args):
    name,x,d=args
    b=solve(x)
    s,issues=audit_path(b,False)
    y,z=correct_path(x,b)
    np.savez_compressed(base/'tracks'/(name+'.npz'),input=x,v4=b,v5=y,translation=d)
    rows=[]
    for i in range(len(s['body'])):
        line=[name,i,' '.join(k for k,v in issues.items() if v[i])]
        for stats in [s,z]:
            line.extend(round(float(min(a[i],5) if k=='cloth' else a[i]),7) for k,a in stats.items())
        rows.append(line)
    def peak(q):
        return [round(float(abs(np.diff(q,n=j,axis=0)).max()),4) for j in [1,2]]
    print(name,peak(b),peak(y),sum(s['cross']>0),sum(s['body']<0),flush=True)
    return rows,[name,*peak(b),*peak(y),round(norm(y.flatten())/norm(x.flatten()),4)],list(s)
if __name__=='__main__':
    (base/'tracks').mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as pool:results=list(pool.map(process,clips()))
    for file,header,rows in [('audit',['motion','tick','v4_issues']+[v+k for v in ['v4_','v5_'] for k in results[0][2]],sum([a for a,b,c in results],[])),('smoothness',['name','step4','second4','step5','second5','amplitude_ratio'],[b for a,b,c in results])]:
        with open(base/(file+'.csv'),'w') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(header);w.writerows(rows)
