"""Compare registered art v2 and the v10 Core render at five head turns."""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from verify_v10 import ART_KEYS, BG, CREDIT, OUT, ROOT, audit, label, tile, tracking

# Visual landmarks read on the same 640 x 960 coordinate grid. Eye = iris
# center, nose = nose-tip stroke, mouth = center of the closed line,
# collar = base of the V at the skin, ribbon = center of the knot.
LANDMARKS = {
    -16: (((275,139),(309,139),(279,155),(291,171),(322,226),(322,240)),
          ((277,141),(309,142),(277,156),(295,172),(308,224),(310,235))),
     -8: (((294,138),(333,138),(310,155),(316,170),(322,226),(322,240)),
          ((292,141),(334,142),(314,155),(320,172),(319,224),(320,235))),
      0: (((302,138),(344,138),(322,155),(323,170),(322,227),(323,239)),
          ((301,141),(342,141),(325,155),(324,171),(323,224),(323,235))),
      8: (((305,138),(347,138),(330,155),(327,170),(320,226),(321,239)),
          ((304,141),(345,141),(333,155),(331,171),(324,224),(324,235))),
     16: (((337,138),(370,139),(364,155),(356,170),(324,228),(324,240)),
          ((336,141),(370,141),(369,155),(359,171),(342,225),(347,235))),
}
SHOULDERS = {
    -16: ((231,409),(234,402)), -8: ((231,410),(235,404)), 0: ((231,411),(236,404)),
      8: ((226,410),(236,403)), 16: ((231,408),(238,406)),
}
FEATURES = ("eye_screen_left", "eye_screen_right", "nose", "mouth", "collar_v", "ribbon_knot")
HEAD_AND_SHOULDERS = (216, 44, 427, 269)
FACE = (253, 125, 387, 181)
UNIFORM = (219, 192, 423, 269)
COLORS = ((0, 149, 143), (224, 69, 43))


def neck_at_y200(image):
    r,g,b = np.asarray(image)[200,270:374].astype(int).T
    x = np.flatnonzero((r > 135) & (r-g > 12) & (r-b > 16)) + 270
    return (int(x.min()), int(x.max()))


def ribbon_bounds(image):
    r,g,b = np.asarray(image)[224:270,262:381].astype(int).transpose(2,0,1)
    y,x = np.where((g-r > 17) & (b-r > 26) & (g > 45) & (g < 185) & (b >= g-8))
    return {"left_x": int(x.min()+262), "right_x": int(x.max()+262),
            "width_px": int(np.ptp(x)+1), "visible_pixels": len(x)}


def measures(art, model):
    results = []
    for angle, a, b in zip(ART_KEYS, art, model, strict=True):
        points = {
            name: {"art": axy, "v10": bxy, "delta_xy_px": [bxy[i]-axy[i] for i in range(2)]}
            for name, axy, bxy in zip(FEATURES, *LANDMARKS[angle], strict=True)
        }
        necks = [neck_at_y200(im) for im in (a,b)]
        shoulders = SHOULDERS[angle]
        results.append({"angle_x": angle, "points": points,
                        "neck_y200": dict(zip(("art","v10"), necks)),
                        "neck_center_delta_x_px": (sum(necks[1])-sum(necks[0]))/2,
                        "shoulders_y235": dict(zip(("art","v10"), shoulders)),
                        "shoulders_width_delta_px": (shoulders[1][1]-shoulders[1][0])-
                                                    (shoulders[0][1]-shoulders[0][0]),
                        "ribbon_y224_to269": {"art": ribbon_bounds(a), "v10": ribbon_bounds(b)}})
    tracking.dump(OUT/"face-uniform-position-measurements.json", {
        "camera_px": [640,960],
        "registration": "Existing crown and chin height, horizontal bow anchor from the face-turn audit.",
        "measurement": "Visual pixel readings for the eye/nose/mouth/collar/knot and shoulder outlines; "
                       "skin mask for neck at y200, teal color mask for visible ribbon width in the shared crop.",
        "directions": results,
    })


