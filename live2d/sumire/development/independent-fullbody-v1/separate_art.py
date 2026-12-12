"""Build two layered PSDs from the new artwork, with matching transparent PNG parts."""
import csv
import importlib.util
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from register_art import ART, PHASE, CHECKS, POSES, CANVAS, BASEX, BASELINE, write_table

# Hand-traced visible material on the image-generation sheets. The order
# gives the foreground hand and cuff precedence on their shared seams.
PARTS = {
    "wave-03": {
        "Hand_R": [(291,592),(340,591),(342,627),(333,640),(333,648),(314,648),(313,639),(296,623)],
        "Cuff_R": [(312,639),(335,638),(338,656),(312,659)],
        "ForearmSleeve_R": [(310,650),(335,651),(345,669),(343,691),(329,698),(313,693),(305,673)],
        "UpperSleeve_R": [(350,619),(361,628),(363,651),(352,682),(341,696),(325,694),(330,670),(336,642)],
        "Hand_L": [(442,742),(459,740),(470,771),(467,790),(447,790)],
        "Cuff_L": [(438,729),(458,725),(461,744),(445,750)],
        "ForearmSleeve_L": [(427,670),(437,675),(454,703),(461,729),(440,741),(429,718),(421,689)],
        "UpperSleeve_L": [(412,621),(425,622),(433,642),(441,674),(430,691),(418,668),(415,648)],
        "HeadHairFace": [(331,519),(439,519),(439,601),(423,615),(397,619),(388,611),(368,619),(335,612)],
        "NeckCollarRibbon": [(359,607),(405,605),(415,627),(406,656),(385,671),(363,657),(352,628)],
        "Waistband": [(344,705),(419,705),(429,727),(338,730)],
        "Skirt": [(338,722),(428,722),(447,772),(443,783),(417,791),(384,792),(350,788),(326,776)],
        "Shoes": [(342,965),(428,965),(428,1013),(342,1013)],
        "Leg_R": [(337,780),(384,781),(385,966),(341,966)],
        "Leg_L": [(384,781),(435,780),(433,966),(385,966)],
    },
    "palm-03": {
        "Hand_R": [(59,1013),(135,1012),(136,1049),(59,1056)],
        "Cuff_R": [(130,1018),(148,1021),(153,1047),(134,1051)],
        "ForearmSleeve_R": [(147,1019),(174,1009),(193,1009),(205,1025),(204,1045),(173,1055),(148,1054)],
        "UpperSleeve_R": [(195,925),(217,918),(220,946),(211,982),(205,1028),(178,1031),(171,1016),(180,983)],
        "Hand_L": [(336,1110),(354,1108),(368,1147),(369,1176),(347,1180)],
        "Cuff_L": [(324,1094),(349,1091),(359,1114),(337,1120)],
        "ForearmSleeve_L": [(313,1034),(326,1030),(348,1080),(357,1099),(331,1108),(315,1086),(310,1060)],
        "UpperSleeve_L": [(302,923),(319,928),(329,962),(332,1034),(315,1051),(300,1012)],
        "HeadHairFace": [(178,780),(332,780),(333,901),(319,916),(282,923),(261,912),(232,924),(192,921),(179,902)],
        "NeckCollarRibbon": [(229,903),(278,903),(293,930),(285,965),(257,987),(225,972),(214,943)],
        "Waistband": [(207,1054),(301,1054),(316,1086),(196,1094)],
        "Skirt": [(198,1080),(316,1080),(344,1158),(322,1171),(250,1180),(198,1172),(165,1157)],
        "Shoes": [(201,1454),(311,1454),(311,1511),(201,1511)],
        "Leg_R": [(188,1167),(256,1170),(255,1457),(198,1457)],
        "Leg_L": [(256,1170),(328,1167),(324,1457),(255,1457)],
    },
}

def import_writer():
    path = PHASE.parents[2]/"nagi/development/front-separation/build_draft.py"
    spec = importlib.util.spec_from_file_location("psd_writer",path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert (module.WIDTH,module.HEIGHT) == CANVAS
    return module.write_psd

def paint_underlap(canvas, to_canvas, exterior, fold, shade):
    layer = Image.new("RGBA",canvas)
    pen = ImageDraw.Draw(layer)
    pen.polygon([to_canvas(x,y) for x,y in exterior], fill=(218,207,229,255))
    pen.polygon([to_canvas(x,y) for x,y in fold],fill=shade)
    return layer

def raw_layer(image, name, target):
    left,top,right,bottom = image.getbbox()
    cropped = image.crop((left,top,right,bottom))
    cropped.save(target/(name+".png"),optimize=True)
    return name,(top,left,bottom,right),cropped.tobytes()

def build():
    with (ART/"art-register.tsv").open(encoding="utf-8",newline="") as file:
        records = {r["pose"]:r for r in csv.DictReader(file,delimiter="\t")}
    write_psd = import_writer()
    results = []
    for pose,polygons in PARTS.items():
        source = Image.open(POSES/(pose+".png")).convert("RGBA")
        pixels = np.asarray(source)
        row = records[pose]
        scale = float(row["scale"])
        fx,fy = float(row["sheet_floor_x"]),float(row["sheet_floor_y"])
        def on_canvas(x,y):
            return round(BASEX+(x-fx)*scale),round(BASELINE+(y-fy)*scale)
        target = PHASE/"source"/"parts"/pose
        target.mkdir(parents=True,exist_ok=True)
        claimed = np.zeros((CANVAS[1],CANVAS[0]),bool)
        composite = Image.new("RGBA",CANVAS)
        layers = []
        areas = dict(polygons)
        areas["VestAndRemaining"] = None
        for name,polygon in areas.items():
            if polygon:
                mask = Image.new("1",CANVAS)
                ImageDraw.Draw(mask).polygon([on_canvas(x,y) for x,y in polygon],fill=1)
                owned = np.asarray(mask) & ~claimed
            else:
                owned = ~claimed
            claimed |= owned
            art = Image.fromarray(np.where(owned[:,:,None],pixels,0).astype(np.uint8))
            composite.alpha_composite(art)
            if art.getbbox():
                layers.append(raw_layer(art,name,target))
        if not np.array_equal(np.asarray(composite),pixels):
            raise ValueError(f"Visible layer RGBA differs from {pose}")
        # Paint into the hidden material along the right shoulder seam.
        ox,oy = (351,625) if pose == "wave-03" else (204,931)
        under = paint_underlap(CANVAS,on_canvas,[(ox-4,oy-3),(ox+10,oy-3),(ox+14,oy+12),(ox+5,oy+19),(ox-5,oy+13)],
                               [(ox+5,oy+3),(ox+9,oy+8),(ox+9,oy+15),(ox+3,oy+15)],(181,157,194,255))
        layers.append(raw_layer(under,"RightArmholeUnderpaint",target))
        dest = target.parents[1]/(pose+"-separation.psd")
        write_psd(dest,source.tobytes(),layers,hidden=("RightArmholeUnderpaint",))
        raw = subprocess.check_output(["ffmpeg","-v","error","-i",str(dest),"-frames:v","1",
                                       "-pix_fmt","rgba","-f","rawvideo","-"])
        if raw != source.tobytes():
            raise ValueError(f"Merged PSD differs from {pose}")
        results.extend((pose,name,left,top,right,bottom,int(name=="RightArmholeUnderpaint"))
                       for name,(top,left,bottom,right),_ in layers)
    write_table(CHECKS/"part-registration.tsv",("pose","part","left","top","right","bottom","hidden"),results)

if __name__ == "__main__":
    build()
