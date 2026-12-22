"""Compare the approved frontal image, new frontal illustration, and rest rig."""
from pathlib import Path
import csv
import math
import sys

from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"verification"
SETTING=ROOT/"../../v03-full-body-draft/sumire-full-body-front-draft.png"
# Centerline and contour readings are manually picked where the feature is visible.
# Finger chains are silhouette guides. The fifth contour in this side-on neutral hand
# is not separately readable, so it has no length/angle entry.
SETTING_POINTS={
    "shoulder": (396,365),"elbow":(349,541),"wrist":(274,712),"palm":(246,767),
    "thumb_base":(261,753),"thumb_joint":(254,776),"thumb_tip":(254,795),
    "inner_base":(244,768),"inner_joint":(242,789),"inner_tip":(255,811),
    "middle_base":(233,782),"middle_joint":(231,798),"middle_tip":(249,822),
    "outer_base":(228,772),"outer_joint":(225,794),"outer_tip":(237,827),
}
FRONT_POINTS={
    "shoulder":(186,222),"elbow":(154,340),"wrist":(105,450),"palm":(88,486),
    "thumb_base":(96,478),"thumb_joint":(92,492),"thumb_tip":(90,504),
    "inner_base":(89,485),"inner_joint":(86,499),"inner_tip":(94,514),
    "middle_base":(82,490),"middle_joint":(81,504),"middle_tip":(88,522),
    "outer_base":(75,485),"outer_joint":(74,505),"outer_tip":(80,526),
}
SETTING_FIGURE=(512,42,1487)
FRONT_FIGURE=(256,18,990)
SCALE=(FRONT_FIGURE[2]-FRONT_FIGURE[1])/(SETTING_FIGURE[2]-SETTING_FIGURE[1])
WIDTHS={
    "upper_sleeve":(((345,448),(411,448)),((157,281),(194,281))),
    "forearm_sleeve":(((279,625),(353,625)),((94,395),(155,395))),
    "cuff":(((252,686),(296,705)),((100,423),(132,435))),
    "wrist_skin":(((260,707),(289,719)),((97,446),(112,452))),
    "palm_skin":(((223,766),(267,766)),((73,484),(97,484))),
    "thumb":(((249,786),(261,790)),((87,500),(94,502))),
    "outer_finger":(((226,809),(238,805)),((75,514),(82,512))),
}
# Feature extents are the visible region in the setting illustration and the corresponding
# artwork region in the trial image. They are not the allocated texture rectangle.
REGIONS={
    "hair_outline":((362,41,658,327),(163,18,347,195),"HeadGlassesHair","combined"),
    "face_skin":((438,132,597,289),(207,59,302,173),"HeadGlassesHair","combined"),
    "round_glasses":((432,180,587,237),(211,105,301,144),"HeadGlassesHair","combined"),
    "neck_visible":((475,277,548,341),(238,171,273,207),"Neck","Throat"),
    "collar_and_ribbon":((448,304,572,431),(218,183,289,264),"ChestCloth","Chest"),
    "vest":((389,331,638,676),(175,204,332,421),"ChestCloth","Chest"),
    "right_upper_sleeve":((319,341,429,558),(130,208,207,364),"UpperSleeveR","UpperClothR"),
    "right_forearm_sleeve":((267,529,390,687),(101,328,174,433),"ForeSleeveR","ForearmVolumeR"),
    "right_cuff":((254,665,320,724),(93,418,137,457),"CuffR","ForearmVolumeR"),
    "right_hand_rest":((222,705,287,829),(71,443,122,529),"HandRest","PalmPlaneR"),
    "skirt":((337,654,690,859),(140,414,370,547),"Ground","fixed"),
    "loafers":((414,1388,611,1487),(190,925,322,990),"Ground","fixed"),
}
SEGMENTS=[("upper_arm","shoulder","elbow"),("forearm","elbow","wrist"),("palm","wrist","palm")]
for digit in ("thumb","inner","middle","outer"):
    SEGMENTS.extend(((digit+"_prox",digit+"_base",digit+"_joint"),(digit+"_dist",digit+"_joint",digit+"_tip")))

def compare_point(p):
    return (FRONT_FIGURE[0]+(p[0]-SETTING_FIGURE[0])*SCALE,
            FRONT_FIGURE[2]+(p[1]-SETTING_FIGURE[2])*SCALE)

def angle(a,b):
    return math.degrees(math.atan2(b[0]-a[0],b[1]-a[1]))

def row_csv(name,header,rows):
    with (OUT/name).open("w",newline="",encoding="utf8") as file:
        writer=csv.writer(file,lineterminator="\n")
        writer.writerow(header)
        writer.writerows(tuple(round(x,3) if isinstance(x,float) else x for x in row) for row in rows)

