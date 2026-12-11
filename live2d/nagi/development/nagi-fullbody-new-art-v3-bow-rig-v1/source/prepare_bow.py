"""Register the v3 bow drawings and bake a single contour for each frame."""
import argparse
import bisect
import csv
from dataclasses import dataclass
import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from psd_tools import PSDImage

FPS = 30
KEYS = ((0, "idle"), (4, "idle"), (13, "bow-01"), (24, "bow-02"),
        (37, "bow-03"), (46, "bow-03"), (58, "bow-04"), (71, "idle"), (80, "idle"))
X0, Y0, X1, Y1 = 176, 42, 465, 987
W, H = X1-X0, Y1-Y0
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
GRID = np.dstack((X, Y))
CORNERS = [(0, 0), (W-1, 0), (W-1, H-1), (0, H-1)]
GROUND = [(x, y-Y0) for y in (850, 923, 982) for x in (10, 75, 144, 218, W-11)]


def smooth(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)


def blend(a, b, t):
    return a+(b-a)*t


def center(b):
    x0, y0, x1, y1 = b
    return np.array([(x0+x1)/2, (y0+y1)/2], dtype=np.float32)


def anchors(art, boxes, rig):
    def box(name):
        return boxes[name]

    head = np.where(art[:, :, 3] > 128)[0].min()+Y0
    face = box("FaceSkin")
    bangs = box("FrontBangs")
    ribbon = box("Ribbon")
    skirt = box("Skirt")
    points = [(320, head), (286, head+11), (355, head+11),
              (278, bangs[1]+22), (367, bangs[1]+22),
              (282, face[3]-38), (362, face[3]-38),
              (320, face[3]-7)]
    for eye in ("Eye_R", "Eye_L"):
        x0,y0,x1,y1 = box(eye)
        cx, cy = center(box(eye))
        points.extend(((x0+2, cy), (cx, y0-3), (x1-2, cy), (cx, y1+3)))
    for layer in ("Nose", "Mouth"):
        points.append(center(box(layer)))
    points.extend(((320, ribbon[1]-13), (320, ribbon[1]+20), (320, ribbon[3]-4),
                   (ribbon[0]+2, (ribbon[1]+ribbon[3])/2),
                   (ribbon[2]-2, (ribbon[1]+ribbon[3])/2),
                   (296, 380), (343, 380),
                   (skirt[0]+10, skirt[3]-15), (320, skirt[3]-3),
                   (skirt[2]-10, skirt[3]-15)))
    for side in ("R", "L"):
        shoulder, elbow, wrist = (np.array(rig[side][part]) for part in ("shoulder", "elbow", "wrist"))
        sign = -1 if side == "R" else 1
        cuff = box("Cuff_"+side)
        hand = box("Hand_"+side)
        hand_center = center(hand)
        fore = blend(elbow, wrist, .57)
        points.extend((shoulder, elbow, fore, (fore[0]+sign*14, fore[1]),
                       (cuff[0]+2, cuff[1]+10), (cuff[2]-2, cuff[1]+10),
                       wrist, hand_center, (hand_center[0], hand[3]-7),
                       (hand[0]+4, hand_center[1]+8), (hand[2]-4, hand_center[1]+8)))
    shifted = np.asarray(points, dtype=np.float32)-[X0,Y0]
    return np.asarray([*CORNERS, *GROUND, *shifted], dtype=np.float32)


def warp_maps(a, b, t):
    target = blend(a,b,t)
    mesh = cv2.Subdiv2D((0,0,W,H))
    # Corner anchors and garment controls define a shared triangle mesh.
    for x,y in target:
        mesh.insert((float(x),float(y)))
    lookup = {tuple(np.round(p,3)): i for i,p in enumerate(target)}
    maps = [GRID.copy(),GRID.copy()]
    for coords in mesh.getTriangleList().reshape(-1,3,2):
        ids = [lookup.get(tuple(np.round(p,3))) for p in coords]
        if None in ids:
            continue
        x,y,w,h = cv2.boundingRect(coords)
        region = GRID[y:y+h,x:x+w]
        mask = np.zeros((h,w), np.uint8)
        cv2.fillConvexPoly(mask,np.rint((coords-[x,y])*256).astype(np.int32),
                           1, lineType=cv2.LINE_8, shift=8)
        for output, source in zip(maps,(a,b)):
            matrix = cv2.getAffineTransform(coords,source[ids])
            warped = region @ matrix[:,:2].T + matrix[:,2]
            np.copyto(output[y:y+h,x:x+w], warped, where=mask[...,None]!=0)
    return maps


