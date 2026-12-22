"""Package the Live2D export and record synced model, skeleton and mesh views."""
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import core_renderer
from core_renderer import Renderer
from core_model import value_at
from four_key_bow import stage_index
from skeleton import CONTROL, FINGER_CONTROLS, MOTIONS, ORIGIN_X, PARENT, REST, ROOT, pose

NAME='kurumi-3d-bone-bow-art-aligned-v1'
PARTS=ROOT/'parts'
VERIFY=ROOT/'verification'
RUNTIME=ROOT/'runtime'/NAME
FPS=30
FONT=str(next(Path('/System/Library/Fonts').glob('* W4.ttc')))
BACKGROUND=(249,245,237)
COLORS={'R':'#b64f48','L':'#247d82','center':'#7860a2'}
MARKS='ParamKurumiPalmMarks'
BOW_ART='ParamKurumiBowPaint'
CURVES=[]
LABELS={'explain':'右手で説明','weight-shift':'左右の重心移動','bow':'おじぎ','wave':'右手で手振り'}

def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def palm_marks(name,t):
    if name!='explain':
        return 0
    progress=np.clip(min((t-1.41)/.30,(3.18-t)/.25),0,1)
    return float(progress*progress*(3-2*progress))

def model_pose(index,t,duration):
    assert 0<=t<=duration
    return {curve['Id']:value_at(curve,t) for curve in CURVES[index]}

def package():
    (RUNTIME/'motions').mkdir(parents=True,exist_ok=True)
    for extension in ('moc3','cdi3.json'):
        shutil.copy2(PARTS/f'{NAME}.{extension}',RUNTIME)
    textures=sorted(PARTS.glob('texture_*.png'))
    for file in textures:
        shutil.copy2(file,RUNTIME)
    motion_refs={}
    for index,(name,duration) in enumerate(MOTIONS):
        motion_fps=60 if name in ('bow','wave') else FPS
        count=math.ceil(duration*motion_fps)
        samples=[(min(i/motion_fps,duration),index+min(i/motion_fps,duration)/duration) for i in range(count+1)]
        curve=[*samples[0]]
        for t,value in samples[1:]:
            curve.extend([0,t,value])
        detail=[0,palm_marks(name,0)]
        for t,_ in samples[1:]:
            detail.extend([0,t,palm_marks(name,t)])
        artwork=[0,0]
        for t,_ in samples[1:]:
            artwork.extend([2,t,round(stage_index(t)) if name=='bow' else 0])
        save(RUNTIME/'motions'/f'{name}.motion3.json',{
            'Version':3,'Meta':{'Duration':duration,'Fps':motion_fps,'Loop':False,'AreBeziersRestricted':True,
                   'CurveCount':3,'TotalSegmentCount':3*count,'TotalPointCount':3*(count+1),
                   'UserDataCount':0,'TotalUserDataSize':0},
            'Curves':[{'Target':'Parameter','Id':CONTROL,'FadeInTime':0,'FadeOutTime':0,'Segments':curve},
                      {'Target':'Parameter','Id':MARKS,'FadeInTime':0,'FadeOutTime':0,'Segments':detail},
                      {'Target':'Parameter','Id':BOW_ART,'FadeInTime':0,'FadeOutTime':0,'Segments':artwork}]})
        # Adjacent packed ranges share neutral boundary forms. Blending their
        # numeric values would traverse other poses when a clip starts/stops.
        motion_refs[name]=[{'File':f'motions/{name}.motion3.json','FadeInTime':0,'FadeOutTime':0}]
    # Each preview clip addresses exactly one input and neutralizes it on exit.
    # Established full-body motions retain their original parameter curves.
    for (side,finger),parameter in FINGER_CONTROLS.items():
        name=f"finger-{side.lower()}-{finger.lower()}"
        keys=[(0,0),(.20,0),(.60,-1),(.86,-1),(1.45,1),(1.82,1),(2.30,0),(2.50,0)]
        segments=[*keys[0]]
        for t,value in keys[1:]:
            segments.extend([0,t,value])
        save(RUNTIME/'motions'/f'{name}.motion3.json',{
            'Version':3,'Meta':{'Duration':2.5,'Fps':60,'Loop':False,'AreBeziersRestricted':True,
                'CurveCount':1,'TotalSegmentCount':len(keys)-1,'TotalPointCount':len(keys),
                'UserDataCount':0,'TotalUserDataSize':0},
            'Curves':[{'Target':'Parameter','Id':parameter,'FadeInTime':0,'FadeOutTime':0,'Segments':segments}]})
        motion_refs[name]=[{'File':f'motions/{name}.motion3.json','FadeInTime':0,'FadeOutTime':0}]
    save(RUNTIME/f'{NAME}.model3.json',{'Version':3,'FileReferences':{'Moc':NAME+'.moc3',
        'Textures':[p.name for p in textures],'DisplayInfo':NAME+'.cdi3.json','Motions':motion_refs},
        'Groups':[],'HitAreas':[]})

