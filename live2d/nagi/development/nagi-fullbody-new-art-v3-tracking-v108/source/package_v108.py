"""Create a separate VTube Studio runtime with a full-body startup framing."""
import argparse
import hashlib
import json
from pathlib import Path
from shutil import copy2
from zipfile import ZIP_DEFLATED, ZipFile

OLD = "nagi-fullbody-new-art-v3-tracking-v107"
NEW = "nagi-fullbody-new-art-v3-tracking-v108"
STARTUP_SCALE = .78


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")


def package(previous, output, archives):
    output.mkdir(parents=True,exist_ok=True)
    archives.mkdir(parents=True,exist_ok=True)
    for asset in sorted(previous.rglob("*")):
        if not asset.is_file() or asset.name in (f"{OLD}.model3.json",f"{OLD}.vtube.json"):
            continue
        relative = asset.relative_to(previous)
        if relative.name == f"{OLD}.moc3":
            relative = relative.with_name(f"{NEW}.moc3")
        destination = output/relative
        destination.parent.mkdir(parents=True,exist_ok=True)
        copy2(asset,destination)

    model = read_json(previous/f"{OLD}.model3.json")
    model["FileReferences"]["Moc"] = f"{NEW}.moc3"
    write_json(output/f"{NEW}.model3.json",model)
    config = read_json(previous/f"{OLD}.vtube.json")
    config["Name"] = config["Name"].removesuffix("107")+"108"
    config["ModelID"] = hashlib.md5(NEW.encode("ascii"),usedforsecurity=False).hexdigest()
    config["ModelFolder"] = "<VTS_MODEL_BASE_PATH_PLACEHOLDER>"
    config["FileReferences"]["Model"] = f"{NEW}.model3.json"
    scale = config["SavedModelPosition"]["Scale"]
    scale.update(x=STARTUP_SCALE,y=STARTUP_SCALE)
    write_json(output/f"{NEW}.vtube.json",config)

    with ZipFile(archives/f"{NEW}-VTS.zip","w",ZIP_DEFLATED) as zip_file:
        for file in sorted(output.rglob("*")):
            if file.is_file():
                zip_file.write(file,Path(NEW)/file.relative_to(output))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous_runtime",type=Path)
    parser.add_argument("runtime",type=Path)
    parser.add_argument("archives",type=Path)
    args = parser.parse_args()
    package(args.previous_runtime,args.runtime,args.archives)
