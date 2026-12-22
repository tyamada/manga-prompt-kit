from pathlib import Path
import csv

from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer

ROOT = Path(__file__).resolve().parent
PARTS = ROOT / "parts"


def main():
    doc=PSDImage.new("RGBA",(512,1024),(0,0,0,0))
    with (PARTS/"layers.csv").open() as file:
        rows=sorted(csv.reader(file),key=lambda row:int(row[2]))
    hidden={row[0] for row in rows if row[0].startswith("Hand") and row[0]!="HandRest"}
    for name,_,_,x,y,_,_ in rows:
        with Image.open(PARTS/(name+".png")) as source:
            layer=PixelLayer.frompil(source.convert("RGBA"),doc,name=name,top=int(y),left=int(x))
            layer.visible=name not in hidden
    out=ROOT/"sumire-3d-bone-v1.psd"
    doc.save(out)
    reopened=PSDImage.open(out)
    assert len(reopened)==len(rows) and reopened.size==(512,1024)
    assert {layer.name for layer in reopened if not layer.visible}==hidden

if __name__=="__main__":
    main()
