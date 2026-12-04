"""Lift the short rear lock over the shoulder during Nagi's head tilt."""
import argparse
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SOURCE_SHA = "a37fbab3388443675f4964283bb2fdd2e9930b7ed7985ffd1209339519af7e64"


def shape(points, lift):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    side = smooth(-x, .046, .065) * (1 - smooth(-x, .141, .178))
    height = smooth(y, 1.353, 1.398) * (1 - smooth(y, 1.421, 1.495))
    depth = smooth(z, -.110, -.072) * (1 - smooth(z, .002, .025))
    shoulder = side * height * depth
    return np.stack((x, y + lift * shoulder, z - .008 * shoulder), axis=-1)


def build(source, output, lift):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha12"
    deform_hair(model, binary, lambda points: shape(points, lift))
    write_vrm(output, model, binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--lift", type=float, default=.03)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1:])))
