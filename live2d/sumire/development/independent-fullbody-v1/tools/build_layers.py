"""Register soles and bake new artwork into editable SDK 5.0 texture layers."""
import argparse
import csv
import json
from pathlib import Path
import sys
import cv2
import numpy as np
from PIL import Image

MODEL = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(MODEL))
from contour_blend import ArmRig, BowLower, Guide, body_marks, clean_arm, face_marks, separate_arm
ART = MODEL/"art"
REF = MODEL.parents[1]/"v03-full-body-draft/sumire-full-body-front-draft.png"
W,H = 768,1152
Y,X = np.indices((H,W),dtype=np.float32)
SIZE = (W,H)
GROUND = 1487*.75
SHOE_TOP = 1016
MOTION = "ParamSumireGesture"
ANGLE = "ParamAngleX"
MOUTH = "ParamMouthOpenY"
BLINK_L,BLINK_R = "ParamEyeLOpen","ParamEyeROpen"
WRIST = "ParamSumireWave"
BREATH = "ParamBreath"
ACTIONS = {"wave":4,"palm":4,"bow":4,"weight":6}
INTERVALS = {"wave":[5,6,5,5,6],"palm":[12,6,5,5,6],
             "bow":[5,4,4,8,16],"weight":[4,4,4,4,4,4,4]}
EYES = ((354,153),(410,153)) # v03 eyes in the 768-pixel canvas

def table(path):
    with path.open(encoding="utf-8",newline="") as stream:
        return list(csv.DictReader(stream,delimiter="\t"))

def write(path, keys, records):
    with path.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,delimiter="\t",lineterminator="\n")
        writer.writerow(keys)
        writer.writerows(records)

def smooth(a):
    a=np.clip(a,0,1)
    return a*a*(3-2*a)

def premul(img):
    a=np.asarray(img,dtype=np.float32)/255
    a[:,:,:3]*=a[:,:,3:4]
    return a

def rgba(a):
    rgb=np.divide(a[:,:,:3],a[:,:,3:4],out=np.zeros_like(a[:,:,:3]),where=a[:,:,3:4]>.001)
    return np.rint(np.concatenate((rgb,a[:,:,3:4]),axis=2).clip(0,1)*255).astype(np.uint8)

def remap(a,x,y):
    return cv2.remap(a,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT)

def register_feet(a, incoming, reference, base):
    an=np.asarray(incoming,dtype=np.float32)*.75
    bn=np.asarray(reference,dtype=np.float32)*.75
    lateral=smooth((X-373)/22)
    offset=(bn[0]-an[0])[:,None,None]*(1-lateral)+(bn[1]-an[1])[:,None,None]*lateral
    progress=smooth((Y-709)/272)
    fixed=remap(a, X-offset[0]*progress,Y-offset[1]*progress)
    mix=smooth((Y-926)/(SHOE_TOP-10-926))[...,None]
    return fixed*(1-mix)+base*mix

def gate(param, entries):
    return param+":"+ ",".join(f"{x:g}={y:g}" for x,y in sorted(dict(entries).items()))

def cel_gate(axis, phase, start, stop, feather):
    return gate(axis,[(start,0),(max(start,phase-feather),0),(phase,1),
                      (min(stop,phase+feather),0),(stop,0)])

def between_gate(axis, points, pos):
    left=max(0,pos-1)
    right=min(len(points)-1,pos+1)
    values={x:0 for x in (points[0],points[left],points[right],points[-1])}
    value=points[pos]
    values[value]=1
    if right!=pos:
        # A full-opacity lower cel supports the incoming one. Complementary
        # opacities alone would dim the overlapping hair and glasses.
        values[points[right]-.08]=1
    return gate(axis, values.items())