def marked_overlay(art, model, angle, width):
    box = HEAD_AND_SHOULDERS
    im = tile(Image.blend(art,model,.5),box,width)
    draw = ImageDraw.Draw(im)
    scale = width / (box[2]-box[0])
    def at(x,y):
        return ((x-box[0])*scale,(y-box[1])*scale)
    for k, (pic, color) in enumerate(zip((art,model), COLORS, strict=True)):
        for i,(x,y) in enumerate(LANDMARKS[angle][k]):
            u,v = at(x,y)
            if i < 4:
                draw.ellipse((u-3,v-3,u+3,v+3), fill=color,outline="white")
            else:
                draw.rectangle((u-3,v-3,u+3,v+3), fill=color,outline="white")
        for y, spans in ((200, neck_at_y200(pic)), (235, SHOULDERS[angle][k])):
            for x in spans:
                u,v = at(x,y)
                draw.line((u,v-5,u,v+5), fill=color,width=2)
    return im


def overview(art,model):
    page=Image.new("RGB",(1365,968),BG)
    draw=ImageDraw.Draw(page)
    label(draw, 14, 7, "瀬尾凪　5方向の顔・首・襟・肩・リボン", 28)
    label(draw, 14, 46, "同じ画角で原画v2と試作v10を比較", 17)
    for y,caption in ((95,"原画v2"),(368,"試作v10"),(641,"重ね合わせ")):
        label(draw, 12, y+3, caption, 15)
    for i,(a,b,angle) in enumerate(zip(art,model,ART_KEYS,strict=True)):
        x=111+i*247
        label(draw,x+88,72,f"{angle:+d}°",18)
        for y,im in ((95,a),(368,b)):
            page.paste(tile(im,HEAD_AND_SHOULDERS,240),(x,y))
        page.paste(marked_overlay(a,b,angle,240),(x,641))
    label(draw, 15, 915, "青緑　原画v2　朱　試作v10　　丸：目・鼻・口　四角：襟中央・結び目　縦線：首・肩の外縁", 15)
    label(draw, 15, 942, CREDIT, 14)
    page.save(OUT/"face-uniform-five-angle-overlay.png", optimize=True)


def details(art,model):
    page=Image.new("RGB",(1415,701),BG)
    draw=ImageDraw.Draw(page)
    label(draw, 14, 8, "瀬尾凪　顔と衣装の拡大比較", 28)
    label(draw, 14, 44, "目・鼻・閉口線", 17)
    label(draw, 14, 380, "首・襟・肩・リボン", 17)
    for y,caption in ((95,"原画v2"),(224,"試作v10"),(414,"原画v2"),(555,"試作v10")):
        label(draw, 12, y+5, caption, 15)
    for i,(a,b,angle) in enumerate(zip(art,model,ART_KEYS,strict=True)):
        x=111+i*260
        label(draw,x+96,67,f"{angle:+d}°",18)
        for y,im,box in ((95,a,FACE),(224,b,FACE),(414,a,UNIFORM),(555,b,UNIFORM)):
            page.paste(tile(im,box,250),(x,y))
    label(draw, 15, 675, CREDIT, 14)
    page.save(OUT/"face-uniform-five-angle-details.png", optimize=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work",type=Path)
    parser.add_argument("cubism",type=Path)
    args=parser.parse_args()
    work=args.work.resolve()
    refs=[audit.aligned_reference(stem) for stem in audit.STEMS]
    frames=tracking.render(ROOT/"runtime",[tracking.row(ParamAngleX=a) for a in ART_KEYS],
                           work,work,args.cubism,"v10-uniform-comparison")
    modeled=[Image.fromarray(frame) for frame in frames]
    measures(refs,modeled)
    overview(refs,modeled)
    details(refs,modeled)


if __name__ == "__main__":
    main()
