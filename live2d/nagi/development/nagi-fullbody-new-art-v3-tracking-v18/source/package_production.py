"""Collect the saved v18 originals, Cubism inputs and tested delivery files."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT.parent
NAME=ROOT.name
SHAPES=("idle",*(f"{move}-{i:02}" for move in ("wave","explain","bow","shift") for i in range(1,5)))
WORK_TABLES=("sprites","placements","art-face-keys","ear-keys","head-landmarks",
             "head-warp","uniform-keys","turn-features","turn-plates")
FACE_TEXTURES=(
    "Lip","EarOpening","ArtRound","SpeechInterior","SpeechLowerLip","SpeechTongue","SpeechUpperLip",
    *(f"ArtNose{i}" for i in range(5)),
    *(f"{name}{side}" for side in "LR" for name in ("Blink","Brow","Ear","EyeLower","Iris","Lash","Sclera")),
)


def sha(path):
    ex=hashlib.sha256()
    with path.open("rb") as stream:
        for b in iter(lambda:stream.read(1024*1024),b""):
            ex.update(b)
    return ex.hexdigest()


def verify_vts(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError("VTube Studio ZIP has a bad member.")
        root=NAME+"/"
        config=json.loads(z.read(root+NAME+".vtube.json"))
        model=json.loads(z.read(root+NAME+".model3.json"))
        ref=model["FileReferences"]
        names=[ref["Moc"],*ref["Textures"],
               *(e["File"] for e in ref["Expressions"]),
               *(m["File"] for group in ref["Motions"].values() for m in group)]
        manifest=set(z.namelist())
        if any(root+f not in manifest for f in names):
            raise ValueError("A model reference is absent from the ZIP.")
        if config["FileReferences"]["Model"]!=NAME+".model3.json":
            raise ValueError("Incorrect VTube Studio model reference.")
        if not config["Name"].endswith("v18"):
            raise ValueError("Incorrect display version.")
        return {"name":config["Name"],"model_id":config["ModelID"],"files":len(manifest)}


def inputs(work):
    required=list(FACE_TEXTURES)
    required.extend(line.split(",")[0] for line in (work/"sprites.csv").read_text().splitlines())
    required.extend(f"Turn{part}{line.split(',')[0]}" for part in ("Head","Fringe")
                    for line in (work/"turn-plates.csv").read_text().splitlines())
    return ["TrackingModel.java",*[f"{name}.csv" for name in WORK_TABLES],
            *[name+".png" for name in sorted(set(required))]]


def package(work,output):
    vts=work/f"{NAME}-VTS.zip"
    contents=verify_vts(vts)
    originals=DEV/"nagi-fullbody-new-art-v3"
    psd=DEV/"nagi-fullbody-new-art-v3-parts"
    refs=ROOT.with_name(NAME.removesuffix("18")+"13")
    browser_art=DEV/"nagi-fullbody-new-art-v3-expression-art-v2"
    check=ROOT/"verification/fullbody"
    direct={
        "BUILD.md":check/"BUILD.md",
        "LICENSE.md":ROOT/"runtime/LICENSE.md",
        "history/v18.md":ROOT/"README.md",
        "history/nagi-production.md":DEV.parent/"docs/production.md",
        "editing/"+NAME+".cmo3":work/(NAME+".cmo3"),
        "runtime/"+vts.name:vts,
        "originals/fullbody/measurements.json":originals/"measurements.json",
        "originals/fullbody/README.md":originals/"README.md",
        "originals/parts/README.md":psd/"README.md",
        "originals/parts/verification.json":psd/"verification.json",
        "source/record_vts_inputs.py":ROOT/"source/record_vts_inputs.py",
        "verification/verify_fullbody.py":ROOT/"source/verify_fullbody.py",
        "build/build-inputs.ps1":ROOT/"source/build-inputs.ps1",
        "build/BuildNagi.java":DEV/"nagi-fullbody-new-art-v1/source/BuildNagi.java",
        "build/RenderComparison.java":DEV/"nagi-fullbody-new-art-v1/source/RenderComparison.java",
        "build/NagiV3GreetingRig.java":DEV/"nagi-fullbody-new-art-v3-greeting-rig-v8/source/NagiV3GreetingRig.java",
        "build/VerifyTurn.java":ROOT.with_name(NAME.removesuffix("18")+"14")/"source/VerifyTurn.java",
        "build/prepare_v18.py":ROOT/"source/prepare_v18.py",
    }
    direct.update({f"originals/fullbody/art/{name}.png":originals/"art"/f"{name}.png" for name in SHAPES})
    direct.update({f"originals/parts/psd/{name}.psd":psd/"psd"/f"{name}.psd" for name in SHAPES})
    direct.update({"build/inputs/"+f:work/f for f in inputs(work)})
    for base,archive_path in ((refs/"art","originals/mid-angle"),
                              (browser_art/"art","originals/expression-v2"),
                              (ROOT/"preview","verification/collar"),
                              (check,"verification/fullbody")):
        for f in base.rglob("*"):
            if f.is_file() and f.name!="archive-check.json" and f.suffix.lower() in (".png",".jpg",".json",".csv",".mp4"):
                direct[archive_path+"/"+f.relative_to(base).as_posix()]=f

    for file in direct.values():
        if not file.is_file():
            raise FileNotFoundError(file)
    if output.exists():
        raise FileExistsError(output)
    manifest=[]
    with zipfile.ZipFile(output,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for name,src in sorted(direct.items()):
            code=sha(src)
            manifest.append(f"{code}  {name}")
            compression=zipfile.ZIP_STORED if src.suffix.lower() in (".png",".jpg",".zip",".mp4") else None
            z.write(src,name,compress_type=compression)
        index = """# 瀬尾凪 全身原画v3 表情・追従 v18 制作データ

