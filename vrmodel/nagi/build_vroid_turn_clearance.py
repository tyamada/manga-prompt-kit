"""Tune only the two rear springs that swing through the blouse during the right turn."""
from pathlib import Path
import hashlib
import json
import struct
import sys

SHA = "e8c2fbafc83cbf96c9abec505787b8817402f7b764dd1b45d38d9b660b254543"


def read_vrm(source, expected_sha):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha:
        raise ValueError(f"Unexpected source VRM SHA-256. Expected {expected_sha}")
    size, = struct.unpack_from("<I", raw, 12)
    model = json.loads(raw[20:20+size])
    binary = bytearray(raw[28+size:])
    return model, binary


def write_vrm(target, model, binary):
    encoded = json.dumps(model, ensure_ascii=False, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    target.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(encoded) + len(binary))
                       + struct.pack("<I4s", len(encoded), b"JSON") + encoded
                       + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def build(source, target):
    model, binary = read_vrm(source, SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha31"
    settings = {"J_Sec_Hair1_14": (2.4, .87), "J_Sec_Hair1_15": (1.6, .83)}
    for spring in model["extensions"]["VRMC_springBone"]["springs"]:
        root = model["nodes"][spring["joints"][0]["node"]]["name"]
        if root in settings:
            stiffness, drag = settings.pop(root)
            for joint in spring["joints"][:-1]:
                joint.update(stiffness=stiffness, dragForce=drag)
    if settings:
        raise ValueError(f"Missing rear hair chains: {settings}")
    write_vrm(target, model, binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--")+1:]))
