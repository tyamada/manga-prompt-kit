"""Split v2-derived eye and mouth art and add continuous v12 keyforms."""
import argparse
import csv
import importlib.util
from pathlib import Path
from shutil import copyfile

import cv2
import numpy as np
from PIL import Image

from register_expression_art import ANGLES, registration_at

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT.with_name("nagi-fullbody-new-art-v3-expression-art-v2")/"art"
V2=ROOT.with_name("nagi-fullbody-new-art-v3-tracking-v2")
EXTRA=("SpeechInterior","SpeechTongue","SpeechUpperLip","SpeechLowerLip",
       "EyeLowerL","EyeLowerR")


def source_v2():
    path=V2/"source"/"prepare_face_art.py"
    spec=importlib.util.spec_from_file_location("nagi_v2_art",path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write(image,path):
    Image.fromarray(image.astype(np.uint8),"RGBA").save(path)


def keep_lid_line(path):
    art=np.array(Image.open(path).convert("RGBA"))
    count,labs,stats,_=cv2.connectedComponentsWithStats((art[...,3]>65).astype(np.uint8))
    if count>1:
        center=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))
        connected=cv2.dilate((labs==center).astype(np.uint8),np.ones((5,5),np.uint8))
        art[...,3]*=connected
        write(art,path)


def eye_layers(work):
    original=source_v2()
    for side,boxes in original.SIDE.items():
        tile=original.crop(ART,"neutral",boxes["open"])
        r,g,b=tile.astype(float).transpose(2,0,1)
        yy,xx=np.indices(r.shape)
        u=(xx-(r.shape[1]-1)/2)/(r.shape[1]*.46)
        # Follow the lower rim of the sampled sclera. Fill gaps between the
        # sampled edge pixels at low opacity and reject the iris and hair.
        line=29-9*u*u+(1.25 if side=="R" else -1.25)*u
        edge=np.clip(1-np.abs(yy-line)/1.70,0,1)*np.clip((.89-np.abs(u))/.26,0,1)
        ink=np.clip((202-r)/114,0,1)*np.clip((17-(b-r))/12,0,1)
        weight=edge*(.29+.23*ink)
        warm=(127,93,96) if side=="L" else (118,85,89)
        color=np.broadcast_to(np.array(warm,dtype=np.uint8),tile.shape)
        original.put_rgb(color,weight,work/f"EyeLower{side}.png",30,15)
        keep_lid_line(work/f"Lash{side}.png")
        keep_lid_line(work/f"Blink{side}.png")


def smooth(v):
    t=np.clip(v,0,1)
    return t*t*(3-2*t)


def mouth_layers(work):
    original=np.asarray(Image.open(work/"Mouth.png").convert("RGBA"))
    pixels=original[...,:3].astype(float)
    r,g,b=pixels.transpose(2,0,1)
    alpha=original[...,3].astype(float)/255
    yy,xx=np.indices(alpha.shape)
    peak=np.maximum(1,alpha.shape[0]-1)
    lo=np.argmax(alpha>.5,axis=0)
    hi=peak-np.argmax((alpha>.5)[::-1],axis=0)
    q=(yy-lo[None,:])/np.maximum(1,(hi-lo))[None,:]
    tone=smooth((r-137)/30)*smooth((r-g-41)/24)
    tongue=tone*smooth((q-.28)/.19)*smooth((1.05-q)/.13)
    upper=smooth((.29-q)/.16)*smooth((q+.06)/.13)
    lower=smooth((q-.83)/.14)*smooth((1.10-q)/.10)
    for name,mask in zip(EXTRA[1:4],(tongue,upper,lower),strict=True):
        write(np.dstack((pixels,255*alpha*mask)),work/(name+".png"))
    # Underpaint the oral cavity across the actual pink tongue area, including
    # its soft edge. The independent tongue art restores the original hue
    # through the cavity clipping mask as the mouth opens.
    interior=original.copy()
    natural_depth=np.clip((yy-23)/28,0,1)[...,None]
    shadow=np.array((111.,55.,53.))*(1-natural_depth)+np.array((75.,35.,39.))*natural_depth
    coverage=smooth((tone-.18)/.76)*smooth((q-.23)/.18)
    interior[...,:3]=np.uint8(np.rint(pixels*(1-coverage[...,None])+shadow*coverage[...,None]))
    write(interior,work/"SpeechInterior.png")

