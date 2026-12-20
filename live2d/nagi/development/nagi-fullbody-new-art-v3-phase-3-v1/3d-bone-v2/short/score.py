"""Original 12-bar loop for Nagi's 18.9 second film."""
import numpy as np,wave,sys
from pathlib import Path
sr=48000
N=int(sr*18.9);beat=N/48
mix=np.zeros((N,2))
rng=np.random.default_rng(6049)
def play(pos,note,gain,duration,pan=0,kind='keys'):
 n=int(duration*beat)
 t=np.arange(n)/sr
 f=440*2**((note-69)/12);p=2*np.pi*f*t
 env=np.minimum(t/.009,1)*np.minimum(1,(n/sr-t)/.08)
 if kind=='keys':
    y=(np.sin(p+.68*np.exp(-10*t)*np.sin(2*p))+.15*np.sin(2*p+.1)+.045*np.sin(3*p))*np.exp(-2.1*t)
 elif kind=='bell':
    y=(np.sin(p)+.32*np.sin(2.003*p)*np.exp(-4*t)+.11*np.sin(3.99*p)*np.exp(-10*t))*np.exp(-3.1*t)
 elif kind=='bass':
    y=(np.sin(p)+.23*np.sin(2*p)+.09*np.sin(3*p))*np.exp(-2.9*t)
 elif kind=='kick':
    y=np.sin(2*np.pi*(54*t+1.9*(1-np.exp(-31*t))))*np.exp(-17*t)
    env=np.minimum(t/.002,1)
 else:
    noise=rng.normal(0,1,n)
    if kind=='hat':y=np.diff(noise,prepend=0)*np.exp(-58*t)
    else:y=(.34*noise+.9*np.sin(2*np.pi*440*t)*np.exp(-99*t)+.6*np.sin(2*np.pi*814*t))*np.exp(-44*t)
    env=np.minimum(t/.001,1)
 idx=(int(pos*beat)+np.arange(n))%N
 mix[idx]+=gain*(y*env)[:,None]*np.sqrt([1-pan,1+pan])
chords=[(38,[54,57,61,64]),(37,[52,57,59,64]),(35,[50,54,57,61]),(33,[49,52,57,59]),
 (31,[47,50,54,57]),(33,[50,52,55,59]),(30,[45,49,52,57]),(35,[50,54,57,61]),
 (28,[47,50,54,55]),(33,[49,52,55,59]),(38,[49,54,57,64]),(33,[50,52,57,59])]
melody=[[(0,78),(1,81),(1.5,83),(3,81)],[(.5,76),(2,73)],[(0,74),(1.5,78),(2,81)],[(.5,83),(1,81),(3,76)],
 [(0,79),(2,78),(3,74)],[(0,76),(1.5,74),(2,73)],[(0,73),(1,76),(1.5,78),(3,81)],[(.5,78),(1.5,74),(3,73)],
 [(0,71),(1.5,74),(2,76),(3,79)],[(0,81),(1,79),(2,76),(3.5,73)],[(0,74),(1,78),(2,81),(2.5,83)],[(0,81),(2,76),(3,73)]]
for b,(root,notes) in enumerate(chords):
 o=4*b
 for j,n in enumerate(notes):
    play(o+.028*j,n,.066,3.9,(j-1.5)*.26)
    play(o+2.52+.015*j,n,.027,1.35,(1.5-j)*.3)
 for u,n in melody[b]:play(o+u,n,.109,2.6,.18*np.sin(b),'bell')
 for u,n in [(0,root),(2.5,root+7)]:play(o+u,n,.137,1.95,0,'bass')
 play(o,40,.18,.75,0,'kick')
 if b not in (0,5,11):play(o+2.5,40,.095,.7,0,'kick')
 play(o+2,60,.078,.6,.07,'rim')
 for u in (.5,1.5,2.5,3.5):play(o+u,65,.018,.34,.42*np.sin(u*3),'hat')
dry=mix.copy()
for t,g in [(.071,.075),(.123,.065),(.199,.042),(.301,.027),(.590625,.064)]:
 mix+=np.roll(dry[:,::-1],int(sr*t),axis=0)*g
mix=np.tanh(1.85*mix)
mix*=.84/np.max(np.abs(mix))
ramp=np.linspace(0,1,480)[:,None]
mix[:480]*=ramp;mix[-480:]*=ramp[::-1]
with wave.open(str(Path(sys.argv[1])/'score.wav'),'wb') as f:
 f.setparams((2,2,sr,0,'NONE','NONE'));f.writeframes((32767*mix).astype('<i2').tobytes())