def alpha_distance(opacity):
    inside = (opacity>.5).astype(np.uint8)
    return (cv2.distanceTransform(inside,cv2.DIST_L2,5)
            - cv2.distanceTransform(1-inside,cv2.DIST_L2,5)
            + (opacity-.5)*.5)


def remap(array, mapping, border=0):
    return cv2.remap(array,mapping,None,cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT,borderValue=border)


def art_layer(layers, names):
    im = Image.new("RGBA",(W,H))
    for name in names:
        layer = layers[name]
        im.alpha_composite(layer.topil().convert("RGBA"),(layer.left-X0,layer.top-Y0))
    return np.array(im)


def biggest(mask):
    _, ids, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
    return ids == 1+np.argmax(stats[1:,cv2.CC_STAT_AREA])


@dataclass
class Arm:
    image: np.ndarray
    points: np.ndarray


def arm_from(art, layers, rig, side):
    labels = [part+"_"+side for part in ("UpperSleeve","ForeSleeve","Cuff","Hand")]
    layer = art_layer(layers, labels)
    fabric = (layer[:,:,3]>100) & (art[:,:,0]>131)
    edge = cv2.dilate(fabric.astype(np.uint8),np.ones((5,5),np.uint8))>0
    mask = biggest((layer[:,:,3]>100) & edge)
    # Reuse the source's antialiasing at the outer sleeve and fingers.
    opacity = np.where(mask,art[:,:,3],0)
    layer[:,:,:3] = art[:,:,:3]
    layer[:,:,3] = opacity
    elbow = np.asarray(rig[side]["elbow"])
    wrist = np.asarray(rig[side]["wrist"])
    shoulder = np.asarray(rig[side]["shoulder"])
    hand_box = layers["Hand_"+side].bbox
    palm = center(hand_box)
    tip = np.array([palm[0],hand_box[3]-5])
    axis = tip-wrist
    points = [shoulder,elbow,blend(elbow,wrist,.6),wrist,palm,tip,tip+axis*.45]
    points = np.asarray(points,dtype=np.float32)-[X0,Y0]
    if np.any(np.diff(points[:,1])<=0):
        raise ValueError("Arm controls must follow the sleeve down to the fingers")
    return Arm(layer,points)


def without_arms(art, arms, plate=None):
    base = Image.fromarray(art.copy())
    mask = np.maximum.reduce([arm.image[:,:,3] for arm in arms])
    # Expand the removed area slightly so an antialiased arm rim can't
    # remain on the skirt when the forearm moves away.
    mask = cv2.dilate(mask, np.ones((3,3),np.uint8)).astype(np.float32)/255
    fade = smooth((Y+Y0-424)/54)
    donor = Image.fromarray(plate) if plate is not None else Image.new("RGBA",(W,H))
    return np.array(Image.composite(donor,base,Image.fromarray(np.uint8(mask*fade*255))))


