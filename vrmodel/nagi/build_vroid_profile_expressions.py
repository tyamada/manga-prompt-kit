"""Build Nagi's three custom VRM expressions from the alpha08 VRM."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct

SOURCE_SHA = "2b90abb2fb77652b805c7bf7a8d9e0c40568b295e614be5f615f5528eba3c30c"
EXPRESSIONS = {
    "nagiInterest": {"Nagi_Brow_Interest": .86, "Fcl_MTH_Up": .42},
    "nagiSerious": {"Fcl_BRW_Angry": .52, "Fcl_MTH_Down": .10},
    "nagiQuestioning": {"Nagi_Brow_Question": 1, "Fcl_MTH_Surprised": .33},
}


def build(source, output):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Expected the exact Nagi v01-alpha08 VRM")
    size, = struct.unpack_from("<I", raw, 12)
    doc = json.loads(raw[20:20 + size])
    binary = bytearray(raw[28 + size:])
    vrm = doc["extensions"]["VRMC_vrm"]
    node = vrm["expressions"]["preset"]["aa"]["morphTargetBinds"][0]["node"]
    face = doc["meshes"][doc["nodes"][node]["mesh"]]
    names = face["extras"]["targetNames"]
    primitives = face["primitives"]
    brow_index = names.index("Fcl_BRW_Surprised")
    brow = primitives[0]["targets"][brow_index]
    position = primitives[0]["attributes"]["POSITION"]
    assert all(p["attributes"]["POSITION"] == position and
               p["targets"][brow_index] == brow for p in primitives)

    def vectors(index):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        assert accessor["componentType"] == 5126 and accessor["type"] == "VEC3"
        offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        stride = view.get("byteStride", 12)
        return [struct.unpack_from("<3f", binary, offset + stride * i)
                for i in range(accessor["count"])]

    def append_vectors(values):
        packed = b"".join(struct.pack("<3f", *value) for value in values)
        view = len(doc["bufferViews"])
        doc["bufferViews"].append(
            {"buffer": 0, "byteOffset": len(binary), "byteLength": len(packed), "target": 34962}
        )
        binary.extend(packed)
        index = len(doc["accessors"])
        bounds = list(zip(*struct.iter_unpack("<3f", packed)))
        doc["accessors"].append(
            {"bufferView": view, "componentType": 5126, "count": len(values), "type": "VEC3",
             "min": list(map(min, bounds)), "max": list(map(max, bounds))}
        )
        return index

    positions = vectors(position)
    for name, side, opposite in (("Nagi_Brow_Interest", -1, .14),
                                 ("Nagi_Brow_Question", 1, .04)):
        factors = [opposite + (1 - opposite) * min(1, max(0, .5 + side*x/.022))
                   for x, _, _ in positions]
        target = {channel: append_vectors([tuple(v * f for v in delta)
                                           for delta, f in zip(vectors(index), factors, strict=True)])
                  for channel, index in brow.items()}
        for primitive in primitives:
            primitive["targets"].append(target)
        names.append(name)
        if "weights" in face:
            face["weights"].append(0)
        for instance in doc["nodes"]:
            if instance.get("mesh") == doc["nodes"][node]["mesh"] and "weights" in instance:
                instance["weights"].append(0)

    for name, weights in EXPRESSIONS.items():
        vrm["expressions"].setdefault("custom", {})[name] = {
            "morphTargetBinds": [{"node": node, "index": names.index(key), "weight": weight}
                                 for key, weight in weights.items()],
            "isBinary": False, "overrideBlink": "none", "overrideLookAt": "none",
            "overrideMouth": "none",
        }
    vrm["meta"]["version"] = "v01-alpha09"
    doc["buffers"][0]["byteLength"] = len(binary)
    encoded = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    encoded += b" " * (-len(encoded) % 4)
    header = struct.pack("<4sIII4s", b"glTF", 2, 28 + len(encoded) + len(binary),
                         len(encoded), b"JSON")
    output.write_bytes(header + encoded + struct.pack("<I4s", len(binary), b"BIN\0") + binary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    build(**vars(parser.parse_args()))
