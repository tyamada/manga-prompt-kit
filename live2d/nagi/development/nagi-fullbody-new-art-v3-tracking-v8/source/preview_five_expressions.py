"""Render a fixed-camera contact sheet from the v8 runtime expressions."""
import argparse
import json
from pathlib import Path
import sys

from PIL import Image,ImageDraw

ROOT=Path(__file__).resolve().parents[1]
AUDIT=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v5-art-audit")
sys.path.insert(0,str(AUDIT))
from compare_originals import BG,label,tracking

ANGLES=(-16,-8,0,8,16)
CAPTIONS=("画面左・大","画面左・小","正面","画面右・小","画面右・大")


def render_expressions(work, cubism):
    runtime=ROOT/"runtime"
    model=json.loads(next(runtime.glob("*.model3.json")).read_text(encoding="utf-8"))
    expressions=[("通常顔",{})]
    for entry in model["FileReferences"]["Expressions"]:
        preset=json.loads((runtime/entry["File"]).read_text(encoding="utf-8"))
        controls={param["Id"]:param["Value"] for param in preset["Parameters"]}
        expressions.append((entry["Name"],controls))
    rows=[tracking.row(ParamAngleX=x,**values) for _,values in expressions for x in ANGLES]
    frames=tracking.render(runtime,rows,work,work,cubism,"v8-five-angle-expressions")
    return expressions, frames


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    expressions, frames = render_expressions(args.work.resolve(), args.cubism)
    xstep,ystep=252,315
    canvas=Image.new("RGB",(xstep*5+20,ystep*len(expressions)+105),BG)
    draw=ImageDraw.Draw(canvas)
    label(draw,15,7,"瀬尾凪　試作v8の表情　5方向",27)
    for i,(caption,angle) in enumerate(zip(CAPTIONS,ANGLES,strict=True)):
        label(draw,18+i*xstep,47,f"{caption}  {angle:+d}°",19)
    for j,(name,_) in enumerate(expressions):
        y=77+j*ystep
        label(draw,15,y+3,name,17)
        for i in range(len(ANGLES)):
            im=Image.fromarray(frames[j*5+i]).crop((217,42,424,278)).resize((240,274),Image.Resampling.LANCZOS)
            canvas.paste(im,(15+xstep*i,y+28))
    label(draw,16,canvas.height-23,"瀬尾凪 / こまいろ日和 / CC BY 4.0",13)
    canvas.save(ROOT/"preview"/"five-angle-expressions.png",optimize=True)


if __name__=="__main__":
    main()
