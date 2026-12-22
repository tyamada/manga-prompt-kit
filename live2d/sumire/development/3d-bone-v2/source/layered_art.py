"""Compose the newly drawn split artwork into a layered PSD."""
from pathlib import Path
import csv

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

ROOT=Path(__file__).resolve().parent
PLATES=ROOT/"parts"
doc=PSDImage.new("RGBA",(512,1024),(0,0,0,0))
with (PLATES/"layers.csv").open() as f:
    rows=sorted(csv.reader(f),key=lambda r:int(r[2]))
for name,_,_,mode,x,y,_,_ in rows:
    with Image.open(PLATES/(name+".png")) as im:
        layer=PixelLayer.frompil(im.convert("RGBA"),doc,name=name,top=int(y),left=int(x))
        owner=name.removeprefix("HairShell").removeprefix("Digits")
        layer.visible=mode not in {"shade","entry","rise","palm"} and not owner.startswith(("HeadMid","HeadBow"))
path=ROOT/"sumire-3d-bone-v2.psd"
doc.save(path)
check=PSDImage.open(path)
assert len(check)==len(rows) and check.size==(512,1024)
