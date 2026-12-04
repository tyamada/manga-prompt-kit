"""Extend Nagi's rear hair locks and move their spring joints with the mesh."""
from functools import cache
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np
from mathutils import Matrix, Quaternion, Vector


SOURCE_SHA = "1bda57df9b2b6eaf4f0b0ee08efb00f860d27360d86f5069616d3ceefc10911e"


def smooth(value, lower, upper):
    unit = np.clip((value - lower) / (upper - lower), 0, 1)
    return unit * unit * (3 - 2 * unit)


def shape(point):
    """Lengthen the lower rear curtain and bring its curl closer to the back."""
    x, y, z = np.moveaxis(np.asarray(point, dtype=np.float64), -1, 0)
    rear = 1 - smooth(z, -.075, .005)
    length = np.maximum(1.405 - y, 0) * rear
    ends = (1 - smooth(y, 1.15, 1.42)) * rear
    # Keep longer locks behind the blouse as their tips sweep side to side.
    return np.stack((x * (1 - .10 * ends), y - .64 * length, z - .050 * ends), axis=-1)


def read_vrm(source, expected_sha):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha:
        raise ValueError(f"Unexpected source VRM SHA-256. Expected {expected_sha}")
    size, = struct.unpack_from("<I", raw, 12)
    model = json.loads(raw[20:20+size])
    binary = bytearray(raw[28+size:])
    return model, binary


def deform_hair(model, binary, shape):
    def floats(index, columns):
        info = model["accessors"][index]
        view = model["bufferViews"][info["bufferView"]]
        offset = view.get("byteOffset", 0) + info.get("byteOffset", 0)
        return np.ndarray((info["count"], columns), "<f4", binary, offset,
                          (view.get("byteStride", columns * 4), 4))

    hair = next(p for mesh in model["meshes"] for p in mesh["primitives"] if p["material"] == 13)
    positions_index = hair["attributes"]["POSITION"]
    positions = floats(positions_index, 3)
    original = positions.astype(np.float64)
    positions[:] = shape(original)
    normals = floats(hair["attributes"]["NORMAL"], 3)
    # Map each normal by the inverse transpose of the local deformation.
    axes = np.eye(3) * 1e-5
    jacobian = np.stack([(shape(original + axis) - shape(original - axis)) / 2e-5
                         for axis in axes], axis=2)
    transformed = np.linalg.solve(jacobian.transpose(0, 2, 1), normals.copy()[..., None])[..., 0]
    normals[:] = transformed / np.linalg.norm(transformed, axis=1)[:, None]
    model["accessors"][positions_index].update(min=positions.min(axis=0).tolist(),
                                                max=positions.max(axis=0).tolist())

    nodes = model["nodes"]
    parent = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}

    @cache
    def rest(index):
        node = nodes[index]
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        local = Matrix.LocRotScale(Vector(node.get("translation", [0, 0, 0])),
                                   Quaternion((w, x, y, z)),
                                   Vector(node.get("scale", [1, 1, 1])))
        return rest(parent[index]) @ local if index in parent else local

    hair_chains = [spring["joints"] for spring in model["extensions"]["VRMC_springBone"]["springs"]
                   if spring.get("name") == "Hair"]
    joint_ids = {joint["node"] for chain in hair_chains for joint in chain}
    old = {i: rest(i).translation.copy() for i in joint_ids}
    new = {i: Vector(shape(old[i])) for i in joint_ids}
    delta = {i: new[i] - old[i] for i in joint_ids}
    for index in joint_ids:
        ancestor = parent[index]
        relative = delta[index] - delta.get(ancestor, Vector((0, 0, 0)))
        local_offset = rest(ancestor).to_3x3().inverted() @ relative
        if local_offset.length > 1e-7:
            nodes[index]["translation"] = list(Vector(nodes[index].get("translation", (0, 0, 0))) + local_offset)
    for skin in model["skins"]:
        binds = floats(skin["inverseBindMatrices"], 16)
        for slot, joint in enumerate(skin["joints"]):
            if joint in delta and delta[joint].length > 1e-7:
                inverse = binds[slot].reshape(4, 4).T.copy()
                inverse[:3, 3] -= inverse[:3, :3] @ np.asarray(delta[joint])
                binds[slot] = inverse.T.ravel()


def write_vrm(target, model, binary):
    encoded = json.dumps(model, ensure_ascii=False, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    target.write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(encoded) + len(binary))
                       + struct.pack("<I4s", len(encoded), b"JSON") + encoded
                       + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


def build(source, target):
    model, binary = read_vrm(source, SOURCE_SHA)
    model["extensions"]["VRMC_vrm"]["meta"]["version"] = "v01-alpha03"
    deform_hair(model, binary, shape)

    material = model["materials"][13]
    material["emissiveFactor"] = [.235, .271, .505]
    toon = material["extensions"]["VRMC_materials_mtoon"]
    toon["matcapFactor"] = [.35, .39, .60]
    toon["parametricRimColorFactor"] = [.035, .046, .095]

    write_vrm(target, model, binary)


if __name__ == "__main__":
    build(*map(Path, sys.argv[sys.argv.index("--")+1:]))
