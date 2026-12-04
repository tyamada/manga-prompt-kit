"""Give Nagi's rear hair clearance at the sleeve and upper shoulder."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SOURCE_SHA = "29dd4e480c22995ca9af0577d9884bad3bda446cc211cec77835d01f7f23a101"
LONG_LOCKS = ("J_Sec_Hair1_11", "J_Sec_Hair1_14")
SHORT_LOCKS = ("J_Sec_Hair1_02", "J_Sec_Hair1_10")


def sleeve_clearance(points):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    lower = smooth(y, .94, 1.003) * (1 - smooth(y, 1.205, 1.345))
    return np.stack((x, y, z - .044 * lower), axis=-1)


def shoulder_clearance(points):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    shoulder = smooth(y, 1.390, 1.421) * (1 - smooth(y, 1.456, 1.520))
    return np.stack((x + np.sign(x) * .011 * shoulder, y + .022 * shoulder,
                     z - .014 * shoulder), axis=-1)


def build(source, output):
    model, binary = read_vrm(source, SOURCE_SHA)
    ext = model["extensions"]
    ext["VRMC_vrm"]["meta"]["version"] = "v01-alpha17"
    for name in LONG_LOCKS:
        deform_hair(model, binary, sleeve_clearance, chain_root=name)
    for name in SHORT_LOCKS:
        deform_hair(model, binary, shoulder_clearance, chain_root=name)
    for chain in ext["VRMC_springBone"]["springs"]:
        name = model["nodes"][chain["joints"][0]["node"]]["name"]
        if name in LONG_LOCKS:
            for joint in chain["joints"][:-1]:
                joint.update(stiffness=1.6, dragForce=.83)
        elif name == SHORT_LOCKS[0]:
            for joint in chain["joints"][:-1]:
                joint.update(stiffness=2.4, dragForce=.84)
    write_vrm(output, model, binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1:])))
