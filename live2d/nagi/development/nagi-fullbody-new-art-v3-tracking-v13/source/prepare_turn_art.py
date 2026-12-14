"""Register the nine head drawings and prepare the editable turn plates."""
import argparse
import json
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT.with_name(ROOT.name.removesuffix("13") + "12")
BOX = (207, 39, 438, 241)
ANGLES = list(range(-16, 17, 4))
NAMES = ["crown", "hair_left", "hair_right", "eye_left", "eye_right", "brow_left",
         "brow_right", "nose", "mouth", "chin", "neck_left", "neck_right", "collar", "bow"]
MID = {
    -12: [(133,7),(51,125),(214,125),(90,111),(135,114),(90,100),(134,100),
          (94,137),(110,154),(121,174),(112,205),(164,205),(135,214),(136,235)],
    -4: [(134,8),(60,125),(209,125),(116,113),(157,113),(115,102),(156,101),
         (129,137),(134,154),(135,174),(108,204),(158,204),(134,214),(133,235)],
    4: [(139,10),(54,125),(212,125),(111,112),(156,113),(109,100),(156,101),
        (146,137),(142,154),(143,173),(114,205),(162,205),(135,214),(135,235)],
    12: [(135,10),(53,125),(211,125),(138,112),(185,111),(138,101),(186,100),
         (182,136),(172,154),(155,174),(113,205),(161,205),(133,214),(130,235)],
}
YY, XX = np.indices((960, 640), dtype=np.float32)
CAMERA = .9375


def stem(angle):
    return f"{'minus' if angle < 0 else 'plus'}{abs(angle):02}" if angle else "zero"


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def rgba(rgb, alpha):
    return Image.fromarray(np.dstack([rgb, np.clip(alpha * 255, 0, 255)]).astype("uint8"), "RGBA")


def save(image, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, optimize=True)


def palette(rgb):
    r, g, b = rgb.astype("int16").transpose(2, 0, 1)
    skin = (r > 135) & (r - g > 12) & (r - b > 16)
    hair = (r < 148) & (b - r > 5) & ~skin
    return skin, hair


