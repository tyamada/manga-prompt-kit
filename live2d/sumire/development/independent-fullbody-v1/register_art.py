"""Register the new pose sheets to the adopted neutral canvas.

Run from this directory with Python, Pillow, NumPy and OpenCV installed.
The source sheets are retained alongside the extracted artwork.
"""
import csv
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

PHASE = Path(__file__).resolve().parent
ART = PHASE / "art"
SHEETS = ART / "sheets"
POSES = ART / "poses"
CHECKS = PHASE / "verification"
NEUTRAL = PHASE.parent.parent / "v03-full-body-draft/sumire-full-body-front-draft.png"
CANVAS = (1024, 1536)
BASELINE = 1487
BASEX = 512
SETS = {
    "wave": (2, 2, ["準備", "上げる途中", "手を開く", "降ろす途中"]),
    "palm": (2, 2, ["準備", "回外途中", "手のひらを上に開く", "降ろす途中"]),
    "bow": (2, 2, ["準備", "前傾途中", "深い礼", "起き上がり"]),
    "weight": (3, 2, ["準備", "左へ途中", "左の決め", "右へ途中", "右の決め", "中央へ戻り"]),
    "direction": (3, 2, ["画面左端", "画面左中間", "正面", "画面右中間", "画面右端", "正面照合"]),
    "expression": (3, 2, ["通常", "笑顔", "控えめな驚き", "ひらめき", "真剣", "気遣い"]),
}
PORTRAITS = {"direction", "expression"}
COLLARS = {
    "direction": [(255,410),(769,410),(1280,410),(256,923),(768,923),(1280,923)],
    "expression": [(261,402),(773,402),(1286,402),(261,914),(773,914),(1286,914)],
}
COLLAR_TARGET = (320,420)

def foreground(image):
    rgb = np.asarray(image.convert("RGB")).astype(np.int16)
    r, g, b = rgb.transpose(2, 0, 1)
    source_alpha = np.asarray(image.convert("RGBA"))[:, :, 3]
    if np.any(source_alpha == 0):
        candidate = (source_alpha >= 24).astype(np.uint8)
    else:
        key = (g - r >= 16) & (g - b >= 10)
        candidate = (~key).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(candidate)
    interior = []
    h, w = candidate.shape
    for i in range(1, count):
        x, y, width, height, area = stats[i]
        if area > 18 and x > 0 and x + width < w and (y > 0 or y + height < h):
            interior.append(i)
    if not interior:
        raise ValueError("A cell has no usable silhouette")
    main = max(interior, key=lambda i: stats[i, cv2.CC_STAT_AREA])
    alpha = np.where(labels == main, source_alpha, 0).astype(np.uint8)
    if not np.any(source_alpha < 255):
        alpha = cv2.GaussianBlur(alpha, (3, 3), .45)
    rgb[alpha == 0] = 0
    return Image.fromarray(np.dstack((rgb.astype(np.uint8), alpha)))

def cut(sheet, cols, rows):
    w, h = sheet.size
    for i in range(cols * rows):
        r, c = divmod(i, cols)
        rect = (round(c*w/cols)+2, round(r*h/rows)+2,
                round((c+1)*w/cols)-2, round((r+1)*h/rows)-2)
        img = foreground(sheet.crop(rect))
        yield rect, img

def geometry(im):
    opaque = np.asarray(im)[:, :, 3] >= 180
    ys, xs = np.nonzero(opaque)
    floor = int(ys.max())
    shoe_row = opaque[max(floor-16, 0):floor+1].any(axis=0)
    boundaries = np.flatnonzero(np.diff(np.r_[False, shoe_row, False]))
    shoes = [(a, b) for a, b in boundaries.reshape(-1, 2) if b-a > 4]
    if len(shoes) < 2:
        raise ValueError("Separate shoes could not be located")
    shoes = sorted(sorted(shoes, key=lambda z: z[1]-z[0], reverse=True)[:2])
    centers = [float(np.median(np.arange(a, b))) for a, b in shoes]
    bottoms = [int(np.nonzero(opaque[:, a:b])[0].max()) for a, b in shoes]
    return int(ys.min()), floor, float(np.mean(centers)), centers, bottoms

