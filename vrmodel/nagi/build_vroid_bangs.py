"""Sweep Nagi's bangs to one side and soften the short locks near her ears."""
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm


SOURCE_SHA = "ddaec23153b35a96ee10c17ef2c02891d211722041a4531492a7b73d6d70ecd6"


def shape(points):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    front = smooth(z, .036, .076)
    fringe = front * (1 - smooth(abs(x), .043, .145))
    lower_fringe = fringe * (1 - smooth(y, 1.516, 1.630))
    # Use a lateral sweep that strengthens below the crown.
    swept_x = x - .036 * lower_fringe
    swept_y = y + .021 * lower_fringe

    # Soften the tips that flare out at ear level, leaving the lower curtain free.
    ear_depth = smooth(z, -.044, -.021) * (1 - smooth(z, .018, .038))
    ear_level = smooth(y, 1.420, 1.456) * (1 - smooth(y, 1.509, 1.544))
    flare = smooth(abs(x), .098, .150) * ear_depth * ear_level
    swept_x -= x * .13 * flare
    swept_y -= .013 * flare
    return np.stack((swept_x, swept_y, z), axis=-1)


def build(source, target):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha05"
    deform_hair(model, binary, shape)
    write_vrm(target, model, binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--") + 1:]))
