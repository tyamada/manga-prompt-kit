from source8 import *
def read(d,s):
    out={}
    with open(d/f'mesh{s}.bin','rb') as f:
        for line in (d/'spec.tsv').read_text().splitlines():
            n,c,r=line.split()
            out[n]=(c,np.fromfile(f,'>f4',721*(1+6*int(r))).reshape(721,-1))
    return out
