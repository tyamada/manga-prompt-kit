from pathlib import Path
import csv
import math

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art"
VERIFY = ROOT / "verification"
PARTS = ROOT / "source" / "parts"
SIZE = (512, 1024)
FLOOR = 990

# Measured image-space centers on the newly drawn sheet. Visibility is part of the data.
VIEWS = {
    "front": (49, {
        "crown": (301,22), "chin": (305,175), "neck": (305,184), "chest": (305,267),
        "shoulder_R": (235,224), "elbow_R": (203,342), "wrist_R": (154,452), "palm_R": (138,476),
        "shoulder_L": (375,224), "elbow_L": (407,343), "wrist_L": (454,453),
        "pelvis": (305,436), "knee_R": (268,669), "knee_L": (342,669),
        "ankle_R": (268,930), "ankle_L": (344,930),
        "heel_R": (277,985), "toe_R": (254,989), "heel_L": (335,986), "toe_L": (356,989),
    }),
    "oblique": (510, {
        "crown": (779,22), "chin": (740,176), "neck": (766,184), "chest": (761,266),
        "shoulder_R": (718,223), "elbow_R": (684,343), "wrist_R": (638,453), "palm_R": (624,479),
        "shoulder_L": (826,227), "elbow_L": (848,347), "wrist_L": (893,453),
        "pelvis": (763,437), "knee_R": (733,675), "knee_L": (796,675),
        "ankle_R": (739,930), "ankle_L": (811,930),
        "heel_R": (750,980), "toe_R": (694,987), "heel_L": (829,976), "toe_L": (755,989),
    }),
    "side": (957, {
        "crown": (1228,22), "chin": (1176,175), "neck": (1210,189), "chest": (1200,270),
        "shoulder_L": (1223,227), "elbow_L": (1222,343), "wrist_L": (1232,461), "palm_L": (1229,490),
        "pelvis": (1211,437), "knee_L": (1215,674), "ankle_L": (1231,930),
        "heel_L": (1254,986), "toe_L": (1146,985),
    }),
}
EDGES = (("crown","chin"),("chin","neck"),("neck","chest"),("chest","pelvis"),
         ("neck","shoulder_R"),("neck","shoulder_L"),("shoulder_R","elbow_R"),
         ("elbow_R","wrist_R"),("wrist_R","palm_R"),("shoulder_L","elbow_L"),
         ("elbow_L","wrist_L"),("wrist_L","palm_L"),("pelvis","knee_R"),("pelvis","knee_L"),
         ("knee_R","ankle_R"),("knee_L","ankle_L"),("ankle_R","heel_R"),
         ("ankle_L","heel_L"),("heel_R","toe_R"),("heel_L","toe_L"))

def cut_background(image):
    image = image.convert("RGB")
    mask = Image.new("L", image.size)
    seed = image.copy()
    # Flood only the connected light backdrop, retaining enclosed white fabric.
    tint = (1, 255, 10)
    ImageDraw.floodfill(seed, (0, 0), tint, thresh=35)
    mask.putdata([0 if pixel == tint else 255 for pixel in (seed.get_flattened_data() if hasattr(seed, "get_flattened_data") else seed.getdata())])
    image.putalpha(mask)
    return image

