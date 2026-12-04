"""Tune the two short hair spring chains that cross Nagi's collar."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_vroid_rear_hair import read_vrm, write_vrm


SOURCE_SHA = "f38f26147b38ee5299b49c5413acd67dcd290011bc3f83123fde3a6140c2c1a7"


def build(source, target):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha08"
    springs = model["extensions"]["VRMC_springBone"]["springs"]
    nodes = model["nodes"]
    for suffix in ("10", "12"):
        name = f"J_Sec_Hair1_{suffix}"
        chain, = (s for s in springs if nodes[s["joints"][0]["node"]]["name"] == name)
        for joint in chain["joints"][:-1]:
            joint.update(stiffness=2.4, dragForce=.84)
    write_vrm(target, model, binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--")+1:]))