def replace(code,old,new):
    if code.count(old)!=1:
        raise ValueError(f"Expected one source marker: {old!r}")
    return code.replace(old,new,1)


def rig(code):
    code=code.replace("tracking-v11","tracking-v12").replace("表情・追従 v11","表情・追従 v12")
    code=replace(code,'var eyelid=face("Blink"+side,"Blink"+side,30,15,3,8,place);',
        '''var lower=face("LowerLid"+side,"EyeLower"+side,30,15,4,8,place);
        var eyelid=face("Blink"+side,"Blink"+side,30,15,3,8,place);''')
    code=replace(code,'var lash=face("Lash"+side,"Lash"+side,30,15,4,8,place);',
        'var lash=face("UpperLid"+side,"Lash"+side,30,15,4,8,place);')
    code=replace(code,"return openness==0 ? 0 : 1;","return fade(openness/.20f);")
    code=replace(code,"(1-.24f*happy+.27f*v.get(3));",
                      "(1-.24f*happy+(y<0?.45f:.28f)*v.get(3));")
    code=replace(code,"xy[i+1]-=v.get(2)*(1.45f*x*x-.34f);",
                      "xy[i+1]-=v.get(2)*(2.10f*x*x-.34f);")
    code=replace(code,"featureForms(lash,shape,153,30,15,4,8,aperture);",
        '''featureForms(lash,shape,153,30,15,4,8,aperture);
        featureForms(lower,shape,152,30,15,4,8,(xy,v)->{
            float alpha=aperture.apply(xy,v);
            return alpha*fade((v.get(0)-.06f)/.28f);
        });''')
    code=replace(code,"return Math.max(0,1-v.get(0)*6);","return 1-fade(v.get(0)/.22f);")
    code=replace(code,"return v.get(2)==0?0:1;","return fade(v.get(2)/.19f);")
    code=code.replace("0,.18f,.50f,1);","0,.10f,.23f,.39f,.5f,.72f,.88f,1);")
    code=replace(code,"0,.18f,.42f,.70f,1);","0,.09f,.18f,.30f,.42f,.56f,.70f,.85f,1);")

    code=replace(code,'var cavity=face("Mouth","Mouth",22,14,6,10,place);',
        '''var cavity=face("SpeechInterior","SpeechInterior",22,14,6,10,place);
        var tongue=face("SpeechTongue","SpeechTongue",22,14,6,10,place);
        var upper=face("SpeechUpperLip","SpeechUpperLip",22,14,6,10,place);
        var lower=face("SpeechLowerLip","SpeechLowerLip",22,14,6,10,place);
        tongue.getClipGuidList().add(cavity.getGuid());''')
    code=replace(code,"return 1-fade(v.get(0)/.17f);","return 1-fade(v.get(0)/.15f);")
    code=replace(code,"featureForms(cavity,List.of(open,width,smile,surprise),157,22,14,6,10,(xy,v)->{",
        '''var speaking=List.of(open,width,smile,surprise);
        FeatureShape voiceShape=(xy,v)->{''')
    code=replace(code,'''            return fade(v.get(0)/.17f)*(1-roundMouth(v.get(0),v.get(3)));
        });
        var round=''','''            return fade(v.get(0)/.18f)*(1-roundMouth(v.get(0),v.get(3)));
        };
        featureForms(cavity,speaking,157,22,14,6,10,voiceShape);
        featureForms(tongue,speaking,158,22,14,6,10,(xy,v)->{
            float alpha=voiceShape.apply(xy,v);
            return alpha*fade((v.get(0)-.10f)/.37f);
        });
        featureForms(upper,speaking,159,22,14,6,10,(xy,v)->{
            float alpha=voiceShape.apply(xy,v);
            return alpha*fade((v.get(0)-.09f)/.23f);
        });
        featureForms(lower,speaking,160,22,14,6,10,(xy,v)->{
            float alpha=voiceShape.apply(xy,v);
            return alpha*fade((v.get(0)-.12f)/.29f);
        });
        var round=''')
    code=replace(code,"featureForms(round,List.of(open,surprise),158,13,15,4,6,",
                         "featureForms(round,List.of(open,surprise),161,13,15,4,6,")
    return code