def write_parts(front, dy):
    def points(raw):
        return [(x - 49, y + dy) for x, y in raw]

    def cut(polygon, patch=None):
        mask = Image.new("L", SIZE)
        ImageDraw.Draw(mask).polygon(points(polygon), fill=255)
        layer = front.copy()
        layer.putalpha(ImageChops.multiply(front.getchannel("A"), mask))
        if patch:
            under = Image.new("RGBA", SIZE)
            draw = ImageDraw.Draw(under)
            for shape, color in patch:
                draw.polygon(points(shape), fill=color)
            under.alpha_composite(layer)
            layer = under
        return layer

    # Keep the legs, skirt and shoes fixed on the floor.
    ground = cut([(210,414),(392,414),(432,547),(432,1023),(175,1023),(175,547)])
    layers = [("Ground", "root", 100, ground)]
    # Rejoin the original cloth through the inside of the elbow. Both sleeve
    # sections use one surface, so the outline and shadow travel with the same warp.
    upper = cut([(227,208),(233,207),(237,232),(239,251),(241,271),(244,290),
                 (245,306),(245,313),(241,323),(236,337),(229,351),
                 (226,366),(218,382),(200,383),(176,345),(188,299),(210,234)])
    lower = cut([(181,343),(195,332),(218,339),(222,353),(210,407),
                 (188,435),(173,432),(155,426),(147,405),(155,378)])
    inner_edge = cut([(205,338),(226,345),(227,363),(217,386),(205,384)])
    mask = ImageChops.lighter(ImageChops.lighter(upper.getchannel("A"), lower.getchannel("A")),
                              inner_edge.getchannel("A"))
    sleeve = front.copy()
    sleeve.putalpha(mask)
    layers += [
        ("SleeveR","SleeveJoinR",330,sleeve),
        ("HandRest","PalmPlaneR",350,cut([(145,445),(165,448),(170,454),(165,468),(150,500),
          (154,526),(110,537),(106,474)])),
        ("CuffR","ForearmVolumeR",360,cut([(149,419),(172,422),(185,430),(178,447),
          (169,460),(143,452),(139,446)])),
        ("ChestCloth","Chest",400,cut([(231,207),(258,202),(279,186),(292,198),(306,208),
          (321,195),(331,185),(350,202),(382,207),(403,267),(415,313),(429,350),
          (459,397),(459,421),(488,475),(497,532),(449,545),(425,451),(403,418),
          (380,425),(230,425),(211,414),(215,405),(219,392),(224,381),(230,369),
          (236,359),(239,354),(242,349),(247,343),(249,335),(248,322),(246,311),
          (244,304),(242,290),(240,277),(237,262),(236,247),(233,232),(232,217)])),
        ("Neck","Throat",410,cut([(287,154),(320,153),(323,170),(324,187),(337,198),
          (324,200),(307,212),(293,203),(281,193),(290,181)],
          [([(287,160),(323,160),(323,188),(331,199),(307,211),(285,198),(290,180)],
            (249,189,159,255))])),
        ("HeadGlassesHair","FaceXY",420,cut([(201,12),(409,12),(418,162),(397,197),
          (337,206),(323,179),(312,174),(305,176),(296,171),(286,174),(273,196),
          (223,202),(194,160)])),
    ]
    # Build three cels from the separate matching study, anchored to the same wrist in canvas space.
    study = Image.open(ART / "palm-study.png")
    if study.size != (2172,724):
        study = study.resize((2172,724), Image.Resampling.LANCZOS)
    wrist = (105,452 + dy)
    for name, bounds, pivot, cutline in [
        ("HandEdge",(428,250,728,546),(685,321),[(683,278),(706,294),(717,329),(707,352)]),
        ("HandTurn",(849,250,1168,546),(1127,321),[(1111,277),(1135,289),(1149,324),(1149,350)]),
        ("HandPalm",(1274,250,1621,546),(1578,321),[(1561,278),(1587,293),(1600,326),(1599,351)]),
    ]:
        left, top, right, bottom = bounds
        hand = cut_background(study.crop((left,top,right,bottom)))
        mask = Image.new("L",hand.size)
        outline = [(x-left,y-top) for x,y in cutline]
        ImageDraw.Draw(mask).polygon([(0,0), *outline, (right-left,bottom-top), (0,bottom-top)], fill=255)
        hand.putalpha(ImageChops.multiply(hand.getchannel("A"),mask))
        angle = math.radians(26)
        c,s = math.cos(angle), math.sin(angle)
        scale = .207
        x,y=wrist
        px,py=pivot[0]-left,pivot[1]-top
        # Inverse affine. Rotate the source wrist-to-finger direction toward the rest forearm axis.
        inverse = (c/scale,-s/scale,px-(c*x-s*y)/scale,
                   s/scale,c/scale,py-(s*x+c*y)/scale)
        layer = hand.transform(SIZE,Image.Transform.AFFINE,inverse,Image.Resampling.BICUBIC)
        layers.append((name,"PalmPlaneR",350,layer))
    PARTS.mkdir(parents=True,exist_ok=True)
    with (PARTS/"layers.csv").open("w",newline="",encoding="ascii") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        for name,parent,order,layer in layers:
            box=layer.getchannel("A").getbbox()
            layer.crop(box).save(PARTS/(name+".png"))
            writer.writerow((name,parent,order,*box))
    preview=Image.new("RGBA",SIZE)
    for name,parent,order,layer in sorted(layers,key=lambda item:item[2]):
        if name not in {"HandEdge","HandTurn","HandPalm"}:
            preview.alpha_composite(layer)
    preview.save(VERIFY/"parts-neutral.png")

