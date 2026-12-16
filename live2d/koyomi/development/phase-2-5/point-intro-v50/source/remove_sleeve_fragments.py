"""Remove two detached skirt-height islands from the fist-rise atlas."""
import argparse
import ctypes as C
import json
from pathlib import Path
import shutil
from uuid import NAMESPACE_URL, uuid5

import cv2
import numpy as np
from PIL import Image

from audit_transition import MOTION
import point_frame_review as review

NAME = "koyomi-point-intro-v50"
CELS = {
    360: ("FistArmArt42", (80, 433, 31, 55)),
    361: ("FistArmArt43", (97, 515, 15, 56)),
}


def remove_island(tile, expected_box):
    _, labels, stats, _ = cv2.connectedComponentsWithStats((tile[...,3]>0).astype(np.uint8))
    indices = [i for i, row in enumerate(stats[1:], 1)
               if tuple(int(v) for v in row[:4]) == expected_box]
    island, = indices
    body = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    assert island != body and stats[island,cv2.CC_STAT_TOP] > stats[body,cv2.CC_STAT_HEIGHT] + 150
    result = tile.copy()
    result[...,3][labels==island] = 0
    assert np.array_equal(result[labels!=island],tile[labels!=island])
    return result, int(stats[island,cv2.CC_STAT_AREA])


def build(adapter, baseline, output, assets):
    core = review.load_core(adapter)
    model = core.Model(baseline)
    curves = review.motion(core, baseline/MOTION)
    shutil.copytree(baseline, output)
    assets.mkdir()
    entry, = output.glob("*.model3.json")
    spec = json.loads(entry.read_text())
    refs = spec["FileReferences"]
    atlases, records = {}, []
    for frame, (cel, expected_box) in CELS.items():
        i = model.names.index(cel)
        pose = {key: curve(frame/60) for key, curve in curves.items()}
        model.update(pose)
        assert model.opac[i] > .99
        _, uv, _ = model.meshes[i]
        x,y = np.rint(uv.min(axis=0)+.5).astype(int)
        w,h = np.rint(np.ptp(uv,axis=0)).astype(int)
        atlas_index = core.ptr("GetDrawableTextureIndices", C.c_int)(model.model)[i]
        texture = output/refs["Textures"][atlas_index]
        if texture not in atlases:
            atlases[texture] = Image.open(texture).convert("RGBA")
        atlas = atlases[texture]
        rect = (int(x),int(y),int(x+w),int(y+h))
        old = np.asarray(atlas.crop(rect))
        result, removed = remove_island(old, expected_box)
        Image.fromarray(old).save(assets/f"{cel}-v49.png")
        adjusted = Image.fromarray(result)
        adjusted.save(assets/f"{cel}-v50.png")
        atlas.paste(adjusted,(int(x),int(y)))
        records.append(dict(frame=frame,timeSec=frame/60,cel=cel,texture=texture.name,
                            rect=rect,fragmentBoxInTile=expected_box,removedAlphaPixels=removed))
    for texture, atlas in atlases.items():
        atlas.save(texture)
    for key, ext in (("Moc","moc3"),("DisplayInfo","cdi3.json")):
        name = f"{NAME}.{ext}"
        (output/refs[key]).rename(output/name)
        refs[key] = name
    entry.unlink()
    (output/f"{NAME}.model3.json").write_text(json.dumps(spec,ensure_ascii=False)+"\n")
    config, = output.glob("*.vtube.json")
    data = json.loads(config.read_text())
    config.unlink()
    data["FileReferences"]["Model"] = f"{NAME}.model3.json"
    data.update(Name="小坂こよみ 自己紹介 v50",ModelFolder=output.name,
                ModelID=uuid5(NAMESPACE_URL,NAME).hex)
    (output/f"{NAME}.vtube.json").write_text(json.dumps(data,ensure_ascii=False)+"\n")
    (assets/"removed-fragments.json").write_text(json.dumps(records,indent=2)+"\n")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ("adapter","baseline","output","assets"):
        cli.add_argument(field,type=Path)
    build(**vars(cli.parse_args()))
