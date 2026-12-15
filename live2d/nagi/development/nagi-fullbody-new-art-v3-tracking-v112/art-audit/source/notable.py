import numpy as np
from PIL import Image
import compare_v112 as c

raw=np.memmap(c.scratch/"v112-art-audit.rgb",mode="r",dtype=np.uint8).reshape(-1,960,640,3)
index=c.load(c.scratch/"frame-index.json")
timed=c.load(c.dev/f"{c.prefix}85/motion-art/frames.json")["frames"]
items=[]
for key,frame,part,box in (
        ("wave", 8, "上腕袖と髪の境", (158,185,310,385)),
        ("wave", 36, "前腕袖とひじ下の毛先", (117,191,310,437)),
        ("wave", 53, "ひじの外縁・後ろ髪", (117,185,310,437)),
        ("explain", 25, "指先とひじ下の毛束の間隔", (128,194,298,448)),
        ("bow", 37, "耳・肩の外縁と後ろ髪", (201,80,447,430)),
        ("shift", 17, "袖口・指先とスカート脇", (163,296,478,588)),
        ("shift", 37, "袖口・指先とスカート脇", (163,296,478,588)),
        ("turncheck", 64, "顔向き・前髪・頬", c.FACE)):
    refs=c.motion_refs(key,timed)
    ref=next(art for i,_,art,_ in refs if i==frame)
    items.append((f"{c.audit.NAMES[key]}　{frame/30:.2f}秒（F{frame:03}）　{part}",ref,
        c.model_image(raw,index[key]["start"]+frame),box))
for name,note in (("surprise-50","目の見開き"),("thinking-100","眉と前髪・目の開き"),("mouth-100","縦方向の開口量")):
    specs=c.expression_inputs(c.keys(c.runtime))
    i,label=next((i,label) for i,(id,label,_) in enumerate(specs) if id==name)
    items.append((f"{label}　{note}",c.face_art(name),c.model_image(raw,index["expression_samples"]+i),c.FACE_CLOSE))
refs={angle: Image.fromarray(art) for angle,art,_ in c.audit.get_art()}
for angle in (-12,12):
    items.append((f"角度X {angle:+}°　横髪・頬と首・襟のつながり",refs[angle],
                  c.model_image(raw,index["angles"][str(angle)]),c.FACE))
width,stride,top=1080,246,90
board=Image.new("RGB",(width,top+stride*len(items)+37),c.BKG)
c.labeled(board,(25,10),"凪 v112　原画との差が目立つフレーム",31)
for j,label in enumerate(("原画","凪 v112","重ね合わせ")):
    c.labeled(board,(22+j*355,53),label,21)
for i,(label,ref,model,box) in enumerate(items):
    y=top+i*stride
    c.labeled(board,(22,y),label,19)
    for j,img in enumerate((ref,model,Image.blend(ref,model,.5))):
        crop=img.crop(box)
        scale=min(335/crop.width,205/crop.height)
        crop=crop.resize((round(crop.width*scale),round(crop.height*scale)),Image.Resampling.LANCZOS)
        board.paste(crop,(22+j*355+(335-crop.width)//2,y+31))
c.labeled(board,(22,board.height-31),"瀬尾凪 / こまいろ日和 / CC BY 4.0",16)
board.save(c.output/"notable-frames.jpg",quality=94,subsampling=0)
