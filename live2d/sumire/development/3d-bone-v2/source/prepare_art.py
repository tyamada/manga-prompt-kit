"""Register newly drawn views and cut the first full-body rig's artwork."""
from pathlib import Path
import csv
import json

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
ART=ROOT/"art"
PARTS=ROOT/"source"/"parts"
VERIFY=ROOT/"verification"
SIZE=(512,1024)
FLOOR=990

# Pixels on the unregistered turnaround. Anatomical centers inside cloth are estimates.
VIEWS={
 "front":(88, {
    "crown":(343,19),"chin":(344,179),"head":(344,127),"neck":(344,196),
    "chest":(344,291),"lumbar":(344,374),"pelvis":(344,463),
    "clavicleR":(309,217),"clavicleL":(379,217),
    "shoulderR":(270,230),"shoulderL":(416,230),"elbowR":(232,348),"elbowL":(456,349),
    "wristR":(192,469),"wristL":(493,470),"palmR":(177,513),"palmL":(507,513),
    "hipR":(299,490),"hipL":(388,490),"kneeR":(307,670),"kneeL":(382,670),
    "ankleR":(305,928),"ankleL":(381,928),"eyeR":(320,122),"eyeL":(367,121),
    "heelSoleR":(314,998),"frontSoleR":(294,1001),"heelSoleL":(373,998),"frontSoleL":(390,1001)}),
 "oblique":(516,{
    "crown":(777,19),"chin":(747,178),"head":(759,125),"neck":(778,195),
    "chest":(763,290),"lumbar":(771,373),"pelvis":(773,463),
    "shoulderR":(708,231),"shoulderL":(843,228),"elbowR":(680,354),"elbowL":(875,354),
    "wristR":(644,469),"wristL":(904,474),"palmR":(631,514),"palmL":(913,516),
    "hipR":(726,490),"hipL":(815,488),"kneeR":(735,677),"kneeL":(811,677),
    "ankleR":(733,932),"ankleL":(822,931),"eyeR":(728,121),"eyeL":(770,122),
    "heelSoleR":(757,982),"frontSoleR":(700,996),"heelSoleL":(843,983),"frontSoleL":(778,1001)}),
 "side":(941,{
    "crown":(1211,19),"chin":(1153,175),"head":(1190,126),"neck":(1191,191),
    "chest":(1183,288),"lumbar":(1187,377),"pelvis":(1190,469),
    "shoulderL":(1205,231),"elbowL":(1206,354),"wristL":(1202,477),"palmL":(1199,522),
    "hipL":(1193,491),"kneeL":(1197,672),"ankleL":(1201,936),"eyeL":(1157,118),
    "heelSoleL":(1234,998),"frontSoleL":(1129,997)}),
}
LINKS=(("crown","head"),("head","neck"),("neck","chest"),("chest","lumbar"),("lumbar","pelvis"),
       *((a+s,b+s) for s in ("R","L") for a,b in
        (("shoulder","elbow"),("elbow","wrist"),("wrist","palm"),("hip","knee"),("knee","ankle"),("heelSole","frontSole"))))

def bg_cut(image):
    sr=image.convert("RGB")
    flood=sr.copy()
    fill=(0,255,7)
    ImageDraw.floodfill(flood,(0,0),fill,thresh=37)
    mask=Image.fromarray((255*np.any(np.asarray(flood)!=fill,axis=2)).astype(np.uint8))
    sr.putalpha(mask)
    return sr

