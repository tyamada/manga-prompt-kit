"""Adjust Nagi's VRM happy and surprised presets while keeping vowel and blink bindings."""
import argparse
import hashlib
import json
from pathlib import Path
import struct


SOURCE_SHA = "ec5691a38f6c875473f0355979fc27e8014ed8c6478b8eeb937814c1e0426377"
WEIGHTS = {
    "happy": {"Fcl_MTH_Up": .78, "Fcl_BRW_Joy": .25},
    "surprised": {"Fcl_BRW_Surprised": .58, "Fcl_EYE_Surprised": .14,
                  "Fcl_MTH_Surprised": .31},
}


def build(source, output):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Expected the exact Nagi v01-alpha03 VRM")
    size, = struct.unpack_from("<I", raw, 12)
    doc = json.loads(raw[20:20 + size])
    vrm = doc["extensions"]["VRMC_vrm"]
    presets = vrm["expressions"]["preset"]
    node = presets["aa"]["morphTargetBinds"][0]["node"]
    names = doc["meshes"][doc["nodes"][node]["mesh"]]["extras"]["targetNames"]
    for preset, weights in WEIGHTS.items():
        presets[preset]["morphTargetBinds"] = [
            {"node": node, "index": names.index(name), "weight": weight}
            for name, weight in weights.items()
        ]
    vrm["meta"]["version"] = "v01-alpha04"

    encoded = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    binary_chunk = raw[20 + size:]
    header = struct.pack("<4sIII4s", b"glTF", 2, 20 + len(encoded) + len(binary_chunk),
                         len(encoded), b"JSON")
    output.write_bytes(header + encoded + binary_chunk)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    build(**vars(parser.parse_args()))
