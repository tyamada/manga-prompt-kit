"""Shape the outer contour of Nagi's hair without moving the alpha31 springs."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SHA = "43c8f324f6f71eb58c5c6540c44d180b109eb1dac3b203f6f1ece01d2dd23e43"


def contour(points):
    x, y, z = points.T
    r = np.abs(x)
    # Fold the small loops just below the ears into the outer layer.
    side = smooth(y, 1.300, 1.465) * (1 - smooth(y, 1.487, 1.553))
    side *= 1 - smooth(z, -.006, .008)
    excess = .006 * np.logaddexp(0, (r - .109) / .006)
    tuck = .88 * side * excess
    # Widen the outer locks at waist height, sweeping back in at the tips.
    lower = 1 - smooth(y, 1.108, 1.365)
    arc = lower * smooth(y, .966, 1.096)
    spread = .045 * arc * smooth(r, .056, .168)
    # Reduce the backwards flare and stagger the lower edge.
    depth = .007 * np.logaddexp(0, (-z - .244) / .007)
    tip = (1 - smooth(y, .975, 1.101))
    lift = tip * (.012 + .024 * smooth(r, .050, .140))
    return np.column_stack((x + np.sign(x) * (spread - tuck),
                            y + lift, z + .63 * depth * lower - .55 * tuck))


def settle_loop(points):
    # deform_hair also queries individual spring pivots. Keep those fixed.
    if np.ndim(points) == 1:
        return points
    x, y, z = points.T
    blend = (1 - smooth(y, 1.464, 1.521)) * smooth(-z, .045, .118)
    return np.column_stack((x * (1 - .18 * blend), y, z + .026 * blend))


def build(source, target):
    model, binary = read_vrm(source, SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha32"
    deform_hair(model, binary, contour, material_index=13, spring_names=())
    deform_hair(model, binary, settle_loop, chain_root='J_Sec_Hair1_10')
    write_vrm(target, model, binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--")+1:]))