def align_oblique_far_shoe(image):
    # The far sole is 3 px higher in the new oblique drawing. Correct only below the ankles.
    lo, hi = 918, 1024
    mesh = []
    for x in range(512):
        shift = 3 * max(0,min(1,(241-x)/11))
        mesh.append(((x,lo,x+1,hi),(x,lo,x,hi-shift,x+1,hi-shift,x+1,lo)))
    lower=image.transform(SIZE,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
    image.paste(lower.crop((0,lo,512,hi)),(0,lo))
    return image

def sole_points(image, view):
    windows = {
        "front": {"R": (187,252), "L": (257,330)},
        "oblique": {"R": (164,232), "L": (234,342)},
        "side": {"L": (174,329)},
    }
    alpha=image.getchannel("A")
    found={}
    for side,(x0,x1) in windows[view].items():
        box=alpha.crop((x0,915,x1,1024)).getbbox()
        y=915+box[3]-1
        support=[x for x in range(x0,x1) if alpha.getpixel((x,y))]
        found["sole_"+side]=(support[len(support)//2],y)
    return found

def main():
    raw = Image.open(ART / "turnaround-raw.png")
    if raw.size != (1536,1024):
        raise ValueError(f"Unexpected turnaround dimensions {raw.size}")
    contact = Image.new("RGB",(1536,1024),"#f3f1ee")
    writer_rows=[]
    for index,(name,(offset,raw_points)) in enumerate(VIEWS.items()):
        # Align the last foreground shoe raster row to the common floor.
        panel=cut_background(raw.crop((offset,0,offset+512,1024)))
        bottom=panel.getchannel("A").getbbox()[3]-1
        dy=FLOOR-bottom
        aligned=Image.new("RGBA",SIZE)
        aligned.paste(panel,(0,dy))
        if name=="oblique":
            aligned=align_oblique_far_shoe(aligned)
        aligned.save(ART/(name+".png"))
        pts={key:(x-offset,y+dy) for key,(x,y) in raw_points.items()}
        pts.update(sole_points(aligned,name))
        draw = ImageDraw.Draw(aligned)
        for a,b in EDGES:
            if a in pts and b in pts:
                draw.line((pts[a],pts[b]),fill="#0c8c90",width=2)
        for key,(x,y) in pts.items():
            draw.ellipse((x-3,y-3,x+3,y+3),fill="#de3766")
            visible = "measured" if key.startswith("sole") else "estimated" if key.startswith(("heel","pelvis","hip","shoulder","elbow","knee","ankle")) else "visible"
            writer_rows.append((name,key,x,y,visible))
        for key in sorted((VIEWS["front"][1].keys() | {"sole_R","sole_L"})-pts.keys()):
            writer_rows.append((name,key,"","","occluded"))
        draw.line((82,FLOOR,430,FLOOR),fill="#1b6c9d",width=2)
        draw.text((85,1000),name+"    floor y=990",fill="#1b4960")
        contact.paste(aligned,(index*512,0),aligned)
        if name=="front":
            write_parts(Image.open(ART/"front.png").convert("RGBA"), dy)
    contact.save(VERIFY/"joint-overlay.png")
    with (VERIFY/"joints.csv").open("w",newline="",encoding="ascii") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("view","landmark","x","y","status"))
        writer.writerows(writer_rows)

if __name__=="__main__":
    main()