def transform(im, size, scale, x, y, x_target, y_target):
    mapped = im.transform(size, Image.Transform.AFFINE,
                          (1/scale, 0, x-x_target/scale, 0, 1/scale, y-y_target/scale),
                          resample=Image.Resampling.BICUBIC)
    rgba = np.array(mapped)
    rgba[rgba[:,:,3] == 0,:3] = 0
    return Image.fromarray(rgba)

def write_table(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as dest:
        writer = csv.writer(dest, delimiter="\t", lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)

def thumb(image, size):
    result = Image.new("RGBA", size, "#f6f2fa")
    reduced = image.convert("RGBA")
    reduced.thumbnail(size, Image.Resampling.LANCZOS)
    result.alpha_composite(reduced, ((size[0]-reduced.width)//2, 0))
    return result.convert("RGB")

def contact(path, tiles, size, cols):
    w,h = size
    rows = (len(tiles)+cols-1)//cols
    image = Image.new("RGB",(cols*w,rows*(h+24)),"#eee9f2")
    draw = ImageDraw.Draw(image)
    for i,(name,card) in enumerate(tiles):
        row,col = divmod(i,cols)
        x,y = col*w,row*(h+24)
        image.paste(thumb(card,size),(x,y+24))
        draw.text((x+10,y+6),name,fill="#2e2037")
    image.save(path,quality=93,subsampling=0)

def overlay(reference, pose):
    width, height = reference.size
    ref = np.asarray(reference)[:, :, 3].astype(float)/255
    new = np.asarray(pose)[:, :, 3].astype(float)/255
    result = np.full((height,width,3),255.,dtype=float)
    result -= ref[:,:,None]*np.array([24,123,77])
    result -= new[:,:,None]*np.array([110,75,10])
    return Image.fromarray(result.clip(0,255).astype(np.uint8))

def main():
    for folder in (POSES, CHECKS):
        folder.mkdir(exist_ok=True)
    base = Image.open(NEUTRAL).convert("RGBA")
    art_rows, sole_rows, body, face, overlays = [], [], [("adopted v03",base)], [], []
    for kind,(cols,rows,names) in SETS.items():
        path = SHEETS / (kind + ".png")
        if not path.exists():
            continue
        cells = list(cut(Image.open(path), cols, rows))
        portraits = kind in PORTRAITS
        if portraits:
            first_box = cells[0][1].getbbox()
            scale = 425 / (first_box[3]-first_box[1])
        else:
            scale_samples = [geometry(im) for _, im in cells]
            heights = [foot-top for top, foot, *rest in scale_samples]
            scale = 1446 / (heights[0] if kind == "bow" else float(np.median(heights)))
        for i,((rect,img),name) in enumerate(zip(cells,names),1):
            pose = f"{kind}-{i:02d}"
            if portraits:
                x,y = COLLARS[kind][i-1]
                resized = transform(img,(640,512),scale,x-rect[0],y-rect[1],*COLLAR_TARGET)
                face.append((pose,resized))
                art_rows.append((pose,name,path.name,*rect,round(scale,5),"","",*resized.getbbox()))
            else:
                _, floor, center, shoe_centers, bottoms = scale_samples[i-1]
                resized = transform(img,CANVAS,scale,center,floor,BASEX,BASELINE)
                body.append((pose,resized))
                overlays.append((pose,overlay(base,resized)))
                art_rows.append((pose,name,path.name,*rect,round(scale,5),round(center+rect[0],2),floor+rect[1],*resized.getbbox()))
                for side,x,y in zip(("R","L"),shoe_centers,bottoms):
                    sole_rows.append((pose,side,round((x-center)*scale+BASEX,1),round((y-floor)*scale+BASELINE,1)))
            resized.save(POSES/(pose+".png"),optimize=True)
    write_table(ART/"art-register.tsv",
        ("pose","action","sheet","cut_left","cut_top","cut_right","cut_bottom","scale","sheet_floor_x","sheet_floor_y","alpha_left","alpha_top","alpha_right","alpha_bottom"),
        art_rows)
    write_table(ART/"shoe-contact.tsv",("pose","character_side","x","y"),sole_rows)
    if len(body)>1:
        contact(CHECKS/"fullbody-contact.jpg",body,(256,384),5)
        contact(CHECKS/"fullbody-overlays.jpg",overlays,(256,384),5)
    if face:
        contact(CHECKS/"face-contact.jpg",face,(384,307),3)

if __name__ == "__main__":
    main()
