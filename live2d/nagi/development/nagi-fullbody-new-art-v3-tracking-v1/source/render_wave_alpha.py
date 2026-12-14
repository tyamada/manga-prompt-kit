"""Render the greeting against black so the original transparent art can be recovered."""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("work","greeting","cubism","javac"):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    work,greeting,cubism=args.work.resolve(),args.greeting.resolve(),args.cubism.resolve()
    work.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parents[2]
    renderer=root/"nagi-fullbody-new-art-v1/source/RenderComparison.java"
    source=renderer.read_text(encoding="utf-8").replace("class RenderComparison","class RenderBlack")
    java=work/"RenderBlack.java"
    java.write_text(source.replace("0xfff4f5f8","0xff000000"),encoding="utf-8")
    library=cubism/"lib/Live2DCubismCore.jar"
    subprocess.run([str(args.javac),"--release","17","-cp",str(library),"-d",str(work),str(java)],check=True)
    parameters=json.loads((greeting/"frame-info.json").read_text(encoding="utf-8"))["parameters"]
    textures=",".join(map(str,sorted(greeting.glob("texture_*.png"))))
    with (work/"greeting-black.rgb").open("wb") as output:
        subprocess.run([str(cubism/"jre/bin/java.exe"),f"-Djava.library.path={cubism/'dll64'}",
                        "-cp",f"{work};{library}","RenderBlack",str(greeting/"greeting.moc3"),
                        textures,str(greeting/"frames.csv"),",".join(parameters)],
                       stdout=output,check=True)


if __name__=="__main__":
    main()
