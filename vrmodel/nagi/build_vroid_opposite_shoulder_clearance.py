"""Raise Nagi's short rear lock 12 where it meets the blouse."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SOURCE_SHA = "a93765d50736d76a72493cd5fc67b738a81c2b48b0ef211695a2048a6c6c335b"


def shape(points, lift):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    side = smooth(x, .036, .055) * (1 - smooth(x, .106, .153))
    height = smooth(y, 1.347, 1.399) * (1 - smooth(y, 1.440, 1.533))
    depth = smooth(z, -.113, -.084) * (1 - smooth(z, .014, .043))
    shoulder = side * height * depth
    return np.stack((x + .012 * shoulder, y + lift * shoulder, z - .012 * shoulder), axis=-1)


def build(source, output, lift):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha14"
    deform_hair(model, binary, lambda points: shape(points, lift), chain_root="J_Sec_Hair1_12")
    write_vrm(output, model, binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lift", type=float, default=.038)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1:])))