def text(draw,point,string,size=21,color='#24272d'):
    draw.text(point,string,font=ImageFont.truetype(FONT,size),fill=color)

def vertex_pixels(renderer,i):
    a=np.asarray(renderer.positions[i][:2*renderer.counts[i]]).reshape(-1,2)
    return a*[renderer.unit,-renderer.unit]+renderer.origin

def skeleton_panel(xyz,size,scale):
    panel=Image.new('RGB',size,(238,239,242))
    draw=ImageDraw.Draw(panel)
    # 23 degree camera yaw reveals depth while retaining identical time and scale.
    slope=math.radians(23)
    def project(v):
        x=(v[0]-410)*math.cos(slope)+v[2]*math.sin(slope)+410
        return ((x+ORIGIN_X)*scale,v[1]*scale)
    draw.line((40,1798*scale,size[0]-40,1798*scale),fill='#bac1c9',width=2)
    for node,parent in sorted(PARENT.items(),key=lambda x:xyz[x[0]][2]):
        if not parent or (node=='Pelvis' and parent=='Root'):
            continue
        color=COLORS.get(node[-1],COLORS['center'])
        a,b=project(xyz[parent]),project(xyz[node])
        draw.line((a,b),fill=color,width=2 if any(node.startswith(s) for s in ('Thumb','Index','Middle','Ring','Little')) else 4)
        x,y=b
        r=2 if node.startswith(('Thumb','Index','Middle','Ring','Little')) else 4
        draw.ellipse((x-r,y-r,x+r,y+r),fill=color)
    return panel

def mesh_panel(renderer,frame):
    rgb=Image.new('RGB',frame.size,(216,224,224))
    rgb.paste(frame,(0,0),frame)
    # Paint each actual ArtMesh's edges only where that art layer is visible.
    for i in sorted(range(len(renderer.ids)),key=lambda i:renderer.order[i]):
        raster=renderer.raster(i)
        if raster is None or renderer.opacity[i]<.5:
            continue
        (x,y),pixels=raster
        image=Image.fromarray(pixels).convert('RGBA')
        tint=(164,214,203) if renderer.ids[i].endswith('L') else (235,190,177) if renderer.ids[i].endswith('R') else (193,187,226)
        body=Image.blend(image.convert('RGB'),Image.new('RGB',image.size,tint),.35)
        d=ImageDraw.Draw(body)
        points=vertex_pixels(renderer,i)-[x,y]
        triangles=np.asarray(renderer.indices[i][:renderer.index_counts[i]]).reshape(-1,3)
        for a,b,c in triangles:
            d.line([tuple(points[k]) for k in (a,b,c,a)],fill='#49676a',width=1)
        rgb.paste(body,(x,y),image.getchannel('A'))
    return rgb

def render_strip(renderer,index,t,duration,show_mesh=True):
    name=MOTIONS[index][0]
    xyz,_=pose(name,t)
    frame=renderer.render(model_pose(index,t,duration))
    w,h=frame.size
    width=3*w+48
    width+=width%2
    height=h+111
    height+=height%2
    sheet=Image.new('RGB',(width,height),BACKGROUND)
    draw=ImageDraw.Draw(sheet)
    text(draw,(18,13),f'三輪くるみ　全身3Dボーン版  ｜  {LABELS[name]}　{t:.2f} / {duration:.2f} 秒',26)
    for i,caption in enumerate(('完成モデル','3D骨格（斜めから表示）','ArtMeshとパーツ')):
        text(draw,(16+i*(w+8),63),caption,20)
    sheet.paste(frame,(16,96),frame)
    sheet.paste(skeleton_panel(xyz,(w,h),core_renderer.SCALE),(24+w,96))
    if show_mesh:
        sheet.paste(mesh_panel(renderer,frame),(32+2*w,96))
    return sheet

