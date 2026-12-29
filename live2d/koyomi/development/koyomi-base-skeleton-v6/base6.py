from pathlib import Path
import sys
root6=Path(__file__).resolve().parent
v5=root6.parent/'koyomi-base-skeleton-v5'
sys.path.insert(0,str(v5))
from sequence import *
def read(name):
    return np.load(v5/'tracks'/(name+'.npz'))
