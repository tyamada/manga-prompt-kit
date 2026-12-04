"""Retune Nagi's right chest lock and give the short rear lock collar clearance."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SOURCE_SHA = "7c83817355092ce8b5476f80920a3f5d6b88117287434f1f119d10232e99d420"


def shape(points):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    side = smooth(-x, .042, .062) * (1 - smooth(-x, .095, .128))
    height = smooth(y, 1.376, 1.401) * (1 - smooth(y, 1.424, 1.456))
    depth = smooth(z, -.105, -.071) * (1 - smooth(z, -.005, .021))
    collar = side * height * depth
    return np.stack((x - .047 * collar, y, z - .043 * collar), axis=-1)


def build(source, output):
    model, binary = read_vrm(source, SOURCE_SHA)
    ext = model["extensions"]
    ext["VRMC_vrm"]["meta"]["version"] = "v01-alpha11"
    chain, = [spring for spring in ext["VRMC_springBone"]["springs"]
              if model["nodes"][spring["joints"][0]["node"]]["name"] == "Nagi_FrontLock_R_1"]
    for joint in chain["joints"][:-1]:
        joint.update(stiffness=1.8, dragForce=.88)
    deform_hair(model, binary, shape)
    write_vrm(output, model, binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1:])))
