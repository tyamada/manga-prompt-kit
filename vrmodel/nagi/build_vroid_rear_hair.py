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


def deform_hair(model, binary, shape, *, chain_root=None, material_index=13, spring_names=("Hair",)):
    def vectors(index, columns, dtype="<f4"):
        info = model["accessors"][index]
        view = model["bufferViews"][info["bufferView"]]
        offset = view.get("byteOffset", 0) + info.get("byteOffset", 0)
        width = np.dtype(dtype).itemsize
        return np.ndarray((info["count"], columns), dtype, binary, offset,
                          (view.get("byteStride", columns * width), width))

    primitives = [(index, primitive)
                  for index, mesh in enumerate(model["meshes"])
                  for primitive in mesh["primitives"] if primitive["material"] == material_index]
    if not primitives:
        raise ValueError(f"No mesh primitives use material {material_index}")
    nodes = model["nodes"]
    hair_chains = [spring["joints"] for spring in model["extensions"]["VRMC_springBone"]["springs"]
                   if spring.get("name") in spring_names]
    if chain_root is not None:
        hair_chains = [chain for chain in hair_chains if nodes[chain[0]["node"]]["name"] == chain_root]
        if len(hair_chains) != 1:
            raise ValueError(f"Expected a single hair chain rooted at {chain_root}")
    joint_ids = {joint["node"] for chain in hair_chains for joint in chain}
    for mesh_index, hair in primitives:
        positions_index = hair["attributes"]["POSITION"]
        positions = vectors(positions_index, 3)
        original = positions.astype(np.float64)
        mask = slice(None)
        apply_shape = shape
        if chain_root is not None:
            mesh_node, = [node for node in nodes if node.get("mesh") == mesh_index]
            slots = [index for index, joint in enumerate(model["skins"][mesh_node["skin"]]["joints"])
                     if joint in joint_ids]
            joints = vectors(hair["attributes"]["JOINTS_0"], 4, "<u2")
            weights = vectors(hair["attributes"]["WEIGHTS_0"], 4)
            influence = (np.isin(joints, slots) * weights).sum(axis=1)
            mask = influence > 0
            weight = influence[mask, None]

            def apply_shape(points):
                return points + weight * (shape(points) - points)

        original = original[mask]
        positions[mask] = apply_shape(original)
        normals = vectors(hair["attributes"]["NORMAL"], 3)
        # Map each normal by the inverse transpose of the local deformation.
        axes = np.eye(3) * 1e-5
        jacobian = np.stack([(apply_shape(original + axis) - apply_shape(original - axis)) / 2e-5
                             for axis in axes], axis=2)
        transformed = np.linalg.solve(jacobian.transpose(0, 2, 1), normals[mask].copy()[..., None])[..., 0]
        normals[mask] = transformed / np.linalg.norm(transformed, axis=1)[:, None]
        model["accessors"][positions_index].update(min=positions.min(axis=0).tolist(),
                                                    max=positions.max(axis=0).tolist())

    parent = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}

    @cache
    def rest(index):
        node = nodes[index]
        x, y, z, w = node.get("rotation", [0, 0, 0, 1])
        local = Matrix.LocRotScale(Vector(node.get("translation", [0, 0, 0])),
                                   Quaternion((w, x, y, z)),
                                   Vector(node.get("scale", [1, 1, 1])))
        return rest(parent[index]) @ local if index in parent else local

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
        binds = vectors(skin["inverseBindMatrices"], 16)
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
