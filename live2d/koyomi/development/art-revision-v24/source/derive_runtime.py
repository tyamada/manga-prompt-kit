"""Copy the v23 runtime and replace the model with the draw-order fix."""
import json
from pathlib import Path
import shutil
import sys
from uuid import NAMESPACE_URL, uuid5


def write(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


source, build, target = map(Path, sys.argv[1:])
prior, name = "koyomi-art-revision-v23", "koyomi-art-revision-v24"
shutil.copytree(source, target)
for suffix in (".model3.json", ".vtube.json"):
    (target / (prior + suffix)).rename(target / (name + suffix))
for suffix in (".cdi3.json", ".moc3"):
    (target / (prior + suffix)).unlink()
    shutil.copy2(build / (name + suffix), target / (name + suffix))
for texture in (target / "textures").glob("*.png"):
    if texture.read_bytes() != (build / texture.name).read_bytes():
        raise RuntimeError(f"Unexpected atlas change: {texture.name}")

model_path = target / (name + ".model3.json")
model_doc = json.loads(model_path.read_text())
model_doc["FileReferences"].update(Moc=name + ".moc3", DisplayInfo=name + ".cdi3.json")
write(model_path, model_doc)

settings_path = target / (name + ".vtube.json")
settings = json.loads(settings_path.read_text())
settings.update(Name=name, ModelID=uuid5(NAMESPACE_URL, name).hex)
settings["FileReferences"]["Model"] = model_path.name
for hotkey in settings["Hotkeys"]:
    hotkey["HotkeyID"] = uuid5(NAMESPACE_URL, f"{name}/{hotkey['Name']}").hex
write(settings_path, settings)
