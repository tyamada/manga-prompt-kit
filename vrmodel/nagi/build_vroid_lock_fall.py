"""Bring Nagi's two face-framing locks closer to the shoulders on alpha29."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SHA = "01e70791b344851ed574124d5f1fca68f8a3ee5e6150b2c8610e063226b12138"


def sweep(points):
    x,y,z = np.moveaxis(np.asarray(points,dtype=np.float64),-1,0)
    # Preserve the temples and blend the bend out before the tips.
    fall = (1-smooth(y,1.389,1.489))*smooth(y,1.175,1.351)
    u = x-np.sign(x)*.046*fall
    return np.stack((u,y,z),axis=-1)


def clearance(points):
    x,y,z = points.T
    weight = smooth(y,1.474,1.530)
    # Extend the thin top of each lock under the temple hair.
    tip = smooth(y,1.523,1.551)
    return np.column_stack((x+np.sign(x)*(.002*weight-.017*tip),y+.032*tip,z+.012*weight+.011*tip))


def build(source,target):
    model,binary = read_vrm(source,SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha30"
    deform_hair(model,binary,sweep,material_index=14,
                spring_names=("Nagi front lock R","Nagi front lock L"))
    # Offset only the lock surfaces near the temples. Keep the spring pivots fixed.
    deform_hair(model,binary,clearance,material_index=14,spring_names=())
    write_vrm(target,model,binary)


if __name__ == "__main__":
    build(*map(Path,sys.argv[sys.argv.index("--")+1:]))
