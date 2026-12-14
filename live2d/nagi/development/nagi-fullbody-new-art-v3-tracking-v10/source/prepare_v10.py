"""Separate v2 face art and register the cut parts to the head-turn keys."""
import argparse
import csv
import importlib.util
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT.with_name("nagi-fullbody-new-art-v3-expression-art-v2") / "art"
V2 = ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v2")
ANGLES = (-16, -8, 0, 8, 16)
STEMS = ("minus16", "minus08", "zero", "plus08", "plus16")
# Coordinates are registered 520 x 462 art pixels. Eye corners are in screen order.
NOSES = ((164, 223), (232, 224), (260, 224), (276, 224), (352, 225))
EYES = (
    ((148, 181, 171, 195), (208, 178, 270, 196)),
    ((180, 176, 225, 198), (251, 176, 309, 199)),
    ((190, 176, 242, 199), (273, 176, 325, 199)),
    ((197, 176, 251, 199), (284, 177, 333, 199)),
    ((261, 177, 315, 199), (338, 178, 362, 195)),
)
BROWS = (
    ((143, 154, 177, 178), (206, 150, 265, 175)),
    ((176, 151, 225, 175), (249, 150, 309, 177)),
    ((188, 151, 245, 176), (269, 150, 326, 176)),
    ((195, 150, 250, 176), (282, 150, 336, 176)),
    ((258, 150, 315, 176), (332, 150, 365, 177)),
)
MOUTHS = ((178, 248, 203, 265), (231, 246, 265, 266), (243, 246, 276, 266),
          (258, 246, 286, 266), (327, 248, 350, 268))
FRINGES = ((117, 66, 227, 201), (169, 66, 264, 207), (187, 66, 287, 212),
           (193, 66, 306, 210), (243, 66, 347, 211))


def load_v2():
    spec = importlib.util.spec_from_file_location("face_art_v2", V2 / "source" / "prepare_face_art.py")
    src = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(src)
    return src


def cut(image, box, part):
    tile = np.asarray(image.crop(box).convert("RGB"), dtype=np.float32)
    r, g, b = tile.transpose(2, 0, 1)
    h, w = r.shape
    yy, xx = np.indices(r.shape)
    if part == "fringe":
        mask = np.clip((b-r-4)/13, 0, 1) * np.clip((172-r)/45, 0, 1)
        _, labels = cv2.connectedComponents((mask > .42).astype(np.uint8))
        roots = np.unique(labels[2:18])
        connected = np.isin(labels, roots[roots != 0])
        mask *= cv2.dilate(connected.astype(np.uint8), np.ones((3,3), np.uint8))
        mask *= np.clip(yy/14, 0, 1)
    elif part == "brow":
        mask = np.clip((193-r)/109, 0, 1) * np.clip((9-(b-r))/9, 0, 1)
    elif part == "nose":
        background = cv2.GaussianBlur(tile, (0, 0), 3.0)
        contrast = np.mean(np.abs(tile-background), axis=2)
        mask = np.clip((contrast-1.6)/19, 0, 1)
        # Exclude neighboring lashes and the bangs where they touch the nose crop.
        mask *= np.clip((yy-7)/5, 0, 1) * np.clip((r-99)/52, 0, 1)
        mask *= np.clip((r-b+2)/13, 0, 1)
        mask *= np.clip((1-np.hypot((xx-(w-1)/2)/(w*.48), (yy-(h-1)/2)/(h*.49)))*2.6,0,1)
    elif part == "mouth":
        mask = np.clip((228-r)/65, 0, 1) * np.clip((r-b-2)/30, 0, 1)
    else:
        # Keep the eye study within a tapered polygonal/elliptical crop.
        mask = np.clip((1-np.hypot((xx-(w-1)/2)/(w*.54), (yy-(h-1)/2)/(h*.55)))*5,0,1)
    return Image.fromarray(np.uint8(np.dstack((tile, 255*mask))), "RGBA")


def study_and_noses(work, parts):
    parts.mkdir(parents=True, exist_ok=True)
    for i, (stem, (x, y)) in enumerate(zip(STEMS, NOSES, strict=True)):
        with Image.open(ART / f"face-x-{stem}.png") as im:
            nose = cut(im, (x-12, y-21, x+12, y+16), "nose")
            slices = {"fringe": cut(im, FRINGES[i], "fringe"), "nose": nose,
                      "mouth": cut(im, MOUTHS[i], "mouth")}
            for j, side in enumerate(("screen-left", "screen-right")):
                x0,y0,x1,y1 = EYES[i][j]
                slices["eye-"+side] = cut(im, (x0-2,y0-2,x1+2,y1+8), "eye")
                slices["brow-"+side] = cut(im, BROWS[i][j], "brow")
            for part, image in slices.items():
                image.save(parts / f"{stem}-{part}.png")
            nose.resize((48, 72), Image.Resampling.LANCZOS).save(work / f"ArtNose{i}.png")
    with Image.open(ART / "surprise-100.png") as im:
        round_mouth = cut(im, (248, 245, 270, 272), "mouth")
        round_mouth.save(parts / "front-surprise-round-mouth.png")
        round_mouth.resize((60, 72), Image.Resampling.LANCZOS).save(work / "ArtRound.png")