def silhouette(rgb, top):
    skin, hair = palette(rgb)
    support = (XX > BOX[0]) & (XX < BOX[2]) & (YY > top-4) & (YY < 243)
    mask = cv2.morphologyEx(((skin | hair) & support).astype("uint8"),
                            cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    outer = np.zeros_like(mask)
    cv2.drawContours(outer, [max(contours, key=cv2.contourArea)], -1, 1, cv2.FILLED)
    return cv2.GaussianBlur(outer.astype("float32"), (3, 3), .55), skin, hair


def ellipse(x, y, rx, ry):
    return ((XX-x)/rx)**2 + ((YY-y)/ry)**2 < 1


def get_art():
    reg = json.loads((OLD / "art/registration.json").read_text(encoding="utf8"))
    endpoints = {row["angle_x"]: row["registered_landmarks"] for row in reg["directions"]}
    records={}
    for a in ANGLES:
        code = stem(a)
        if a in MID:
            from_raw = Image.open(ROOT / "art/painted" / (code + ".png")).convert("RGB")
            raw = np.array(from_raw.resize((269,269), Image.Resampling.LANCZOS))
            source = np.array(MID[a], dtype=float)
            factor = 191 / (source[-1,1]-source[0,1])
            shift = np.array([323,239])-source[-1]*factor
            output = cv2.warpAffine(raw, np.array([[factor,0,shift[0]],[0,factor,shift[1]]]),
                                    (640,960),flags=cv2.INTER_CUBIC,
                                    borderValue=(242,244,247))
            landmarks = source*factor+shift
            eye_left,eye_right={
                -12:((73,98),(108,98)),
                -4:((91,97),(126,98)),
                4:((106,96),(146,96)),
                12:((129,97),(163,95)),
            }[a]
            landmarks[3:5]=np.array([eye_left,eye_right])+np.array(BOX[:2])
            landmarks[5:7]=landmarks[3:5]-(0,10)
            landmarks[8]=np.array({-12:(93,129),-4:(108,129),4:(125,129),12:(147,128)}[a])+np.array(BOX[:2])
        else:
            output = np.full((960,640,3), (242,244,247), np.uint8)
            original = np.array(Image.open(OLD / "art" / (code+"-neutral.png")).convert("RGB"))
            x, y = reg["image_crop_xyxy"][:2]
            output[y:y+original.shape[0],x:x+original.shape[1]] = original
            eye1, eye2, nose, mouth, collar, bow = np.array(endpoints[a])
            skin, hair = palette(output)
            crown = np.argwhere(hair & (YY < 85))
            top = int(crown[:,0].min())
            crown_x = float(np.median(crown[crown[:,0] < top+4,1]))
            slices = np.where(hair[146])[0]
            jaw = np.argwhere(skin & (YY > 166) & (YY < 200) & (abs(XX-mouth[0]) < 15))
            chin = (mouth[0]+a*.24, min(192, float(np.percentile(jaw[:,0], 81))))
            landmarks = np.array([(crown_x,top),(slices.min(),146),(slices.max(),146),
                                  eye1,eye2,eye1-(0,9),eye2-(0,9),nose,mouth,chin,
                                  (294,206),(345,206),collar,bow])
        records[a]=(output,landmarks)
    for a,(output,marks) in records.items():
        if a in MID:
            fit=marks.copy()
            target=(records[a-4][1]+records[a+4][1])*.5
            # Eyes and lower face follow their adjacent drawing anchors.
            # Keep the in-between drawing's own small outline differences.
            weight=np.array([.45,.70,.70,.95,.95,.90,.90,.85,.90,.80,.45,.45,0,0])
            fit+=(target-marks)*weight[:,None]
            points,weights=warp_map(fit,marks)
            dx,dy=sample_warp(points,weights)
            output=cv2.remap(output,XX+dx,YY+dy,cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REPLICATE)
            marks=fit
        yield a,output,marks


def split(rgb, points, angle):
    edge, skin, hair = silhouette(rgb, points[0,1])
    # Preserve the blue-black fringe inside the skin masks.
    hair_zone = cv2.morphologyEx((hair & (edge > .1)).astype("uint8"),
                                cv2.MORPH_CLOSE, np.ones((3,3), np.uint8)) > 0
    eye_line=np.mean(points[3:5,1])
    face_band=(XX > points[3,0]-19) & (XX < points[4,0]+19)
    fringe = hair_zone & ((YY < eye_line-19) | (face_band & (YY < points[9,1]+6)))
    feature_masks = []
    far = 1 if angle > 0 else 0
    for i in (3,4):
        width = 14 if abs(angle) < 6 else (11 if i-3 == far else 14)
        feature_masks.append(ellipse(*points[i], width+5.5, 11.3))
    for i in (5,6):
        feature_masks.append(ellipse(*points[i], 14, 4.8))
    feature_masks.append(ellipse(*points[8], 13, 8))
    feature_zone = np.logical_or.reduce(feature_masks)
    strands = cv2.morphologyEx(hair_zone.astype("uint8"), cv2.MORPH_OPEN,
                              cv2.getStructuringElement(cv2.MORPH_RECT,(3,19)))
    strands = cv2.dilate(strands,np.ones((3,3),np.uint8)).astype(bool)
    fringe = (fringe & ~feature_zone) | (fringe & strands)
    fringe_soft = cv2.GaussianBlur(fringe.astype("float32"), (3,3), .45)
    allowed = (fringe_soft < .48) & (edge > .7)
    mask = np.logical_or.reduce(feature_masks) & allowed
    # Estimate the underlying skin from nearby available skin pixels, keeping the
    # nose and modelling tone unmodified outside the expression tiles.
    source_weight = (skin & ~mask & (edge > .5)).astype("float32")
    weight = cv2.GaussianBlur(source_weight, (0,0), 5.0)
    smooth_skin = np.array([cv2.GaussianBlur(rgb[...,i].astype("float32")*source_weight,
                    (0,0),5.0)/np.maximum(weight,.0001) for i in range(3)]).transpose(1,2,0)
    alpha = cv2.GaussianBlur(mask.astype("float32"), (3,3), .57)[...,None]
    clean = np.rint(rgb*(1-alpha)+smooth_skin*alpha).clip(0,255).astype("uint8")
    fade = smooth((235-YY)/22)
    # The collar is drawn only by the shared idle body. Preserve the painted
    # neck and hair down to their garment boundary.
    cloth_cut = cv2.GaussianBlur(cv2.dilate((skin | hair_zone).astype("float32"),
                                np.ones((3,3),np.uint8)),(3,3),.57)
    head = edge * fade * (1-smooth((YY-198)/16)*(1-cloth_cut))
    actual_hair=hair_zone & (~feature_zone | strands)
    part_hair = np.clip(cv2.GaussianBlur(actual_hair.astype("float32"), (3,3),.54),0,1)
    face_skin = cloth_cut*(1-part_hair)
    feature_ink = smooth((228-rgb[...,0].astype(float))/57)
    line_depth = np.mean(clean.astype("float32")-rgb, axis=2)
    mouth_ink = smooth((line_depth-2)/19)
    layers = {"rear-hair": rgba(rgb, head*part_hair*(1-fringe_soft)),
              "face-ear-neck": rgba(clean, head*face_skin),
              "fringe": rgba(rgb, head*fringe_soft),
              "underpaint": rgba(clean, head)}
    order = ["far","near"] if angle <= 0 else ["near","far"]
    for i, feature in enumerate(feature_masks):
        if i < 2:
            name = "eye-"+order[i]
        elif i < 4:
            name = "brow-"+order[i-2]
        else:
            name = "closed-mouth"
        layers[name] = rgba(rgb, head*feature*(1-fringe_soft)*(mouth_ink if i == 4 else feature_ink if i > 1 else 1))
    return layers, clean, head, part_hair, fringe_soft


def warp_map(source, target):
    anchors = np.array([[210,216],[230,233],[323,237],[414,232],[436,217],[209,54],
                        [435,55],[210,105],[436,106]], float)
    source=np.vstack((source[:12],source[14:],anchors))
    target=np.vstack((target[:12],target[14:],anchors))
    source, target = (source/200.), (target/200.)
    delta = source[:,None,:] - source[None,:,:]
    d2 = (delta*delta).sum(axis=2)
    k = d2*np.log(np.maximum(d2, 1e-10))
    p = np.c_[np.ones(len(source)), source]
    a = np.block([[k+np.eye(len(source))*.009,p],[p.T,np.zeros((3,3))]])
    coeff = np.linalg.solve(a,np.r_[(target-source)*200,np.zeros((3,2))])
    return source, coeff


def sample_warp(anchors,coeff):
    x,y=XX/200,YY/200
    dx=np.full_like(x,coeff[-3,0])+coeff[-2,0]*x+coeff[-1,0]*y
    dy=np.full_like(y,coeff[-3,1])+coeff[-2,1]*x+coeff[-1,1]*y
    for (cx,cy),(a,b) in zip(anchors,coeff[:-3]):
        d2=(x-cx)**2+(y-cy)**2
        radial=d2*np.log(np.maximum(d2,1e-10))
        dx+=radial*a
        dy+=radial*b
    return dx.astype("float32"),dy.astype("float32")


def tone_correct(rgb, alpha, hair, own, other):
    result = rgb.astype(float).copy()
    valid = alpha > .7
    for selector, ceiling in [(hair>.7,10), (hair<.1,8)]:
        base_mask = selector & valid & (YY > 90) & (YY < 194)
        if not base_mask.any():
            continue
        own_pixels = own[base_mask]
        other_pixels = other[base_mask]
        difference=np.clip(np.median(other_pixels,axis=0)-np.median(own_pixels,axis=0),-ceiling,ceiling)
        result[base_mask] += difference*.38
    # Let the measured colour correction fade around the feature and crop edges.
    w = cv2.GaussianBlur((valid & (YY>90) & (YY<194)).astype("float32"),(0,0),3)
    delta = cv2.GaussianBlur((result-rgb).astype("float32"),(0,0),2)
    return np.uint8(np.clip(rgb+delta*w[...,None],0,255))


def main(work, baseline):
    source_records = dict((angle,(rgb, pts)) for angle,rgb,pts in get_art())
    all_assets = {}
    full_points = {}
    metadata = {}
    for angle,(rgb, pts) in source_records.items():
        layers, clean, head, hair, fringe = split(rgb, pts, angle)
        all_assets[angle] = (clean, head, hair, fringe)
        code = stem(angle)
        contour={}
        for y in (76,101,126,153,181,207):
            occupied=np.where(head[y]>.48)[0]
            if not len(occupied):
                raise ValueError(f"No head silhouette at {angle} degrees, row {y}")
            contour[f"hair_outer_left_y{y}"]=(int(occupied[0]),y)
            contour[f"hair_outer_right_y{y}"]=(int(occupied[-1]),y)
        full_points[angle]=np.vstack((pts,list(contour.values())))
        metadata[str(angle)] = {key: list(np.round(point,3)) for key, point in zip(NAMES,pts)}
        metadata[str(angle)].update({key:list(value) for key,value in contour.items()})
        if angle in MID:
            save(Image.fromarray(rgb).crop(BOX),ROOT / "art/registered" / (code+".png"))
            for name, art in layers.items():
                save(art.crop(BOX), ROOT / "art/parts" / code / (name+".png"))
    (ROOT/"art/landmarks.json").write_text(json.dumps({"canvas":[640,960], "crop":BOX,
        "units":"px", "eye_side":"screen-relative", "coordinate_kind":"artist reference points",
        "angles":metadata}, ensure_ascii=False,indent=2)+"\n", encoding="utf8")

    work.mkdir(parents=True,exist_ok=True)
    for suffix in ("*.png","*.csv"):
        for path in baseline.glob(suffix):
            if suffix=="*.png" and not path.name.startswith("texture_") or \
                    suffix=="*.csv" and not path.name.startswith("v12-"):
                copyfile(path,work/path.name)

    # Keep the existing common idle clothes and all motion cels. Reserve the face
    # and its nearby hair for the new rig while retaining the collar and bow.
    lines=[]
    for row in (work/"sprites.csv").read_text().splitlines():
        cols=row.split(",")
        if cols[0]=="Fringe0003":
            continue
        if cols[0]=="Body0000":
            # For idle only, remove the source head without removing the part of
            # the back hair below the neckline, which belongs to the garment base.
            path=work/(cols[0]+".png")
            pixels=np.array(Image.open(path).convert("RGBA"))
            y=(np.arange(pixels.shape[0])+int(cols[2]))*CAMERA
            pixels[...,3] = np.uint8(pixels[...,3]*smooth((y-192)/27)[:,None])
            Image.fromarray(pixels).save(path)
        lines.append(row)
    (work/"sprites.csv").write_text("\n".join(lines)+"\n")

    # The adjacent poses share an interpolated correspondence at each cut.
    # Three exclusive variants per plate ease the local exposure toward the pair.
    tracking=[]
    maps=[]
    for index,a in enumerate(ANGLES):
        clean, head, hair, fringe = all_assets[a]
        code=stem(a)
        for side in (-1,0,1):
            ai=index+side
            if not 0<=ai<len(ANGLES):
                continue
            other=all_assets[ANGLES[ai]][0]
            toned=tone_correct(clean,head,hair,clean,other) if side else clean
            fringe_rgb=source_records[a][0]
            if side:
                fringe_rgb=tone_correct(fringe_rgb,head,hair,clean,other)
            src=f"{index}{'L' if side<0 else 'R' if side>0 else 'C'}"
            for name, alpha in [("Head",head),("Fringe",head*fringe)]:
                save(rgba(toned if name=="Head" else fringe_rgb,alpha).crop(BOX),
                     work/(f"Turn{name}{src}.png"))
            tracking.append((src,index,side))
        key_angles=np.array(ANGLES)
        for k in range(max(-30,a-4),min(30,a+4)+1):
            marks=np.array([np.interp(k,key_angles,[full_points[q][j,d] for q in ANGLES])
                            for j in range(len(full_points[a])) for d in range(2)]).reshape(-1,2)
            source, coeff=warp_map(full_points[a],marks)
            maps.append([index,k,*source.ravel(),*coeff.ravel()])
    (work/"turn-plates.csv").write_text("\n".join(",".join(map(str,row)) for row in tracking)+"\n")
    np.savetxt(work/"turn-warps.csv",np.array(maps),delimiter=",",fmt="%.9f")

    # Runtime feature placements follow those same aligned points. Keep the
    # authored eye scale/ear data in the tail columns.
    entries = np.loadtxt(work/"art-face-keys.csv", delimiter=",")
    native_yaw=[]
    neutral=source_records[0][1][[3,4,5,6,8]]
    for entry in entries:
        a=int(entry[0])
        key=source_records.get(min(16,max(-16,a)))
        pts=key[1][[3,4,5,6,8]]
        native_yaw.append([a,*((pts-neutral)/CAMERA).ravel()])
    np.savetxt(work/"turn-features.csv",np.array(native_yaw),delimiter=",",fmt="%.6f")



if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--work",type=Path,required=True)
    ap.add_argument("--baseline",type=Path,required=True)
    args=ap.parse_args()
    main(args.work,args.baseline)
