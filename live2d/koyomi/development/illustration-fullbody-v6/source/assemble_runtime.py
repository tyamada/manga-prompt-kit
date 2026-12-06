"""Build the SDK 5 runtime around the v6 poses while retaining the v5 speech and expressions."""
import json
from pathlib import Path
import shutil
import sys
from uuid import NAMESPACE_URL, uuid5

base, target, builds = map(Path, sys.argv[1:])
version = 'koyomi-illustration-v6'
shutil.copytree(base, target, dirs_exist_ok=True)
for suffix in ('moc3', 'cdi3.json'):
    shutil.copyfile(builds / f'{version}.{suffix}', target / f'{version}.{suffix}')
for texture in sorted(builds.glob('texture_*.png')):
    shutil.copyfile(texture, target / 'textures' / texture.name)

def load(path):
    return json.loads(path.read_text())

def save(data, path):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def curve(name, keys):
    """Use monotone cubic tangents with zero slope at the start and end."""
    sections = [(b[0]-a[0], (b[1]-a[1])/(b[0]-a[0])) for a,b in zip(keys, keys[1:])]
    tangents = [0]
    for (hl,sl),(hr,sr) in zip(sections, sections[1:]):
        if sl*sr <= 0:
            tangents.append(0)
            continue
        wl,wr = 2*hr+hl,hr+2*hl
        tangents.append((wl+wr)/(wl/sl+wr/sr))
    tangents.append(0)
    values = list(keys[0])
    for i,((a,x),(b,y)) in enumerate(zip(keys,keys[1:])):
        third = (b-a)/3
        values.extend([1,a+third,x+third*tangents[i],b-third,y-third*tangents[i+1],b,y])
    return {'Target':'Parameter','Id':name,'Segments':[round(x,7) for x in values]}

def motion(curves, duration, loop=False):
    total_segments = total_points = 0
    for c in curves:
        segments = c['Segments']
        total_points += 1
        cursor = 2
        while cursor < len(segments):
            bezier = segments[cursor] == 1
            total_segments += 1
            total_points += 3 if bezier else 1
            cursor += 7 if bezier else 3
    return {'Version':3,'Meta':{'Duration':duration,'Fps':60,'Loop':loop,
            'AreBeziersRestricted':True,'CurveCount':len(curves),'TotalSegmentCount':total_segments,
            'TotalPointCount':total_points,'UserDataCount':0,'TotalUserDataSize':0,
            'FadeInTime':.18 if loop else 0,'FadeOutTime':.18 if loop else 0},
            'Curves':curves}

def curves(names):
    return [curve(n,p) for n,p in names.items()]

