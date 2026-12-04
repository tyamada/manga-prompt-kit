"""Give the rear locks clearance near Nagi's collar and shoulders."""
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import deform_hair, read_vrm, smooth, write_vrm


SOURCE_SHA = "77b75a65eb4fd1d4a1c7aea00b469972913b8b0ceb7a929c55d47f394e852236"


def shape(points):
    x, y, z = np.moveaxis(np.asarray(points, dtype=np.float64), -1, 0)
    # Shift the inner curtain around the back of the shoulders. Blend back to
    # the existing silhouette at the crown and at the long ends.
    shoulder = smooth(y, 1.155, 1.275) * (1 - smooth(y, 1.390, 1.505))
    inner = smooth(z, -.190, -.052) * (1 - smooth(z, -.025, .034))
    across = smooth(abs(x), .015, .061)
    offset = .063 * shoulder * inner * (.68 + .32 * across)
    collar = np.exp(-((y - 1.407) / .037)**2 - ((z + .048) / .05)**2
                    - ((abs(x) - .065) / .038)**2)
    return np.stack((x, y, z - offset - .019 * collar), axis=-1)


def build(source, target):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha07"
    deform_hair(model, binary, shape)
    write_vrm(target, model, binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--") + 1:]))