def expression_patch(source, origin, target, size, scale=.70):
    # Independently mesh the selected eye or mouth, avoiding the glasses rim.
    px,py = origin
    x,y = target
    mapped=remap(source,(X-x)/scale+px,(Y-y)/scale+py)
    w,h=size
    distance=((X-x)/w)**2+((Y-y)/h)**2
    mapped*= (1-smooth((distance-.50)/.50))[...,None]
    return mapped

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("output",type=Path)
    out=parser.parse_args().output
    out.mkdir(parents=True,exist_ok=True)
    cv2.setNumThreads(3)
    rows=[]
    def add(id,a,order,*axes,rotation=""):
        im=Image.fromarray(rgba(a))
        rect=im.getbbox()
        if not rect:
            raise ValueError(id)
        im.crop(rect).save(out/(id+".png"),compress_level=3)
        rows.append((id,*rect,order,";".join(axes) or "-",rotation or "-"))
    def add_grid(id,art,order,keys,pose,*axes,rotation="",spacing=22,shape_axis=MOTION):
        add(id,art,order,*axes,rotation=rotation)
        _,l,t,r,b,*_=rows[-1]
        cols=max(3,(r-l+spacing-1)//spacing+1)
        lines=max(3,(b-t+spacing-1)//spacing+1)
        coords=np.asarray(np.meshgrid(np.linspace(l,r,cols),np.linspace(t,b,lines)))
        with (out/(id+".grid")).open("w",encoding="utf-8") as stream:
            source = "" if shape_axis == MOTION else f"\t{shape_axis}"
            stream.write(f"{cols}\t{lines}{source}\n")
            for key in keys:
                points=pose(coords,key)
                stream.write(f"{key:g}\t"+"\t".join(f"{x:.4f}" for x in points.ravel())+"\n")
    def open_body(p):
        return premul(Image.open(p).convert("RGBA").resize(SIZE,Image.Resampling.LANCZOS))
    base=open_body(REF)
    feet={}
    for r in table(ART/"shoe-contact.tsv"):
        feet.setdefault(r["pose"],[]).append((float(r["x"]),float(r["y"])))
    anchors=[]
    for row in range(2):
        mask=(base[int(GROUND)-9:int(GROUND)+2,:,3]>.55).any(axis=0)
        inds=np.where(mask & ((np.arange(W)<W//2) if row==0 else (np.arange(W)>=W//2)))[0]
        yy=np.where(base[:,inds,3]>.70)[0]
        anchors.append((float((inds[0]+inds[-1])/2/.75),float(yy.max()/.75)))
    shoes=base.copy()
    shoes[:SHOE_TOP-10]=0
    add("ShoesFixed",shoes,750)

    def isolate(a,y0,y1):
        b=np.zeros_like(a)
        b[y0:y1]=a[y0:y1]
        return b

    neutral_keys=[(0,1)]
    quiet_or_arm=[(0,1)]
    arm_keys=[(0,0)]
    cursor=1
    for action,intervals in INTERVALS.items():
        last=cursor+sum(intervals)
        enabled=action in ("wave","palm")
        edge=1 if action=="bow" else .02
        if enabled:
            neutral_keys.extend([(cursor-.02,1),(cursor,0),(last,0),(last+.02,1)])
            arm_keys.extend([(cursor-.02,0),(cursor,1),(last,1),(last+.02,0)])
        else:
            neutral_keys.extend([(cursor,1),(cursor+edge,0),(last-edge,0),(last,1)])
            arm_keys.extend([(cursor,0),(last,0)])
        quiet_or_arm.extend([(cursor,1),(cursor+1,int(enabled)),(last-1,int(enabled)),(last,1)])
        cursor=last+2
    maximum=cursor-2
    neutral_gate=gate(MOTION,neutral_keys)
    turn_points=[-25,-22,-19,-16,-12,-9,-6,-3,0,3,6,9,12,16,19,22,25]
    front=len(turn_points)//2
    neutral_angle=between_gate(ANGLE,turn_points,front)
    neutral_face_detail=gate(ANGLE,[(-25,0),(-3,0),(0,1),(3,0),(25,0)])

    # Planted legs and the entire neutral body share the fixed baseline.
    add("NeutralLower",isolate(base,376,SHOE_TOP),500,neutral_gate)
    def breathe(grid,amount):
        x,y=grid
        falloff=smooth((y-267)/28)*(1-smooth((y-304)/52))
        # Keep the neckline and the overlap with NeutralLower planted.
        return np.stack((x+2.4*amount*falloff*np.tanh((x-384)/48),
                         y-2.8*amount*falloff),axis=-1)
    add_grid("NeutralUpper",isolate(base,244,384),510,(0,1),breathe,neutral_gate,
             gate(BREATH,[(0,1),(1,1)]),spacing=19,shape_axis=BREATH)
    add("NeutralHead",isolate(base,0,251),520+front,neutral_gate,neutral_angle)
    arm_base,body_holdout=separate_arm("neutral",base,{},GROUND)
    add("ArmActionTorso",isolate(body_holdout,0,SHOE_TOP),498,gate(MOTION,arm_keys))

    # Face artwork is registered on the bow knot so the neckline stays planted.
    landmark={(r["pose"],r["landmark"]):(float(r["registered_x"]),float(r["registered_y"]))
        for r in table(ART/"landmarks.tsv") if r["registered_x"]}
    def mapped_face(id):
        raw=premul(Image.open(ART/"poses"/(id+".png")).convert("RGBA"))
        return remap(raw,(X-384)/.69+320,(Y-273.75)/.69+420)
    direction_names=["direction-01","direction-02","neutral","direction-04","direction-05"]
    direction=[base if name=="neutral" else mapped_face(name) for name in direction_names]
    turn_cels=[direction[0]]
    head_guide=Guide((H,W),face=True)
    for i,(a,b) in enumerate(zip(direction,direction[1:])):
        turn_cels.extend(head_guide.between(a,b,3,face_marks(direction_names[i],landmark),
                                           face_marks(direction_names[i+1],landmark)))
        turn_cels.append(b)
    for i,a in enumerate(turn_cels):
        if i!=front:
            add(f"Turn{i:02d}HairFace",isolate(a,0,251),520+i,neutral_gate,between_gate(ANGLE,turn_points,i))

    # Use the new smile drawing for left/right eyelid replacement, each on its own key.
    expression=mapped_face("expression-02")
    for x,y,side in ((*EYES[0],"R"),(*EYES[1],"L")):
        # The original expression raster is sampled at its registered eye position.
        gx,gy=landmark[("expression-02","eye_screen_left" if side=="R" else "eye_screen_right")]
        source=(round(384+(gx-320)*.69),round(273.75+(gy-420)*.69))
        patch=expression_patch(expression,source,(x,y),(15,10),1)
        add("Eyelid"+side,patch,700,neutral_gate,neutral_face_detail,gate(BLINK_R if side=="R" else BLINK_L,[(0,1),(.35,1),(1,0)]))

    # Use the expression sheet's open mouth closed onto each head position by its own tag.
    sample_point=landmark[("expression-04","mouth")]
    mouth_face=mapped_face("expression-04")
    mouth_raw=(384+(sample_point[0]-320)*.69,273.75+(sample_point[1]-420)*.69)
    def mouth_patch(frame, center):
        patch=expression_patch(mouth_face,mouth_raw,center,(13,8.6),.85)
        # A small circular plate hides the original lip line; the open mouth is
        # sourced from the new expression artwork and has its own drawable.
        x,y=center
        ys=slice(max(0,y-17),y+17)
        xs=slice(max(0,x-15),x+16)
        border=frame[ys,xs,:3]
        sample=mouth_face[int(mouth_raw[1])-17:int(mouth_raw[1])-10,int(mouth_raw[0])-12:int(mouth_raw[0])+12,:3]
        delta=np.median(border.reshape(-1,3),axis=0)-np.median(sample.reshape(-1,3),axis=0)
        patch[:,:,:3]=np.clip(patch[:,:,:3]+delta.clip(-.15,.15)*patch[:,:,3:4],0,1)
        return patch
    def open_spec():
        return gate(MOUTH,[(0,0),(.15,.10),(.40,.75),(1,1)])
    add("NeutralSpeech",mouth_patch(base,(383,192)),705,gate(MOTION,quiet_or_arm),neutral_face_detail,open_spec())

    ticks=range(0,17,4)
    xs,ys=zip(*(face_marks(n,landmark)["mouth"] for n in direction_names))
    for i in range(len(turn_points)):
        if i==front: continue
        center=(round(np.interp(i,ticks,xs)),round(np.interp(i,ticks,ys)))
        # Mouth overlays crossfade locally; each outline is supported by the head.
        left,right=max(0,i-1),min(len(turn_points)-1,i+1)
        points={turn_points[j]:0 for j in (0,left,right,len(turn_points)-1)}
        points[turn_points[i]]=1
        add(f"Turn{i:02d}Speech",mouth_patch(turn_cels[i],center),705+i,neutral_gate,
            gate(ANGLE,points.items()),open_spec())

    poses=[]
    clips=[]
    info={}
    registers={r["pose"]:r for r in table(ART/"art-register.tsv")}
    body_guide=Guide((H,W))
    arm_guide=Guide((H,W),arm=True)
    phase=1
    for action,n in ACTIONS.items():
        outline=[base]
        names=["neutral"]
        for i in range(1,n+1):
            name=f"{action}-{i:02d}"
            art=open_body(ART/"poses"/(name+".png"))
            registered=register_feet(art,feet[name],anchors,base)
            assert np.array_equal(registered[SHOE_TOP:],base[SHOE_TOP:])
            outline.append(registered)
            names.append(name)
        outline.append(base)
        names.append("neutral")
        marks=body_marks(dict(zip(names,outline)),landmark,registers,GROUND)
        if action=="weight":
            keys=(phase+np.r_[0,np.cumsum(INTERVALS[action])]).tolist()
            start,end=keys[0],keys[-1]
            blended_keys=[(start,0),(start+.02,1),*((key,1) for key in keys[1:-1]),
                          (end-.02,1),(end,0)]
            pose_keys=dict(zip(keys,names))
            pose_keys.update({start+.02:"neutral",end-.02:"neutral"})
            weight_gate=gate(MOTION,[(0,0),*blended_keys])
            for id,art,order,axis in (
                    ("WeightBody",isolate(base,0,SHOE_TOP),500,()),
                    ("WeightSpeech",mouth_patch(base,(383,192)),705,(open_spec(),))):
                add_grid(id,art,order,sorted(pose_keys),
                         lambda grid,key:body_guide.pose_grid(grid,marks["neutral"],marks[pose_keys[key]]),
                         weight_gate,*axis)
            info[action]=dict(start=start,end=end,keys=keys[1:-1])
            phase=end+2
            continue
        is_arm=action in ("wave","palm")
        if is_arm:
            keys=(phase+np.r_[0,np.cumsum(INTERVALS[action])]).tolist()
            start,end=keys[0],keys[-1]
            peak_name=names[3]
            peak,_=separate_arm(peak_name,outline[3],registers,GROUND)
            points=[]
            for name in names:
                offset=marks["neutral"]["shoulder_R"]-marks[name]["shoulder_R"]
                points.append({k:v+offset for k,v in marks[name].items()})
            delta=marks["neutral"]["shoulder_R"]-marks[peak_name]["shoulder_R"]
            peak=clean_arm(remap(peak,X-delta[0],Y-delta[1]))
            grip=None
            if action=="wave":
                folded,_=separate_arm(names[4],outline[4],registers,GROUND)
                offset=marks["neutral"]["shoulder_R"]-marks[names[4]]["shoulder_R"]
                grip=(remap(folded,X-offset[0],Y-offset[1]),offset)
                clips.extend([("WaveHand","WaveOpenClip"),("WaveClosedHand","WaveClosedClip"),
                              ("WaveRestHand","WaveRestClip")])
            rig=ArmRig(arm_guide,arm_base,peak,points,keys,peak_name,delta,grip=grip)
            grid_keys=[start-.02,*[i/4 for i in range(start*4,end*4+1)],end+.02]
            for i,(part,art) in enumerate(rig.parts):
                axis=()
                rotation=""
                part_keys=grid_keys
                if action=="wave" and part in ("Hand","ClosedHand","RestHand"):
                    # The hand also has three wrist keys. Keep the gesture
                    # grid small enough for Cubism's two-axis keyforms.
                    part_keys=[start-.02,*range(start,end+1),end+.02]
                    axis=(gate(WRIST,[(-1,1),(0,1),(1,1)]),)
                    pivot={"Hand":rig.peak,"ClosedHand":rig.grip_wrist,"RestHand":rig.rest_wrist}[part]
                    rotation=f"{WRIST}:{pivot[0]}:{pivot[1]}:12"
                opacity=gate(MOTION,[(0,0),*((k,int(start<=k<=end and not part.endswith("Clip"))) for k in part_keys),(maximum,0)])
                add_grid(action.capitalize()+part,art,530+i,part_keys,
                         lambda grid,key:rig.pose(part,grid,key),opacity,*axis,rotation=rotation,
                         spacing=11 if part=="Sleeve" else 4)
            info[action]=dict(start=start,end=end,keys=keys[1:-1])
            phase=end+2
            continue
        guide=body_guide
        bow_lower=BowLower(guide,dict(zip(names,outline)),marks)
        keys=[phase]
        section=phase
        for step,(a,b) in enumerate(zip(outline,outline[1:])):
            span=INTERVALS[action][step]
            left_marks,right_marks=marks[names[step]],marks[names[step+1]]
            if step>=3:
                tween=guide.recover(a,b,span-1,left_marks,right_marks)
            else:
                tween=guide.between(a,b,span-1,left_marks,right_marks)
            sprites=[a,*tween]
            for sub,art in enumerate(sprites):
                if step==0 and sub==0:
                    continue
                current=section+sub
                spec=cel_gate(MOTION,current,0,maximum,.99)
                art=bow_lower.stitch(art,names[step],names[step+1],sub/span)
                add(f"Bow{current:03d}Body",isolate(art,0,SHOE_TOP),500,spec)
                poses.append((current,action,names[step],names[step+1],sub/span))
            section+=span
            if step<len(outline)-2:
                keys.append(section)
        end=section
        info[action]=dict(start=phase,end=end,keys=keys[1:])
        phase=end+2
    write(out/"parameters.tsv",("id","name","min","default","max"),
        [(MOTION,"全身原画の動作",0,0,maximum),(ANGLE,"顔の左右",-25,0,25),
         (MOUTH,"口の開き",0,0,1),(BLINK_L,"左まぶた",0,1,1),(BLINK_R,"右まぶた",0,1,1),
         (WRIST,"手振りの手首",-1,0,1),(BREATH,"呼吸",0,0,1)])
    write(out/"layers.tsv",("id","left","top","right","bottom","draw_order","opacity_keyforms","rotation"),rows)
    write(out/"clipping.tsv",("drawable","mask"),clips)
    write(out/"cels.tsv",("key","action","before","after","fraction"),poses)
    (out/"gesture-ranges.json").write_text(json.dumps(info,indent=2)+"\n")
    (out/"contacts.json").write_text(json.dumps({"reference_shoes_1024":anchors,
        "fixed_band_begin_768":SHOE_TOP-10,"reference_floor_768":GROUND},indent=2)+"\n")
    print(f"{len(rows)} layers, {len(poses)} gesture samples")

if __name__=="__main__":
    main()
