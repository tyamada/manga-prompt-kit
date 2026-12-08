"""Build the v38 bow rig and SDK 5.0 delivery ZIP."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid
from zipfile import ZIP_DEFLATED, ZipFile

VERSION = "kurumi-illustration-v38"
BASE_VERSION = "kurumi-illustration-v37"
DEVELOPMENT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def package(base, exported, output):
    reference = base / "runtime" / BASE_VERSION
    runtime = output / "runtime" / VERSION
    runtime.mkdir(parents=True, exist_ok=True)
    for folder in ("motions", "expressions"):
        shutil.copytree(reference / folder, runtime / folder, dirs_exist_ok=True)
    for file in ("LICENSE.md", "kurumi-icon.png"):
        shutil.copy2(reference / file, runtime)
    for ext in ("moc3", "cdi3.json"):
        shutil.copy2(exported / f"{VERSION}.{ext}", runtime)
    (output / "source").mkdir(exist_ok=True)
    with ZipFile(output / "source" / f"{VERSION}-cmo3.zip", "w", compression=ZIP_DEFLATED) as archive:
        archive.write(exported / f"{VERSION}.cmo3", f"{VERSION}.cmo3")

    model = read(reference / f"{BASE_VERSION}.model3.json")
    files = model["FileReferences"]
    files.update(Moc=f"{VERSION}.moc3", DisplayInfo=f"{VERSION}.cdi3.json")
    (runtime / "textures").mkdir(exist_ok=True)
    textures = sorted(exported.glob("texture_*.png"), key=lambda p: int(p.stem.split("_")[-1]))
    files["Textures"] = [f"textures/{p.name}" for p in textures]
    for item in textures:
        shutil.copy2(item, runtime / "textures")

    settings = read(reference / f"{BASE_VERSION}.vtube.json")
    settings["Name"] = VERSION
    settings["ModelID"] = uuid.uuid5(uuid.NAMESPACE_URL, f"manga-prompt-kit/{VERSION}").hex
    settings["FileReferences"]["Model"] = f"{VERSION}.model3.json"
    settings["SavedActiveExpressions"] = []
    write(runtime / f"{VERSION}.model3.json", model)
    write(runtime / f"{VERSION}.vtube.json", settings)
    with ZipFile(output / f"{VERSION}-sdk50.zip", "w", compression=ZIP_DEFLATED) as archive:
        for path in sorted(runtime.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(runtime.parent))
        if archive.testzip() is not None:
            raise ValueError("SDK package failed ZIP verification")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", type=Path, default=DEVELOPMENT.parent / "illustration-fullbody-v37")
    parser.add_argument("--output", type=Path, default=DEVELOPMENT)
    parser.add_argument("--cubism", type=Path, default=Path("/Applications/Live2D Cubism 5.3"))
    parser.add_argument("--java", default="java")
    args = parser.parse_args()
    resources = args.cubism.resolve() / "res"
    source = Path(__file__).parent
    with tempfile.TemporaryDirectory(prefix="kurumi-bow-") as build:
        helper = DEVELOPMENT.parent / "illustration-fullbody-v2/source/KurumiCels.java"
        helper_source = Path(build) / helper.name
        helper_source.write_text("package kurumi.yaw;\n" + helper.read_text())
        with ZipFile(args.base / "source" / f"{BASE_VERSION}-cmo3.zip") as archive:
            source_model = Path(build) / f"{BASE_VERSION}.cmo3"
            source_model.write_bytes(archive.read(source_model.name))
        compiler = str(Path(args.java).with_name("javac"))
        subprocess.run([compiler, "-cp", f"{resources}/*", "-d", build, str(helper_source),
                        str(source / "KurumiMotionSeams.java")], check=True)
        subprocess.run([args.java, "-Djava.awt.headless=true", f"-Djava.library.path={resources}",
                        "-cp", f"{resources}/*:{build}", "kurumi.yaw.KurumiMotionSeams",
                        str(source_model)], cwd=build, check=True)
        package(args.base, Path(build), args.output)


if __name__ == "__main__":
    main()
