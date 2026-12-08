"""Package the exported rig together with the Cubism motions and VTube Studio settings."""
import json
from pathlib import Path
import shutil
import sys
import uuid

DEVELOPMENT = Path(__file__).resolve().parents[1]
BASE = "kurumi-illustration-v9"
NAME = "kurumi-illustration-v10"
BASE_RUNTIME = DEVELOPMENT.parent / "illustration-fullbody-v9" / "runtime" / BASE
RUNTIME = DEVELOPMENT / "runtime" / NAME
POSE = "ParamKurumiPoseArt"
EXPRESSION = "ParamKurumiExpressionArt"
MOTIONS = (
    ("Guts Pose", "art-guts", ((0, 5), (.20, 1), (.37, 2), (.54, 3),
                              (1.15, 2), (1.33, 1), (1.52, 5), (1.80, 0), (1.95, 0))),
    ("Idle Weight Shift", "art-idle-shift", ((0, 5), (.30, 12), (.45, 11), (.60, 10), (.78, 4),
                                          (1.60, 10), (1.75, 11), (1.90, 12), (2.08, 5),
                                          (2.35, 13), (2.50, 14), (2.65, 15), (2.80, 6),
                                          (3.62, 15), (3.77, 14), (3.92, 13), (4.10, 5),
                                          (4.60, 0), (4.75, 0))),
    ("Smiling Greeting", "art-greeting", ((0, 5), (.22, 7), (.45, 8), (1.12, 9),
                                          (1.44, 5), (1.68, 0), (1.83, 0))),
)
EXPRESSIONS = (("Neutral", "neutral"), ("Smile", "smile"), ("Laugh", "laugh"),
               ("Smug", "smug"), ("Surprise", "surprise"), ("Worried", "worried"))


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def motion(points):
    segments = list(points[0])
    for time, value in points[1:]:
        segments.extend((2, time, value))
    return {"Version": 3, "Meta": {
        "Duration": points[-1][0], "Fps": 30, "Loop": False, "AreBeziersRestricted": True,
        "CurveCount": 1, "TotalSegmentCount": len(points) - 1, "TotalPointCount": len(points),
        "UserDataCount": 0, "UserDataSize": 0,
    }, "Curves": [{"Target": "Parameter", "Id": POSE, "Segments": segments}]}


def hotkey(template, label, filename):
    return template | {"Name": label, "File": filename,
                       "HotkeyID": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{NAME}/{filename}"))}


def main(build):
    RUNTIME.mkdir(parents=True, exist_ok=True)
    for folder in ("motions", "expressions"):
        shutil.copytree(BASE_RUNTIME / folder, RUNTIME / folder, dirs_exist_ok=True)
    for filename in ("LICENSE.md", "kurumi-icon.png"):
        shutil.copyfile(BASE_RUNTIME / filename, RUNTIME / filename)
    (RUNTIME / "textures").mkdir(exist_ok=True)
    textures = sorted(build.glob("texture_*.png"), key=lambda path: int(path.stem.split("_")[-1]))
    for path in textures:
        shutil.copyfile(path, RUNTIME / "textures" / path.name)
    for ext in ("moc3", "cdi3.json"):
        shutil.copyfile(build / f"{NAME}.{ext}", RUNTIME / f"{NAME}.{ext}")
    shutil.copyfile(build / f"{NAME}.cmo3", DEVELOPMENT / "source" / f"{NAME}.cmo3")
    shutil.copyfile(build / "cels.tsv", DEVELOPMENT / "source" / "cel-registration.tsv")

    model = read(BASE_RUNTIME / f"{BASE}.model3.json")
    model["FileReferences"].update({
        "Moc": f"{NAME}.moc3", "DisplayInfo": f"{NAME}.cdi3.json",
        "Textures": [f"textures/{path.name}" for path in textures],
    })
    settings = read(BASE_RUNTIME / f"{BASE}.vtube.json")
    settings["Name"] = NAME
    settings["ModelID"] = uuid.uuid5(uuid.NAMESPACE_URL, f"manga-prompt-kit/{NAME}").hex
    settings["FileReferences"]["Model"] = f"{NAME}.model3.json"
    settings["SavedActiveExpressions"] = []
    animation_template = next(key for key in settings["Hotkeys"] if key["Name"] == "Wave")
    expression_template = next(key for key in settings["Hotkeys"] if key["Name"] == "Smug")
    for label, stem, points in MOTIONS:
        filename = f"{stem}.motion3.json"
        write(RUNTIME / "motions" / filename, motion(points))
        model["FileReferences"]["Motions"][stem] = [
            {"File": f"motions/{filename}", "FadeInTime": 0, "FadeOutTime": 0}
        ]
        settings["Hotkeys"].append(hotkey(animation_template, label, filename))
    for number, (label, stem) in enumerate(EXPRESSIONS, 1):
        filename = f"art-{stem}.exp3.json"
        write(RUNTIME / "expressions" / filename, {
            "Type": "Live2D Expression", "FadeInTime": 0, "FadeOutTime": 0,
            "Parameters": [{"Id": EXPRESSION, "Value": number, "Blend": "Overwrite"}],
        })
        model["FileReferences"].setdefault("Expressions", []).append(
            {"Name": f"Art {label}", "File": f"expressions/{filename}"}
        )
        settings["Hotkeys"].append(hotkey(expression_template, f"Art {label}", filename))
    write(RUNTIME / f"{NAME}.model3.json", model)
    write(RUNTIME / f"{NAME}.vtube.json", settings)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
