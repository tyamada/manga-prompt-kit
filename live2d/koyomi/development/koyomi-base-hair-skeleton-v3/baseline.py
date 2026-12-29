"""Read-only comparison. No model or fitted parameters are exported."""
from motion import *
def baseline():
    m=json.loads((here.parent/'koyomi-base-hair-skeleton-v2/hair.json').read_text())
    keys=np.array([[r['rests'].get('%03d'%a,r['rests']['base'])['xyz'] for r in [m['locks'][k] for k in names]] for a in range(0,360,45)])
    angle=np.arange(721)*.5
    for title,x in [('nearest',keys[np.floor(angle/45+.5).astype(int)%8]),('cubic',spline(keys,angle))]:
        g=contact(x.copy())
        print(title,'peak local displacement',length(np.diff(x,axis=0)).max(),'root span',length(x[:,:,0]-x[0,:,0]).max(),'contacts',(g<0).sum(0),'min',g.min(0))
if __name__=='__main__':baseline()