def erase_painted_noses(work):
    positions = np.loadtxt(work / "placements.csv", delimiter=",")
    for row in csv.reader((work / "sprites.csv").read_text().splitlines()):
        name, ox, oy, order, cel = row[:5]
        if order != "100" or int(oy) >= 110:
            continue
        image = work / (name + ".png")
        rgba = np.array(Image.open(image).convert("RGBA"))
        coords = positions[int(cel)]
        x = round(coords[8] - int(ox))
        y = round(coords[9] - int(oy) - 17)
        x0, y0 = max(0,x-13), max(0,y-14)
        patch = rgba[y0:y+14, x0:x+13, :3].copy()
        if patch.size == 0:
            continue
        r, g, b = patch.astype(float).transpose(2,0,1)
        yy, xx = np.indices(r.shape)
        mask = ((r > 129) & (r-b > 15) & (((xx+x0-x)/6)**2 + ((yy+y0-y)/10)**2 <= 1))
        if np.any(mask):
            clean = cv2.inpaint(patch, mask.astype(np.uint8), 3, cv2.INPAINT_TELEA)
            weight = cv2.GaussianBlur(mask.astype(float), (0,0), 1.2)[..., None]
            rgba[y0:y+14, x0:x+13, :3] = np.uint8(np.rint(patch*(1-weight)+clean*weight))
            Image.fromarray(rgba).save(image)


def smooth_keys(work, v2):
    # The original drawings fix the five knots. These midpoint keys use the
    # midpoint of each adjacent cut in a common registration coordinate system.
    art_positions = np.array([v2.LANDMARKS[a] for a in ANGLES], dtype=float)
    lengths = np.array([[b[2] - b[0] for b in row] for row in EYES], float)
    heights = np.array([[b[3] - b[1] for b in row] for row in EYES], float)
    brow_width = np.array([[b[2] - b[0] for b in row] for row in BROWS], float)
    features = (art_positions[:, [11,12,13,14,17]] - art_positions[2, [11,12,13,14,17]]) * .53
    nose_from_mouth = (np.array(NOSES) - art_positions[:,17]) * .53
    # Position the painted bend, then keep the highlight center under the eyes.
    nose_from_mouth[:,1] -= 1.5
    rows = np.column_stack((features.reshape(5,10), lengths/lengths[2], heights/heights[2],
                            brow_width/brow_width[2], nose_from_mouth))
    ears = np.loadtxt(work / "ear-keys.csv", delimiter=",")
    expanded_ears = [[a, *(np.interp(a, ears[:, 0], col) for col in ears[:,1:].T)]
                     for a in (-30, *range(-16,17,4), 30)]
    np.savetxt(work / "ear-keys.csv", expanded_ears, delimiter=",")
    with (work / "art-face-keys.csv").open("w", encoding="ascii", newline="") as out:
        writer = csv.writer(out)
        for angle in (-30, *range(-16,17,4), 30):
            key = [float(np.interp(angle, ANGLES, field)) for field in rows.T]
            writer.writerow([angle, *key])


def replace(code, old, new):
    if code.count(old) != 1:
        raise ValueError(f"Expected one source marker: {old}")
    return code.replace(old, new, 1)