def verification(renderer):
    neutral=renderer.render({CONTROL:0})
    points={name:vertex_pixels(renderer,i) for i,name in enumerate(renderer.ids)}
    rows=[line.split('\t') for line in (PARTS/'parts.tsv').read_text().splitlines()]
    parts={row[0]:row[1] for row in rows}
    checked={}
    for index,(name,duration) in enumerate(MOTIONS):
        final=renderer.render({CONTROL:index+1})
        assert np.array_equal(np.array(final),np.array(neutral)),name
        fps=60 if name=='wave' else FPS
        count=math.ceil(duration*fps)+1
        pivot_error=[]
        reversed_count=0
        feet=0
        for i in range(count):
            t=min(i/fps,duration)
            renderer.pose(model_pose(index,t,duration))
            xyz,_=pose(name,t)
            for i,part in enumerate(renderer.ids):
                current=vertex_pixels(renderer,i)
                base=points[part]
                if part.startswith('Loafer'):
                    feet=max(feet,float(np.max(abs(base-current))))
                tri=np.asarray(renderer.indices[i][:renderer.index_counts[i]]).reshape(-1,3)
                a,b,c=current[tri].transpose(1,0,2)
                ar=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
                a,b,c=base[tri].transpose(1,0,2)
                br=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0])
                reversed_count+=int(np.count_nonzero(ar*br<=0))
                bone=parts[part]
                if part in ('ChestBlouse','PalmSurfaceR','PalmSurfaceL','ShinAndSockR','ShinAndSockL'):
                    bind=np.column_stack([base,np.ones(len(base))])
                    coeff=np.linalg.lstsq(bind,current,rcond=None)[0]
                    anchor=np.array([*(REST[bone][:2]+[ORIGIN_X,0])*core_renderer.SCALE,1])
                    expected=(xyz[bone][:2]+[ORIGIN_X,0])*core_renderer.SCALE
                    pivot_error.append(float(np.linalg.norm(anchor@coeff-expected))/core_renderer.SCALE)
        assert reversed_count==0,(name,reversed_count)
        assert feet<.04,(name,feet)
        checked[name]={'frames_checked':count,'end_pixels_equal_idle':True,
                       'reversed_triangles':reversed_count,
                       'max_shoe_vertex_displacement_art_px':feet/core_renderer.SCALE,
                       'max_projection_vs_core_pivot_error_art_px':max(pivot_error)}
    save(VERIFY/'core-check.json',{'art_meshes':len(renderer.ids),'motions':checked})

def main():
    package()
    CURVES.extend(json.loads((RUNTIME/'motions'/f'{name}.motion3.json').read_text())['Curves']
                  for name,_ in MOTIONS)
    core_renderer.SCALE=.40
    renderer=Renderer(RUNTIME)
    verification(renderer)
    representative={'explain':1.85,'weight-shift':3.36,'bow':1.63,'wave':1.44}
    for index,(name,duration) in enumerate(MOTIONS):
        render_strip(renderer,index,representative[name],duration).save(VERIFY/f'{name}-three-views.png')
    if '--stills' in sys.argv:
        return
    screen=render_strip(renderer,0,0,MOTIONS[0][1])
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24',
             '-video_size',f'{screen.width}x{screen.height}','-framerate',str(FPS),'-i','-',
             '-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',
             str(VERIFY/'full-body-three-views.mp4')]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for i,(_,duration) in enumerate(MOTIONS):
            for j in range(math.ceil(duration*FPS)+1):
                sheet=render_strip(renderer,i,min(j/FPS,duration),duration)
                proc.stdin.write(sheet.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('Comparison video encoding failed')

if __name__=='__main__':
    main()
