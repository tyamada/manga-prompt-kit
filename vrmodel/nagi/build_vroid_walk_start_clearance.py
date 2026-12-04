"""Keep Nagi's rear lock 11 clear of the sleeve at the start of a walk."""
import argparse
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm

SOURCE_SHA = "6f47c02d0189d8733f2d01da19c6278dd19daf1265c3e9c0daaf403dac542806"


def sleeve_clearance(points, offset):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    band = smooth(y, .967, 1.006) * (1 - smooth(y, 1.125, 1.235))
    return np.stack((x, y, z - offset * band), axis=-1)


def build(source, output, offset):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha19"
    deform_hair(model, binary, lambda points: sleeve_clearance(points, offset),
                chain_root="J_Sec_Hair1_11")
    write_vrm(output, model, binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--offset", type=float, default=.030)
    build(**vars(parser.parse_args(sys.argv[sys.argv.index("--") + 1:])))