def render_arm(a,b,t,body_maps):
    target = blend(a.points,b.points,t)

    def sleeve_map(source):
        # Sample monotonically along the sleeve, cuff and palm. Keeping the
        # entire width of each row on one mapping prevents a second hand.
        y = np.interp(Y[:,0],target[:,1],source[:,1])
        upper = Y[:,0]<target[0,1]
        lower = Y[:,0]>target[-1,1]
        y[upper] = Y[upper,0]+source[0,1]-target[0,1]
        y[lower] = Y[lower,0]+source[-1,1]-target[-1,1]
        offset = np.interp(Y[:,0],target[:,1],source[:,0]-target[:,0])
        return np.dstack((X+offset[:,None],np.broadcast_to(y[:,None],Y.shape))).astype(np.float32)

    follow_arm = smooth((Y+Y0-430)/53)[...,None]
    ma,mb = (blend(body_map,sleeve_map(arm.points),follow_arm)
             for arm,body_map in zip((a,b),body_maps))
    ca,cb = (layer.image.astype(np.float32)/255 for layer in (a,b))
    aa,ab = (layer[:,:,3] for layer in (ca,cb))
    ca,cb = (remap(layer[:,:,:3]*alpha[...,None],mapping)
             for layer,alpha,mapping in ((ca,aa,ma),(cb,ab,mb)))
    xa,xb = remap(aa,ma),remap(ab,mb)
    da,db = remap(alpha_distance(aa),ma,-128),remap(alpha_distance(ab),mb,-128)
    line = edge_mix(ca*255,cb*255,t)
    hand_y = target[3,1]
    hand_area = smooth((Y-hand_y+10)/22)
    pick = float(t>=.5)
    texture = blend(line,pick,hand_area)
    silhouette = blend(t,pick,hand_area)
    alpha = np.clip(blend(da,db,silhouette)*.7+.5,0,1)
    alpha *= (np.maximum(xa,xb)>.01)*smooth((Y+Y0-424)/54)
    weight = xa*(1-texture)+xb*texture
    main = blend(ca,cb,texture[...,None])/np.maximum(weight[...,None],1e-5)
    fallback = (ca+cb)/np.maximum((xa+xb)[...,None],1e-5)
    rgb = np.where(weight[...,None]>.02,main,fallback)
    return Image.fromarray(np.uint8(np.rint(np.dstack((np.clip(rgb,0,1),alpha))*255)))


class Pose:
    def __init__(self, art, boxes, rig):
        self.art = art
        self.points = anchors(art,boxes,rig)
        self.boxes = boxes
        self.rig = rig

    def set_color(self, art):
        self.alpha = art[:,:,3].astype(np.float32)/255
        self.premul = art[:,:,:3].astype(np.float32)*self.alpha[...,None]
        self.distance = alpha_distance(self.alpha)

    def color(self, mapping):
        coverage = remap(self.alpha,mapping)
        color = remap(self.premul,mapping)/np.maximum(coverage[...,None],1e-5)
        return color, coverage


def oval(cx, cy, rx, ry):
    d = np.hypot((X+X0-cx)/rx,(Y+Y0-cy)/ry)
    return 1-smooth((d-.76)/.28)


def edge_mix(color_a, color_b, t):
    gray_a = cv2.cvtColor(color_a,cv2.COLOR_RGB2GRAY)
    gray_b = cv2.cvtColor(color_b,cv2.COLOR_RGB2GRAY)
    gap = cv2.GaussianBlur(np.abs(gray_a-gray_b),(5,5),0)
    # Preserve one set of strokes when the source colors diverge at a line.
    weight = smooth((gap-4)/30)
    return blend(t,smooth((t-.36)/.28),weight)


