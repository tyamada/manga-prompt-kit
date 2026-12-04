"""Move Nagi's two front locks forward at the chest and raise their ends."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SOURCE_SHA = "a4bb7e97b701a469713db190d7bc034bff2cd2b7a32b878aa330e362dafed718"
FRONT_SPRINGS = ("Nagi front lock L", "Nagi front lock R")


def shape(points):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    chest = 1 - smooth(y, 1.33, 1.49)
    tip = 1 - smooth(y, 1.17, 1.29)
    return np.stack((x, y + .024 * tip, z + .036 * chest), axis=-1)


def build(source, output):
    model, binary = read_vrm(source, SOURCE_SHA)
    ext = model["extensions"]
    ext["VRMC_vrm"]["meta"]["version"] = "v01-alpha15"
    for chain in ext["VRMC_springBone"]["springs"]:
        if chain.get("name") in FRONT_SPRINGS:
            for joint in chain["joints"][:-1]:
                joint.update(stiffness=2.4, dragForce=.88, gravityPower=.025)
    deform_hair(model, binary, shape, material_index=14, spring_names=FRONT_SPRINGS)
    write_vrm(output, model, binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1:])))