def measurements():
    skeleton=[]
    for name,a,b in SEGMENTS:
        q0,q1=SETTING_POINTS[a],SETTING_POINTS[b]
        r0,r1=FRONT_POINTS[a],FRONT_POINTS[b]
        s_angle,t_angle=angle(q0,q1),angle(r0,r1)
        s_len,t_len=math.dist(q0,q1)*SCALE,math.dist(r0,r1)
        sx,sy=compare_point(q1)
        skeleton.append((name,*q0,*q1,*r0,*r1,s_len,t_len,t_len-s_len,s_angle,t_angle,t_angle-s_angle,
                         r1[0]-sx,r1[1]-sy,"rotation" if name in {"upper_arm","forearm"} else "art_landmarks"))
    row_csv("setting-bone-comparison.csv",("segment","setting_ax","setting_ay","setting_bx","setting_by",
        "rig_ax","rig_ay","rig_bx","rig_by","setting_scaled_length","rig_length","length_delta",
        "setting_angle_from_down_deg","rig_angle_from_down_deg","angle_delta_deg",
        "endpoint_delta_x","endpoint_delta_y","rig_type"),skeleton)
    row_csv("setting-width-comparison.csv",("feature","setting_x1","setting_y1","setting_x2","setting_y2",
        "rig_x1","rig_y1","rig_x2","rig_y2","setting_scaled_width","rig_width","width_delta"),
        [(name,*a[0],*a[1],*b[0],*b[1],math.dist(*a)*SCALE,math.dist(*b),math.dist(*b)-math.dist(*a)*SCALE)
         for name,(a,b) in WIDTHS.items()])
    rows=[]
    for name,(a,b,mesh,structure) in REGIONS.items():
        axs,ays=compare_point(((a[0]+a[2])/2,(a[1]+a[3])/2))
        w0,h0=(a[2]-a[0])*SCALE,(a[3]-a[1])*SCALE
        w1,h1=b[2]-b[0],b[3]-b[1]
        rows.append((name,mesh,structure,*a,*b,w0,h0,w1,h1,w1-w0,h1-h0,
                     (b[0]+b[2])/2-axs,(b[1]+b[3])/2-ays))
    row_csv("setting-part-comparison.csv",("feature","artmesh","parent_or_group","setting_left","setting_top",
        "setting_right","setting_bottom","rig_left","rig_top","rig_right","rig_bottom",
        "setting_scaled_width","setting_scaled_height","rig_width","rig_height","width_delta","height_delta",
        "center_delta_x","center_delta_y"),rows)

def visuals(rest):
    old=Image.open(SETTING).convert("RGBA")
    x0=SETTING_FIGURE[0]-256/SCALE
    y0=SETTING_FIGURE[2]-FRONT_FIGURE[2]/SCALE
    old=old.transform((512,1024),Image.Transform.AFFINE,(1/SCALE,0,x0,0,1/SCALE,y0),
                      Image.Resampling.BICUBIC)
    front=Image.open(ROOT/"art/front.png").convert("RGBA")
    rendered=Image.open(rest).convert("RGBA")
    sheet=Image.new("RGB",(1536,1056),"#f8f6fa")
    for i,(name,frame) in enumerate([("Adopted front / scaled to figure height",old),
                                     ("New turnaround / front",front),("Live2D / rest",rendered)]):
        draw=ImageDraw.Draw(sheet)
        draw.text((i*512+16,10),name,fill="#2e3857")
        sheet.paste(frame,(i*512,32),frame)
        draw.line((i*512+43,1022,(i+1)*512-43,1022),fill="#1f8f97")
        if i in {0,2}:
            box_draw=draw
            for obj,(a,b,_,__) in REGIONS.items():
                if obj not in {"round_glasses","vest","right_cuff","right_hand_rest"}:continue
                aa=tuple(v for p in (compare_point(a[:2]),compare_point(a[2:])) for v in p) if i==0 else b
                box_draw.rectangle((int(aa[0])+i*512,int(aa[1])+32,int(aa[2])+i*512,int(aa[3])+32),
                                   outline="#ba346b",width=1)
            points={k:compare_point(p) for k,p in SETTING_POINTS.items()} if i==0 else FRONT_POINTS
            for _,a,b in SEGMENTS:
                x,y=points[a]
                u,v=points[b]
                draw.line((x+i*512,y+32,u+i*512,v+32),fill="#148285",width=2)
                draw.ellipse((u+i*512-2,v+30,u+i*512+2,v+34),fill="#cd3960")
    sheet.save(OUT/"setting-rig-full-comparison.png")

    box=(55,208,227,552); width,height=(344,688)
    arms=Image.new("RGB",(width*2,height+24),"#f8f6fa")
    for i,(frame,points) in enumerate([(old,{k:compare_point(p) for k,p in SETTING_POINTS.items()}),
                                      (front,FRONT_POINTS)]):
        scaled=frame.crop(box).resize((width,height),Image.Resampling.LANCZOS)
        arms.paste(scaled,(i*width,24),scaled)
        pen=ImageDraw.Draw(arms)
        pen.text((i*width+10,7),("Adopted front","New model source")[i],fill="#2e3857")
        for name,a,b in SEGMENTS:
            x,y=points[a];u,v=points[b]
            x,y=(x-box[0])*2+i*width,(y-box[1])*2+24
            u,v=(u-box[0])*2+i*width,(v-box[1])*2+24
            pen.line((x,y,u,v),fill="#148285",width=2)
            pen.ellipse((u-3,v-3,u+3,v+3),fill="#cd3960")
        pen.text((i*width+135,39),"shoulder",fill="#0b5d68")
        pen.text((i*width+85,277),"elbow",fill="#0b5d68")
        pen.text((i*width+115,500),"wrist",fill="#0b5d68")
    arms.save(OUT/"setting-arm-bone-comparison.png")

if __name__=="__main__":
    measurements()
    visuals(sys.argv[1])
