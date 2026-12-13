"""Package the v78 Cubism export with the inherited motions and VTS settings."""

import argparse
import hashlib
import json
from pathlib import Path
from shutil import copy2, copytree
from zipfile import ZIP_DEFLATED, ZipFile


OLD = "nagi-fullbody-new-art-v3-tracking-v77"
NEW = "nagi-fullbody-new-art-v3-tracking-v78"


def package(previous, export, runtime):
    runtime.mkdir(parents=True, exist_ok=True)
    model = json.loads((previous / f"{OLD}.model3.json").read_text(encoding="utf-8"))
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    texture_count = len(list(export.glob("texture_*.png")))
    textures = [f"texture_{i}.png" for i in range(texture_count)]
    if not textures or any(not (export / name).is_file() for name in textures):
        raise ValueError("The Cubism export is missing a contiguous texture page.")
    model["FileReferences"]["Textures"] = textures
    settings = json.loads((previous / f"{OLD}.vtube.json").read_text(encoding="utf-8"))
    settings["Name"] = settings["Name"].removesuffix("77") + "78"
    settings["ModelID"] = hashlib.md5(NEW.encode("ascii"), usedforsecurity=False).hexdigest()
    settings["FileReferences"]["Model"] = f"{NEW}.model3.json"
    for hotkey in settings["Hotkeys"]:
        if hotkey["Triggers"].get("ScreenButton") == 0:
            hotkey["Triggers"]["ScreenButton"] = -1

    for suffix, value in ((".model3.json", model), (".vtube.json", settings)):
        (runtime / f"{NEW}{suffix}").write_text(
            json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
        )
    copy2(export / f"{NEW}.moc3", runtime)
    for texture in model["FileReferences"]["Textures"]:
        copy2(export / texture, runtime)
    for folder in ("expressions", "motions"):
        copytree(previous / folder, runtime / folder, dirs_exist_ok=True)
    think = runtime / "expressions/Think.exp3.json"
    expression = json.loads(think.read_text(encoding="utf-8"))
    expression["Parameters"].append({"Id": "ParamNagiThinking", "Value": 1, "Blend": "Add"})
    think.write_text(json.dumps(expression, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    copy2(previous / "LICENSE.md", runtime)

    with ZipFile(export / f"{NEW}-VTS.zip", "w", ZIP_DEFLATED) as archive:
        for entry in sorted(runtime.rglob("*")):
            if entry.is_file():
                archive.write(entry, Path(NEW) / entry.relative_to(runtime))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous_runtime", type=Path)
    parser.add_argument("export", type=Path)
    parser.add_argument("runtime", type=Path)
    args = parser.parse_args()
    package(args.previous_runtime, args.export, args.runtime)