shoulder, elbow, wrist = ('ParamRig'+name+'R' for name in ['Shoulder','Elbow','Wrist'])
palm='ParamRigPalmTurnR'
body='ParamRigBowTorso'
head='ParamRigBowHead'
weight='ParamRigWeightShift'
present = {
    shoulder:[(0,0),(.28,2),(.69,4),(1.0,5),(1.53,4),(1.95,2.5),(2.35,1),(2.7,0)],
    elbow:[(0,0),(.28,14),(.69,50),(1.0,68),(1.53,65),(1.95,42),(2.35,13),(2.7,0)],
    wrist:[(0,0),(.28,-2),(.69,1),(1.0,3),(1.53,3),(1.95,1),(2.35,-2),(2.7,0)],
    palm:[(0,0),(.32,0),(.53,.25),(.82,.86),(1.04,1),(1.45,1),(1.76,.88),(2.05,.37),(2.28,0),(2.7,0)]
}
bow = {
    body:[(0,0),(.25,.08),(.62,.75),(.87,1),(1.1,1),(1.42,.55),(1.8,.07),(2.1,0)],
    head:[(0,0),(.28,0),(.58,.45),(.91,1),(1.14,1),(1.47,.56),(1.88,.05),(2.1,0)],
    'ParamRigBowGaze':[(0,0),(.23,0),(.46,.38),(.70,1),(1.21,1),(1.51,.47),(1.86,0),(2.1,0)],
    shoulder:[(0,0),(.36,-4),(.64,-15),(.94,-24),(1.17,-24),(1.48,-13),(1.82,-2),(2.1,0)],
    'ParamRigShoulderL':[(0,0),(.36,-4),(.64,-15),(.94,-24),(1.17,-24),(1.48,-13),(1.82,-2),(2.1,0)],
    wrist:[(0,0),(.64,5),(1,10),(1.28,9),(1.7,4),(2.1,0)],
    'ParamRigWristL':[(0,0),(.64,5),(1,10),(1.28,9),(1.7,4),(2.1,0)],
}
specs={
    'Present':('gesture-present',motion(curves(present),2.7)),
    'Thanks':('gesture-thanks',motion(curves(bow),2.1)),
    'IdleWeight':('idle-weight',motion(curves({weight:[(0,0),(1.6,-.66),(3.4,0),(5.1,.66),(6.8,0)]}),6.8,True)),
}
def close_arm_motion(name):
    motion_data=load(base/'motions'/f'{name}.motion3.json')
    shoulder_scale={'wave':.32,'point':.29,'fist':.30,'introduction':.30}[name]
    elbow_scale={'wave':1.29,'point':1.32,'fist':1.29,'introduction':1.30}[name]
    factors={shoulder:shoulder_scale,elbow:elbow_scale,wrist:.66}
    for c in motion_data['Curves']:
        if c['Id'] not in factors:
            continue
        parts=c['Segments']
        mult=factors[c['Id']]
        parts[1]=round(parts[1]*mult,6)
        offset=2
        while offset<len(parts):
            count=3 if parts[offset]==1 else 1
            for i in range(count):
                index=offset+2+2*i
                parts[index]=round(parts[index]*mult,6)
            offset+=1+count*2
    return motion_data

for name in ('wave','point','fist','introduction'):
    save(close_arm_motion(name),target/'motions'/f'{name}.motion3.json')
intro=close_arm_motion('introduction')
duration=intro['Meta']['Duration']
showcase={weight:[(0,0),(.55,-.54),(1.17,-.08),(2.5,.23),(3.56,0),(5.77,0),(6.7,.72),(7.8,0),(8.65,-.72),(9.55,0)]}
for start, gesture in [(1.0,present),(4.04,bow)]:
    for name, keys in gesture.items():
        points=showcase.setdefault(name,[(0,0)])
        points.extend((round(t+start,3),value) for t,value in keys)
for points in showcase.values():
    if points[-1][0]<duration:
        points.append((duration,0))
face_channels={'ParamEyeLOpen','ParamEyeROpen','ParamMouthOpenY','ParamBreath','ParamAngleZ','ParamBodyAngleZ'}
show=motion([c for c in intro['Curves'] if c['Id'] in face_channels]+curves(showcase),duration)
specs['GestureShowcase']=('gestures-showcase',show)
for _,(name,data) in specs.items():
    save(data,target/'motions'/f'{name}.motion3.json')

old='koyomi-illustration-v5'
model=load(base/f'{old}.model3.json')
refs=model['FileReferences']
refs['Moc']=f'{version}.moc3'
refs['DisplayInfo']=f'{version}.cdi3.json'
refs['Textures']=[f'textures/{p.name}' for p in sorted(builds.glob('texture_*.png'))]
for group,(name,_) in specs.items():
    refs['Motions'][group]=[{'File':f'motions/{name}.motion3.json'}]
save(model,target/f'{version}.model3.json')
settings=load(base/f'{old}.vtube.json')
settings['Name']=version
settings['ModelID']=uuid5(NAMESPACE_URL,version).hex
settings['FileReferences']['Model']=f'{version}.model3.json'
settings['FileReferences']['IdleAnimation']='idle-weight.motion3.json'
settings['FileReferences']['IdleAnimationWhenTrackingLost']='idle-weight.motion3.json'
save(settings,target/f'{version}.vtube.json')
for ext in ('model3.json','vtube.json','moc3','cdi3.json'):
    (target/f'{old}.{ext}').unlink()
