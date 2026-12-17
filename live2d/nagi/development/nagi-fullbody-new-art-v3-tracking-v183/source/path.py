from pathlib import Path
import numpy as np,csv
def paths():
    art=Path(__file__).resolve().parents[2]/'nagi-fullbody-new-art-v3-tracking-v182/preview/turn-3d/motion.csv'
    r=list(csv.DictReader(art.open(encoding='utf-8-sig')))
    def xs(k):return np.array([float(p[k]) for p in r])
    nose=xs('凪鼻X')-324
    ref=xs('振幅合わせ鼻X')-324
    chin=xs('凪顎X')-326
    chin*=np.where(chin<0,74/50,77/54)
    # Retain the local head timing. Smooth away plate-to-plate changes.
    t=np.arange(-6,7)
    kernel=np.exp(-.5*(t/1.85)**2)
    raw=.26*ref+.50*chin+.24*nose
    smooth=np.convolve(np.pad(raw,6,mode='reflect'),kernel/kernel.sum(),'valid')
    x=smooth*np.where(smooth<0,-74/smooth[24],77/smooth[72])
    x[:6]-=x[0]*np.linspace(1,0,6)**2
    x[-6:]-=x[-1]*np.linspace(0,1,6)**2
    assert np.min(x)>-84 and np.max(x)<84
    # Horizontal extent of the baked marks, including the faint alternate line.
    base=nose.copy()
    width=np.full(97,16.)
    base[17:31]=[-53,-56,-59,-62,-64,-66,-67,-68,-67,-66,-64,-61,-58,-55]
    width[17:31]=18
    base[48:57]=np.linspace(9,21,9)
    width[48:57]=21
    base[88:96]=[19,16,13,11,10,9,7,4]
    width[88:96]=22
    base[62:83]-=2
    width[62:83]=15
    # Avoid the inner corners of closed eyes at both blinks.
    base[48:50]=[4,6]
    width[48:50]=[13,16]
    base[94:96]=[4,2]
    width[94:96]=[15,14]
    return np.round(x,3),base,width,ref,nose