- [原画17枚](originals/fullbody/art/)・[パーツ分けPSD17枚](originals/parts/psd/)
- [顔の参照原画](originals/expression-v2/)・[中間角度の原画と分割素材](originals/mid-angle/)
- [Cubism編集原本](editing/)・[VTube Studio用 SDK 5.0 ZIP](runtime/)
- [全身動作の比較動画](verification/fullbody/v18-fullbody-comparison.mp4)・[各段階の比較画像](verification/fullbody/v18-motion-checkpoints.jpg)
- [Cubism Coreの記録](verification/fullbody/core-results.json)・[Mac実機の未確認項目と確認手順](verification/fullbody/README.md)
- [再生成手順](BUILD.md)・[制作履歴](history/)・[ハッシュ](SHA256SUMS)・[利用条件](LICENSE.md)

瀬尾凪 / こまいろ日和 / CC BY 4.0
"""
        report=(check/"README.md").read_text(encoding="utf8")
        report=report.replace("../../README.md","../../history/v18.md")
        report=report.replace("../../../nagi-fullbody-new-art-v3/README.md","../../originals/fullbody/README.md")
        report=report.replace("../../../nagi-fullbody-new-art-v3-parts/README.md","../../originals/parts/README.md")
        report=report.replace("../../../nagi-fullbody-new-art-v3-expression-art-v2/","../../originals/expression-v2/")
        report=report.replace("../../../nagi-fullbody-new-art-v3-tracking-v13/README.md","../../originals/mid-angle/")
        report=report.replace("../../../nagi-fullbody-temple-v17/README.md",
                              "https://github.com/tyamada/manga-prompt-kit/tree/main/live2d/nagi/development/nagi-fullbody-temple-v17")
        report=report.replace("../../../../docs/production.md","../../history/nagi-production.md")
        report=report.replace("../../../../LICENSE.md","../../LICENSE.md")
        for name,value in (("README.md",index),("verification/fullbody/README.md",report)):
            z.writestr(name,value)
            manifest.append(f"{hashlib.sha256(value.encode('utf8')).hexdigest()}  {name}")
        z.writestr("SHA256SUMS","\n".join(manifest)+"\n")
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None or len(z.namelist())!=len(direct)+3:
            raise ValueError("Production archive verification failed.")
    return {"archive_sha256":sha(output),"members":len(direct)+3,"fullbody_originals":len(SHAPES),
            "layered_psd":len(SHAPES),"build_inputs":len(inputs(work)),
            "runtime":contents,"cmo3_sha256":sha(work/(NAME+".cmo3"))}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--report",type=Path)
    args=p.parse_args()
    result=json.dumps(package(args.work,args.output),ensure_ascii=False,indent=2)+"\n"
    if args.report:
        args.report.write_text(result,encoding="utf8")
    else:
        print(result)
