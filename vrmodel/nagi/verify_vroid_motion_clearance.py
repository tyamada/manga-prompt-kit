"""Measure hair/clothing intersections in a saved Nagi motion scene."""
import argparse
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_hair_clearance import evaluated_surfaces


def measure():
    scene = bpy.context.scene
    rig = next(obj for obj in scene.objects if obj.type == "ARMATURE")
    assert rig.animation_data and rig.animation_data.action
    assert not rig.data.vrm_addon_extension.spring_bone1.enable_animation
    clothes = {"blouse": "_Tops_", "skirt": "_Bottoms_"}
    locks = {"rear": "N00_000_Hair_00", "front": "Nagi | Front locks"}
    body = bpy.data.objects["Body"]
    hair = bpy.data.objects["Hair"]
    frames = range(scene.frame_start, scene.frame_end + 1)
    hits = {f"{lock}/{fabric}": [] for lock in locks for fabric in clothes}
    for frame in frames:
        scene.frame_set(frame)
        clothing = evaluated_surfaces(body, clothes)
        strands = evaluated_surfaces(hair, locks)
        for lock, hair_tree in strands.items():
            for fabric, fabric_tree in clothing.items():
                count = len(hair_tree.overlap(fabric_tree))
                if count:
                    hits[f"{lock}/{fabric}"].append({"frame": frame, "triangle_pairs": count})
    return {
        "blend": Path(bpy.data.filepath).name,
        "blender": bpy.app.version_string,
        "fps": scene.render.fps,
        "frame_start": frames.start,
        "frame_end": frames.stop - 1,
        "frame_count": len(frames),
        "contacts": {
            label: {"contact_frames": len(entries),
                    "peak_triangle_pairs": max((entry["triangle_pairs"] for entry in entries), default=0),
                    "hits": entries}
            for label, entries in hits.items()
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    report = measure()
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: entry["contact_frames"] for key, entry in report["contacts"].items()}))