def edit_rig(code):
    code = code.replace("tracking-v8", "tracking-v10").replace("表情・追従 v8", "表情・追従 v10")
    code = replace(code, "    CTextureAtlas atlas;", "    CTextureAtlas atlas;\n    final Map<Float,double[]> artKeys = new HashMap<>();")
    code = replace(code, "var affectEye=withValues(x,-30,-16,-8,0,8,16,30);",
        """var affectEye=withValues(x,-30,-16,-12,-8,-4,0,4,8,12,16,30);
        for(var key:csv("art-face-keys.csv"))artKeys.put((float)key[0],key);""")
    code = replace(code, "double[] difference=turnControls.get(k);", "double[] difference=artKeys.get(k);")
    code = replace(code, '        var turnControls=new HashMap<Float,double[]>();\n        for(var entry:csv("feature-turn.csv"))turnControls.put((float)entry[0],entry);\n','')
    code = replace(code, "applyJawCorrection(xy,i,(float)weights[0]);",
        """applyJawCorrection(xy,i,(float)weights[0]);
        float turn=Math.max(-1,Math.min(1,(float)weights[0]/16));
        float px=xy[i]*.9375f+20,py=xy[i+1]*.9375f;
        float tip=jawWindow(px,317+turn*24,5,26)*fade((py-105)/28)*(1-fade((py-139)/15));
        xy[i]+=turn*tip*3.6f/.9375f;
        xy[i+1]+=tip*Math.abs(turn)*1.1f/.9375f;""")
    # The aperture drives both lash and sclera; the existing iris clipping and gaze remain live.
    code = code.replace('float far=Math.max(0,side.equals("R")?-turn:turn);',
                        'int col=side.equals("R")?0:1;\n            double[] fit=artKeys.get(v.get(2));')
    code = replace(code, 'xy[i]=CX+(xy[i]-CX)*(1-.49f*far);\n                float heightScale=openness*(1-.24f*happy+.21f*v.get(3));',
        """xy[i]=CX+(xy[i]-CX)*(float)fit[11+col];
                float heightScale=openness*(float)fit[13+col]*(1-.24f*happy+.27f*v.get(3));""")
    code = replace(code, 'float far=Math.max(0,side.equals("R")?-v.get(2)/16:v.get(2)/16);',
                   'int col=side.equals("R")?0:1;\n            double[] fit=artKeys.get(v.get(2));')
    code = replace(code, 'xy[i]=CX+(xy[i]-CX)*(1-.49f*far);',
                   'xy[i]=CX+(xy[i]-CX)*(float)fit[11+col];')

    code = replace(code, "BuildNagi.Key value) throws Exception", "BuildNagi.Key value,BuildNagi.Key yaw) throws Exception")
    code = replace(code, "featureForms(brow,List.of(value)", "featureForms(brow,List.of(value,yaw)")
    code = replace(code, 'float x=(xy[i]-CX)/12;','float x=(xy[i]-CX)/12;\n                xy[i]=CX+(xy[i]-CX)*(float)artKeys.get(v.get(1))[side.equals("R")?15:16];')
    code = replace(code, 'brow("R",places[2],browR);', 'brow("R",places[2],browR,affectEye);')
    code = replace(code, 'brow("L",places[3],browL);', 'brow("L",places[3],browL,affectEye);')
    code = replace(code, "BuildNagi.Key smile,BuildNagi.Key thought)", "BuildNagi.Key smile,BuildNagi.Key thought,BuildNagi.Key surprise)")
    code = replace(code, "featureForms(cavity,keys,", "featureForms(cavity,List.of(open,width,smile,surprise),")
    code = replace(code, 'return fade(v.get(0)/.17f);\n        });',
        """return fade(v.get(0)/.17f)*(1-roundMouth(v.get(0),v.get(3)));
        });
        var round=face("OriginalRoundMouth","ArtRound",13,15,4,6,place);
        featureForms(round,List.of(open,surprise),158,13,15,4,6,(xy,v)->{
            float factor=.57f+Math.min(.34f,v.get(0))*1.9f;
            for(int i=0;i<xy.length;i+=2){
                xy[i]=CX+(xy[i]-CX)*factor;
                xy[i+1]=CY+(xy[i+1]-CY)*factor;
            }
            return fade(v.get(0)/.17f)*roundMouth(v.get(0),v.get(1));
        });""")
    code = replace(code, 'mouth(places[4],open,width,smile,thought);',
        """mouth(places[4],open,width,smile,thought,surprise);
        originalNoses(places[4],affectEye);""")
    code = replace(code, "    void ears(", """    static float roundMouth(float open,float surprise){
        return surprise*(1-fade((open-.24f)/.42f));
    }

    void originalNoses(CDeformerGuid mouth,BuildNagi.Key yaw) throws Exception {
        for(int i=0;i<5;i++){
            final int index=i;
            var nose=face("ArtV2Nose"+i,"ArtNose"+i,12,18,4,4,mouth);
            featureForms(nose,List.of(yaw),149,12,18,4,4,(xy,v)->{
                float angle=v.get(0);
                double[] key=artKeys.get(angle);
                for(int j=0;j<xy.length;j+=2){
                    xy[j]+=key[17];
                    xy[j+1]+=key[18];
                }
                float slot=Math.max(0,Math.min(4,angle/8+2));
                return Math.max(0,1-Math.abs(slot-index));
            });
        }
    }

    void ears(""")
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v8_work", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    args.work.mkdir(parents=True, exist_ok=True)
    sprite_names = {row[0] for row in csv.reader((args.v8_work / "sprites.csv").read_text().splitlines())}
    shared = ("placements.csv", "sprites.csv", "ear-keys.csv", "head-landmarks.csv", "head-warp.csv",
              "manifest.json", "wave.motion3.json", "explain.motion3.json", "bow.motion3.json", "shift.motion3.json")
    for name in (*shared, *(name + ".png" for name in sprite_names)):
        copyfile(args.v8_work / name, args.work / name)
    v2 = load_v2()
    v2.artistic_assets(ART, args.work)
    for name in ("EarL", "EarR", "EarOpening"):
        copyfile(args.v8_work / (name + ".png"), args.work / (name + ".png"))
    study_and_noses(args.work, ROOT / "parts")
    smooth_keys(args.work, v2)
    erase_painted_noses(args.work)
    code = (args.v8_work / "TrackingModel.java").read_text(encoding="utf-8")
    (args.work / "TrackingModel.java").write_text(edit_rig(code), encoding="utf-8")


if __name__ == "__main__":
    main()
