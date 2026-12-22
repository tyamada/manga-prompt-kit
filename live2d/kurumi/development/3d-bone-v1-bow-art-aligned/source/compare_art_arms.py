"""Compare annotated motion artwork with projections of the current bow rig."""
import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import preview
from skeleton import NAMES, REST, ROOT, mirrored_finger, pose

OUT=ROOT/'verification/art-arm-comparison'
ART=ROOT/'art/bow-generated.png'
COLORS={'art':'#854018','model':'#056cac'}
POINTS=('shoulder','elbow','wrist','knuckle','tip')
SEGMENTS=('二の腕','前腕','手のひら','指')


def project(point,yaw):
    theta=math.radians(yaw)
    return np.array([point[0]*math.cos(theta)+point[2]*math.sin(theta),point[1]])


def fingers(xyz,basis,side):
    out={}
    for digit in NAMES:
        node=digit+'Distal'+side
        end=np.array([*mirrored_finger(side,digit)[-1],REST[node][2]])
        out[digit]=xyz[node]+basis[node]@(end-REST[node])
    return out


def joints(xyz,basis,side):
    return dict(zip(POINTS,[xyz[n+side] for n in ('UpperArm','Forearm','Palm','MiddleProximal')]
                    +[fingers(xyz,basis,side)['Middle']]))


def tilt(a,b):
    return math.degrees(math.atan2(b[0]-a[0],b[1]-a[1]))


def measure(records):
    positions=[]
    angles=[]
    depths=[]
    tips=[]
    for rec in records:
        t,yaw=rec['time'],rec['yaw']
        xyz,basis=pose('bow',t)
        anchor=np.array(rec['hip'])
        scale=(rec['floor']-anchor[1])/(REST['Root'][1]-xyz['Pelvis'][1])
        body=project(xyz['Pelvis'],yaw)
        registration={}
        for side in 'RL':
            values=joints(xyz,basis,side)
            art=rec.get(side,{})
            projected={k:anchor+scale*(project(v,yaw)-body) for k,v in values.items()}
            registration[side]=projected
            for k,xy in projected.items():
                source=art.get(k)
                if source is None:
                    continue
                delta=xy-np.array(source)
                positions.append([t,yaw,side,k,*np.round(source,1),*np.round(xy,1),*np.round(delta,1)])
                if yaw==90:
                    ref_h=(rec['floor']-anchor[1])
                    desired=(source[0]-anchor[0])/ref_h*100
                    current=(xy[0]-anchor[0])/ref_h*100
                    depths.append([t,k,round(desired,1),round(current,1),round(current-desired,1),
                                   round(values[k][2]-xyz['Pelvis'][2],1)])
            for label,a,b in zip(SEGMENTS,POINTS,POINTS[1:]):
                if a not in art or b not in art:
                    continue
                alpha=tilt(art[a],art[b])
                beta=tilt(projected[a],projected[b])
                angles.append([t,yaw,side,label,round(alpha,1),round(beta,1),round(beta-alpha,1)])
            if yaw==90:
                for name,end in fingers(xyz,basis,side).items():
                    tips.append([t,side,name,*np.round(end-xyz['Pelvis'],1)])
        rec['registration']=registration
    return positions,angles,depths,tips


def export_csv(name,header,rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as out:
        writer=csv.writer(out)
        writer.writerow(header)
        writer.writerows(rows)


def overview(records):
    base=Image.open(ART).convert('RGB').resize((880,960),Image.Resampling.LANCZOS)
    sheet=Image.new('RGB',(1600,1410),'#faf5ee')
    draw=ImageDraw.Draw(sheet)
    preview.text(draw,(16,14),'三輪くるみ　おじぎの原画と腕・手の骨格',29)
    preview.text(draw,(17,52),'茶＝原画で読み取った目印　青＝現行3D骨格　骨盤と床の高さを基準に登録',18)
    for i,rec in enumerate(records):
        x0=i%2*800+12
        y0=i//2*657+88
        yaw=rec['yaw']
        preview.text(draw,(x0,y0),f"{rec['time']:.2f} 秒　"+('斜め45度' if yaw==45 else '真横90度'),22)
        crop=rec['crop']
        mag=1.47
        native=base.crop(crop)
        dim=tuple(round(v*mag) for v in native.size)
        thumb=native.resize(dim,Image.Resampling.LANCZOS)
        for j,(title,color) in enumerate((('原画の目印','art'),('原画に骨格を重ねた比較','model'))):
            ox=x0+6+j*393
            oy=y0+58
            sheet.paste(thumb,(ox,oy))
            preview.text(draw,(ox,y0+31),title,17)
            viewport=lambda point:(ox+(point[0]-crop[0])*mag,oy+(point[1]-crop[1])*mag)
            hx,hy=viewport(rec['hip'])
            draw.line((ox+2,hy,ox+dim[0]-2,hy),fill='#b3a494',width=1)
            draw.ellipse((hx-4,hy-4,hx+4,hy+4),outline='#6e655c',width=2)
            for side in ('R',) if yaw==90 else 'LR':
                values=rec.get(side,{}) if color=='art' else rec['registration'][side]
                for first,second in zip(POINTS,POINTS[1:]):
                    if first not in values or second not in values:
                        continue
                    a,b=viewport(values[first]),viewport(values[second])
                    shade=COLORS[color] if side=='R' else ('#ad744d' if color=='art' else '#5383a9')
                    draw.line((a,b),fill=shade,width=3)
                for key,point in values.items():
                    if color=='model' and key not in rec.get(side,{}):
                        continue
                    x,y=viewport(point)
                    draw.ellipse((x-4,y-4,x+4,y+4),fill=COLORS[color],outline='white')
    sheet.save(OUT/'bow-art-arm-overlay.png')


def main():
    records=json.loads((OUT/'landmarks.json').read_text())['poses']
    p,a,d,f=measure(records)
    export_csv('joint-position.csv',['time','yaw','side','joint','art_x','art_y','model_x','model_y',
                                   'model_minus_art_x','model_minus_art_y'],p)
    export_csv('segment-angle.csv',['time','yaw','side','segment','art_deg','model_deg','model_minus_art_deg'],a)
    export_csv('profile-relative-depth.csv',['time','joint','art_percent_hip_to_floor',
                'model_percent_hip_to_floor','difference_percentage_points','model_art_px_z_from_pelvis'],d)
    export_csv('model-fingertips.csv',['time','side','finger','x_from_pelvis','y_from_pelvis','z_from_pelvis'],f)
    overview(records)


if __name__=='__main__':
    main()