def align_views():
    raw=Image.open(ART/"turnaround-raw.png")
    if raw.size!=(1536,1024):raise ValueError(raw.size)
    alpha_views={}
    records={}
    comparison=Image.new("RGB",(1536,1024),"#faf8f3")
    for i,(name,(offset,points)) in enumerate(VIEWS.items()):
        image=bg_cut(raw.crop((offset,0,offset+512,1024)))
        dy=FLOOR+1-image.getchannel("A").getbbox()[3]
        aligned=Image.new("RGBA",SIZE);aligned.paste(image,(0,dy))
        if name=="oblique":
            # Clear the neighboring front hand and lower the far sole by 2 px.
            aligned.paste((0,0,0,0),(0,0,26,1024))
            mesh=[]
            for x in range(512):
                dy_sole=2*max(0,min(1,(243-x)/13))
                mesh.append(((x,917,x+1,1024),(x,917,x,1024-dy_sole,x+1,1024-dy_sole,x+1,917)))
            lower=aligned.transform(SIZE,Image.Transform.MESH,mesh,Image.Resampling.BICUBIC)
            aligned.paste(lower.crop((0,917,512,1024)),(0,917))
        aligned.save(ART/(name+".png"))
        points={k:[x-offset,y+dy] for k,(x,y) in points.items()}
        if name=="oblique":
            for k in ("heelSoleR","frontSoleR"):
                points[k][1]+=2
        bands={"front":{"R":(179,254),"L":(259,343)},
               "oblique":{"R":(155,230),"L":(247,364)},
               "side":{"L":(158,311)}}
        for side,(lo,hi) in bands[name].items():
            a=aligned.getchannel("A")
            box=a.crop((lo,920,hi,1024)).point(lambda v: 255 if v>=128 else 0).getbbox()
            y=920+box[3]-1
            pixels=[x for x in range(lo,hi) if a.getpixel((x,y))>=128]
            if pixels:points["floorContact"+side]=[pixels[len(pixels)//2],y]
        alpha_views[name]=(aligned,offset,dy)
        records[name]=points
        layer=aligned.copy()
        draw=ImageDraw.Draw(layer)
        for a,b in LINKS:
            if a in points and b in points:
                draw.line((tuple(points[a]),tuple(points[b])),fill="#119798",width=2)
        for x,y in points.values():
            draw.ellipse((x-3,y-3,x+3,y+3),fill="#cb4161")
        draw.line((70,FLOOR,441,FLOOR),fill="#23639b",width=2)
        draw.text((72,1001),f"{name.upper()}  projected floor y={FLOOR}",fill="#26384f")
        comparison.paste(layer,(i*512,0),layer)
    comparison.save(VERIFY/"turnaround-joints.png")
    (VERIFY/"measured-anchors.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf8",newline="\n")
    keys=sorted(set().union(*(p.keys() for p in records.values())))
    with (VERIFY/"measured-anchors.csv").open("w",newline="",encoding="utf8") as f:
        writer=csv.writer(f,lineterminator="\n");writer.writerow(("view","anchor","x","y","basis"))
        for view,points in records.items():
            for name in keys:
                xy=points.get(name)
                basis=("sole silhouette" if name.startswith("floorContact") else "marked on drawing") if xy else "occluded/unmeasured"
                writer.writerow((view,name,*(xy or ("","")),basis))
    return alpha_views["front"]

def cut_parts(front,offset,dy):
    def loc(poly):
        return [(x-offset,y+dy) for x,y in poly]
    def cut(poly,under=()):
        m=Image.new("L",SIZE)
        ImageDraw.Draw(m).polygon(loc(poly),fill=255)
        layer=front.copy();layer.putalpha(ImageChops.multiply(front.getchannel("A"),m))
        if not under:return layer
        back=Image.new("RGBA",SIZE)
        for points,color in under:
            ImageDraw.Draw(back).polygon(loc(points),fill=color)
        back.alpha_composite(layer)
        return back
    layers=[]
    def add(name,group,order,poly,under=(),mode="normal"):
        layers.append((name,group,order,mode,cut(poly,under)))
    # Upper legs include shaded underpaint inside the skirt. Shoes have a separate
    # stationary outer silhouette and overlap the transformed sock above the floor.
    for s,left in [("R",True),("L",False)]:
        if left:
            thigh=[(244,488),(345,488),(341,625),(335,687),(329,709),(285,710),(271,688),(271,642)]
            shin=[(270,650),(336,650),(328,711),(329,762),(324,846),(320,934),(321,949),(269,948),(264,903),(259,813),(256,749)]
            sock=[(265,742),(280,750),(303,754),(327,748),(328,770),(327,858),(320,934),(321,953),(272,950),(259,891),(255,747)]
            shoe=[(269,928),(289,928),(304,925),(321,931),(334,947),(348,973),(343,1016),(269,1016)]
            under=[([(254,473),(331,473),(332,557),(291,594),(266,561)],(242,181,157,255))]
        else:
            thigh=[(345,485),(438,488),(416,625),(414,695),(403,711),(353,713),(346,686),(345,623)]
            shin=[(346,650),(414,650),(417,700),(423,763),(409,920),(413,950),(354,949),(351,858),(347,771)]
            sock=[(357,750),(376,756),(395,751),(424,743),(425,753),(410,903),(414,953),(353,951),(355,906),(349,833)]
            shoe=[(345,942),(359,930),(383,926),(402,929),(415,943),(419,974),(419,1016),(343,1016)]
            under=[([(352,473),(431,473),(421,555),(394,595),(355,556)],(241,183,160,255))]
        add("Thigh"+s,"Thigh"+s,120,thigh,under)
        add("Shin"+s,"Shin"+s,130,shin)
        add("Sock"+s,"Shin"+s,140,sock)
        add("Loafer"+s,"Foot"+s,150,shoe)
    # Shared skirt warp, with individual panels and an underlay for the moving hem.
    skirt=[(266,413),(420,413),(462,534),(468,560),(439,574),(258,573),(222,552),(224,528)]
    add("SkirtUnder","Skirt",180,skirt)
    for i,(a,b) in enumerate([(220,302),(300,350),(348,396),(394,464)]):
        top=(max(a,250),min(b,434))
        if top[0]>=top[1]:continue
        add("SkirtPanel"+str(i+1),"Skirt",184+i,[(top[0],419),(top[1],419),(b,556),(b,573),(a,573),(a,556)])
    add("Belt","Belt",235,[(263,400),(422,399),(428,426),(414,436),(264,438),(254,427)])
    add("TorsoVest","Torso",270,[(253,215),(287,211),(315,195),(369,193),(390,209),(430,219),(442,270),
        (414,336),(408,369),(423,407),(422,434),(263,434),(258,401),(270,367),(273,331),(248,287)],
        [([(266,232),(289,215),(396,214),(420,233),(411,346),(414,414),(268,414)],(174,123,172,255))])
    add("Neck","Throat",301,[(321,167),(362,166),(370,194),(384,206),(359,219),(328,219),(303,209),(316,191)],
        [([(323,168),(362,167),(361,196),(368,209),(344,219),(321,207)],(243,186,156,255))])
    add("CollarR","Torso",311,[(306,195),(324,185),(344,215),(334,228),(306,220),(301,210)])
    add("CollarL","Torso",313,[(344,214),(363,184),(384,199),(387,214),(372,229),(350,227)])
    add("Ribbon","Torso",316,[(304,215),(330,213),(344,220),(365,211),(388,219),(377,249),(372,267),(351,274),(314,268),(302,245)])
    for s,polys in (
        ("R",([(251,213),(271,214),(279,227),(283,296),(280,325),(267,354),(252,389),(238,420),(223,442),(191,447),
                (178,428),(191,392),(204,365),(213,342),(225,304),(237,269)],
               [(184,427),(205,430),(227,442),(221,473),(208,479),(177,465),(174,451)],
               [(181,462),(205,469),(205,488),(195,513),(197,555),(165,567),(147,554),(152,502)])),
        ("L",([(410,209),(432,216),(453,265),(464,312),(474,346),(481,376),(505,422),(505,438),(480,451),
                (451,438),(437,407),(427,361),(422,314),(414,288)],
               [(469,442),(490,434),(507,432),(514,460),(504,468),(471,480),(462,461)],
               [(479,469),(508,462),(517,473),(535,504),(536,559),(503,568),(491,549),(491,517)]))):
        sleeve,cuff,hand=polys
        add("Sleeve"+s,"Arm"+s,247,sleeve)
        add("Cuff"+s,"Cuff"+s,251,cuff)
        add("Hand"+s,"Hand"+s,252,hand)
    headpoly=[(239,10),(447,10),(453,192),(424,207),(381,212),(366,183),(352,175),(344,181),(332,178),
        (317,203),(288,211),(247,201),(232,168)]
    # The original glasses and visible face are kept within the same motion-facing
    # head drawing for this tranche. The bow key supplies a newly drawn crown.
    add("HeadFront","Head",350,headpoly,mode="front")
    bow=bg_cut(Image.open(ART/"bow-raw.png"))
    mask=Image.new("L",bow.size)
    ImageDraw.Draw(mask).polygon([(306,46),(713,46),(713,315),(693,331),(683,348),
        (670,363),(653,382),(632,395),(607,405),(582,411),(575,394),(547,405),(511,412),
        (475,400),(444,389),(440,405),(419,405),(390,395),(370,379),(353,363),
        (344,342),(332,335),(312,319)],fill=255)
    bow.putalpha(ImageChops.multiply(bow.getchannel("A"),mask))
    bound=bow.getchannel("A").getbbox()
    head=bow.crop(bound).resize((195,176),Image.Resampling.LANCZOS)
    cel=Image.new("RGBA",SIZE)
    cel.alpha_composite(head,(158,30))
    layers.append(("HeadBow","HeadBow",351,"bow",cel))
    PARTS.mkdir(exist_ok=True)
    with (PARTS/"layers.csv").open("w",newline="",encoding="utf8") as f:
        writer=csv.writer(f,lineterminator="\n")
        neutral=Image.new("RGBA",SIZE)
        for name,group,order,mode,im in sorted(layers,key=lambda k:k[2]):
            box=im.getchannel("A").getbbox()
            if not box:raise ValueError(name)
            im.crop(box).save(PARTS/(name+".png"))
            writer.writerow((name,group,order,mode,*box))
            if mode!="bow":neutral.alpha_composite(im)
        neutral.save(VERIFY/"parts-neutral.png")

if __name__=="__main__":
    cut_parts(*align_views())
