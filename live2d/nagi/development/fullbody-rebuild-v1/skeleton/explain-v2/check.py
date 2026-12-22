import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
data=json.loads((D/'motion.json').read_text())
P={k:np.array(v)*S for k,v in data['positions'].items()}
# Check the image under every projected point, including points without a landmark.
support=[['frame','id','angle','point','foregroundFraction7x7','note']]
for i,v in enumerate(views):
 pic=im(v);f=int(v['motionFrame']);a=int(v['angle'])
 for k in K[1:]:
  x,y=np.rint(proj(P[k][f],a)+delta(k,f,a)).astype(int)
  region=pic[max(0,y-3):y+4,270+x-3:270+x+4]
  value=(region.min(axis=2)<.91).mean() if region.size else 0
  support.append([f,v['id'],a,k,round(value,3),'inside' if value>=.5 else 'edge' if value else 'outside'])
write('support',support)
print('outside',sum(row[-1]=='outside' for row in support))
limbs=[['frame','side','elbowFlexDeg','kneeFlexDeg','kneeForwardPx','heelYpx','ballYpx','upperArmDepthDeg','forearmDepthDeg','handDepthDeg','palmNormalRight','palmNormalUp','palmNormalFront']]
def deg(a,b):return math.degrees(math.acos(np.clip(unit(a)@unit(b),-1,1)))
def incline(a):return math.degrees(math.asin(np.clip(unit(a)[2],-1,1)))
for f in range(85):
 for s in ['.R','.L']:
  def at(k):return P[k+s][f]
  up=at('elbow')-at('shoulder');fore=at('wrist')-at('elbow');hand=at('palm')-at('wrist')
  thigh=at('knee')-at('hip');shin=at('ankle')-at('knee')
  n=unit(np.cross(hand,at('indexMCP')-at('littleMCP')))
  limbs.append([f,s,*np.round([deg(up,fore),deg(thigh,shin),(thigh[2]-shin[2])/2,at('heelFloor')[1],at('ballFloor')[1],incline(up),incline(fore),incline(hand),*n],6)])
write('limbs',limbs)
print('elbow range',min(r[2] for r in limbs[1::2]),max(r[2] for r in limbs[1::2]))