def interpose(a,b,t,transition):
    if t <= 0 or a is b:
        return a.art
    if t >= 1:
        return b.art
    separation = transition in (("idle","bow-01"),("bow-04","idle"))
    a.set_color(a.clean if separation else a.art)
    b.set_color(b.clean if separation else b.art)
    ma,mb = warp_maps(a.points,b.points,t)
    if separation:
        body_maps = warp_maps(a.body_points,b.body_points,t)
        lower = smooth((Y+Y0-434)/70)[...,None]
        ma,mb = (blend(top,bottom,lower) for top,bottom in zip((ma,mb),body_maps))
    ca,aa = a.color(ma)
    cb,ab = b.color(mb)
    spatial = edge_mix(ca,cb,t)
    silhouette_mix = np.full_like(aa,t)
    if transition in (("bow-02","bow-03"),("bow-03","bow-04")):
        face = blend(center(a.boxes["FaceSkin"]),center(b.boxes["FaceSkin"]),t)
        ribbon = blend(center(a.boxes["Ribbon"]),center(b.boxes["Ribbon"]),t)
        eye = blend(center(a.boxes["Eye_R"]),center(b.boxes["Eye_R"]),t)
        eye_weight = float(t>=.52)
        # Keep the eyelids and iris on the same drawing during the blink.
        spatial = blend(spatial,eye_weight,oval(face[0],eye[1],57,27))
        spatial = blend(spatial,eye_weight,oval(ribbon[0],ribbon[1]-13,54,46))
    da,db = remap(a.distance,ma,-128),remap(b.distance,mb,-128)
    alpha = np.clip(blend(da,db,silhouette_mix)*.7+.5,0,1)
    alpha *= np.maximum(aa,ab)>.01
    # Color can only come from a source with coverage at this point.
    weight_a,weight_b = aa*(1-spatial),ab*spatial
    zero = (weight_a+weight_b)<.01
    weight_a = np.where(zero,aa,weight_a)
    weight_b = np.where(zero,ab,weight_b)
    rgb = (ca*weight_a[...,None]+cb*weight_b[...,None])/np.maximum(
           (weight_a+weight_b)[...,None],1e-5)
    image = Image.fromarray(np.uint8(np.rint(np.dstack((np.clip(rgb,0,255),alpha*255)))))
    if separation:
        for arm_a,arm_b in zip(a.arms,b.arms):
            image.alpha_composite(render_arm(arm_a,arm_b,t,(ma,mb)))
    return np.asarray(image)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("art","parts","work"):
        parser.add_argument(name,type=Path)
    args = parser.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    rigs = json.loads((args.parts/"verification.json").read_text(encoding="utf-8"))
    poses = {}
    for name in dict.fromkeys(name for _,name in KEYS):
        with Image.open(args.art/(name+".png")) as image:
            image = image.convert("RGBA")
            left,top,right,bottom = image.getchannel("A").getbbox()
            if not (X0<=left and Y0<=top and right<=X1 and bottom<=Y1):
                raise ValueError(f"Artwork exceeds the sprite crop: {name}")
            art = np.array(image.crop((X0,Y0,X1,Y1)))
        layers = {layer.name: layer for layer in PSDImage.open(args.parts/"psd"/(name+".psd"))}
        boxes = {label:layer.bbox for label,layer in layers.items()}
        rig = rigs[name]["arm_pivots_px"]
        pose = Pose(art,boxes,rig)
        if name in ("idle","bow-01","bow-04"):
            pose.arms = [arm_from(art,layers,rig,side) for side in ("R","L")]
            pose.body_points = np.concatenate((pose.points[:-22],
                                                pose.points[-22:-20],pose.points[-11:-9]))
            donor = poses["idle"].clean if name!="idle" else None
            pose.clean = without_arms(art,pose.arms,donor)
        poses[name] = pose
    keys = [f for f,_ in KEYS]
    sprites, frame_ids, used = [], [], {}
    for frame in range(keys[-1]+1):
        right = bisect.bisect_left(keys,frame)
        if frame in keys:
            name = KEYS[right][1]
            art = poses[name].art
        else:
            start,a = KEYS[right-1]
            end,b = KEYS[right]
            name = a if a==b else None
            art = interpose(poses[a],poses[b],float(smooth((frame-start)/(end-start))),(a,b))
        if name is not None and name in used:
            frame_ids.append(used[name])
            continue
        idx = len(sprites)
        if name is not None:
            used[name] = idx
        sprite = f"Bow{idx:02d}"
        Image.fromarray(art).save(args.work/(sprite+".png"),compress_level=3)
        sprites.append((sprite,X0,Y0))
        frame_ids.append(idx)
    with (args.work/"sprites.csv").open("w",newline="",encoding="ascii") as out:
        csv.writer(out).writerows(sprites)
    (args.work/"frames.json").write_text(json.dumps({"fps":FPS,"frames":frame_ids,
         "keys":KEYS,"canvas":[640,1024],"crop":[X0,Y0,X1,Y1]},indent=2)+"\n")
    segments = [0,0]
    for frame,idx in enumerate(frame_ids[1:],1):
        segments.extend((2,frame/FPS,idx))
    motion = {"Version":3,"Meta":{"Duration":keys[-1]/FPS,"Fps":FPS,"Loop":False,
              "AreBeziersRestricted":True,"CurveCount":1,"TotalSegmentCount":keys[-1],
              "TotalPointCount":keys[-1]+1,"UserDataCount":0,"TotalUserDataSize":0,
              "FadeInTime":0,"FadeOutTime":0},
              "Curves":[{"Target":"Parameter","Id":"ParamNagiBowFrame","Segments":segments}]}
    (args.work/"bow.motion3.json").write_text(json.dumps(motion,indent=2)+"\n")


if __name__=="__main__":
    main()
