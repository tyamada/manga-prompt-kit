from moves import *
edits={
 'fold':both({'Shoulder':[-4,22,23],'Elbow':[89,12]}),
 'reach':both({'Shoulder':[-8,69,24]}),
 'face':{'Shoulder.R':[-5,48,27],'Elbow.R':[122,22]},
 'bow':both({'Shoulder':[-11,-13,10]}),
 'twist':{'Shoulder.R':[12,22,14]},
 'crouch':both({'Hip':[79,9,0],'Knee':[97]}),
 'step':{'Hip.R':[72,0,6]},
 'sit':both({'Hip':[88,8,0],'Shoulder':[1,30,5]})
}
fixed={k:v|edits.get(k,{}) for k,v in cases.items()}
if __name__=='__main__':inspect(fixed)

def evaluate(spec,t,correct=True):
    pose=trajectory(spec,t)
    if correct:
        p,r=fk(pose)
        for side in ['.R','.L']:
            if 'Knee'+side in spec:
                x,y,z=r['Knee'+side][:,1,:].T
                ankle=np.rad2deg(np.column_stack([np.arctan2(z,y),np.arctan2(-x,np.hypot(y,z)),0*x]))
                if side=='.R' and 'Hip.L' in spec and spec['Hip.L'][0]<0:
                    blend=np.clip((V(t)[:,None]-.22)/.6,0,1)
                    ankle+=blend**2*(3-2*blend)*(pose['Ankle.R']-ankle)
                pose['Ankle'+side]=ankle
    p,r=fk(pose)
    sides=['.L'] if 'Hip.L' in spec and spec['Hip.L'][0]<0 else ['.R','.L']
    feet=np.stack([p[k+s] for s in sides for k in ['Heel','Sole']])
    delta=feet[:,0:1,:].mean(0)-feet.mean(0)
    delta[:,1]=-np.min([p[k+s][:,1] for s in [".R",".L"] for k in ["Heel","Sole"]],axis=0) if correct else -feet[:,:,1].min(0)
    for k in p:p[k]=p[k]+delta
    return pose,p,r,delta
