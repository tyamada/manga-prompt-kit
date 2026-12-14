"""Package the v111 Cubism export with the v110 controls and motion curves."""
import argparse
import hashlib
from pathlib import Path
from shutil import copy2, copytree
import sys
from zipfile import ZIP_DEFLATED, ZipFile

DEV = Path(__file__).resolve().parents[2]
OLD = "nagi-fullbody-new-art-v3-tracking-v110"
NEW = "nagi-fullbody-new-art-v3-tracking-v111"
sys.path.insert(0, str(DEV / "nagi-fullbody-new-art-v3-tracking-v109/source"))
from package_v109 import read_json, write_json


def package(base, export, runtime):
    runtime.mkdir(parents=True, exist_ok=True)
    model = read_json(base / f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    settings = read_json(base / f"{OLD}.vtube.json")
    settings["Name"] = settings["Name"].removesuffix("110") + "111"
    settings["ModelID"] = hashlib.md5(NEW.encode("ascii"), usedforsecurity=False).hexdigest()
    settings["FileReferences"]["Model"] = f"{NEW}.model3.json"
    write_json(runtime / f"{NEW}.model3.json", model)
    write_json(runtime / f"{NEW}.vtube.json", settings)
    copy2(export / f"{NEW}.moc3", runtime)
    for texture in model["FileReferences"]["Textures"]:
        copy2(export / texture, runtime)
    for folder in ("expressions", "motions"):
        copytree(base / folder, runtime / folder, dirs_exist_ok=True)
    copy2(base / "LICENSE.md", runtime)
    with ZipFile(export / f"{NEW}-VTS.zip", "w", ZIP_DEFLATED) as archive:
        for entry in sorted(runtime.rglob("*")):
            if entry.is_file():
                archive.write(entry, Path(NEW) / entry.relative_to(runtime))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "export", "runtime"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    package(args.base, args.export, args.runtime)