def copy_inputs(previous,work):
    work.mkdir(exist_ok=True,parents=True)
    with (previous/"sprites.csv").open() as f:
        sprites={row[0] for row in csv.reader(f)}
    sprites.update(("Lip","Mouth","EarL","EarR","EarOpening","ArtRound",
                    *(f"ArtNose{i}" for i in range(5))))
    sprites.update(f"{p}{s}" for p in ("Sclera","Lash","Blink","Iris","Brow") for s in ("L","R"))
    shared=("sprites.csv","placements.csv","head-landmarks.csv","head-warp.csv","ear-keys.csv",
            "art-face-keys.csv","uniform-keys.csv","manifest.json","wave.motion3.json","explain.motion3.json",
            "bow.motion3.json","shift.motion3.json")
    for name in (*shared,*(stem+".png" for stem in sprites)):
        copyfile(previous/name,work/name)


def fit_registered_art(path):
    rows=np.loadtxt(path,delimiter=",")
    by_angle={row[0]: row.copy() for row in rows}
    for angle in ANGLES:
        row=by_angle[angle]
        eye=registration_at(angle,138)/.9375
        mouth=registration_at(angle,171)/.9375
        nose=registration_at(angle,155)/.9375
        for column in (1,3,5,7):
            row[column:column+2]+=eye
        row[9:11]+=mouth
        row[17:19]+=nose-mouth
    knots=np.stack([by_angle[a][1:] for a in ANGLES])
    slopes=np.diff(knots,axis=0)/8
    derivatives=np.zeros_like(knots)
    derivatives[0]=slopes[0]
    derivatives[-1]=slopes[-1]
    shared=slopes[:-1]*slopes[1:]>0
    derivatives[1:-1]=np.divide(2*slopes[:-1]*slopes[1:],slopes[:-1]+slopes[1:],
                                out=np.zeros_like(slopes[:-1]),where=shared)
    for i,angle in enumerate(ANGLES[:-1]):
        # Monotone Hermite evaluation at the four midpoint samples.
        by_angle[angle+4][1:]=.5*(knots[i]+knots[i+1])+derivatives[i]-derivatives[i+1]
    by_angle[-30][1:]=knots[0]
    by_angle[30][1:]=knots[-1]
    np.savetxt(path,np.stack([by_angle[a] for a in sorted(by_angle)]),delimiter=",")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v11_work",type=Path)
    parser.add_argument("work",type=Path)
    args=parser.parse_args()
    copy_inputs(args.v11_work,args.work)
    fit_registered_art(args.work/"art-face-keys.csv")
    eye_layers(args.work)
    mouth_layers(args.work)
    code=(args.v11_work/"TrackingModel.java").read_text(encoding="utf-8")
    (args.work/"TrackingModel.java").write_text(rig(code),encoding="utf-8")
    parts=ROOT/"parts"
    parts.mkdir(exist_ok=True)
    for name in (*EXTRA,"Lip","ArtRound","ScleraL","ScleraR","IrisL","IrisR","LashL","LashR","BlinkL","BlinkR"):
        copyfile(args.work/(name+".png"),parts/(name+".png"))


if __name__=="__main__":
    main()
