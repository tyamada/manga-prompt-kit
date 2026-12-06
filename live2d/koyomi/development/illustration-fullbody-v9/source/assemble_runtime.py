"""Assemble the SDK 5 runtime with single-cel palm turns and the v8 arm paths and speech."""
import json
from pathlib import Path
import shutil
import sys
from uuid import NAMESPACE_URL, uuid5

base, target, builds = map(Path, sys.argv[1:])
version = 'koyomi-illustration-v9'
shutil.copytree(base, target, dirs_exist_ok=True)
for suffix in ('moc3', 'cdi3.json'):
    shutil.copyfile(builds / f'{version}.{suffix}', target / f'{version}.{suffix}')
for texture in sorted(builds.glob('texture_*.png')):
    shutil.copyfile(texture, target / 'textures' / texture.name)

def load(path):
    return json.loads(path.read_text())

def save(data, path):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

PALM_ID = 'ParamRigPalmTurnR'
# Switch drawings midway between adjacent authored orientations. These times
# follow the original continuous turn, with the same arm and voice curves.
PALM_KEYS = [(0,0),(.403,.08),(.466,.16),(.508,.23),(.550,.32),
             (.608,.47),(.697,.66),(.875,1),(1.77,.66),(1.94,.47),
             (2.04,.32),(2.09,.23),(2.13,.16),(2.17,.08),(2.21,0)]

def curve_sizes(segments):
    count,points,index=0,1,2
    while index<len(segments):
        bezier=segments[index]==1
        count+=1
        points+=3 if bezier else 1
        index+=7 if bezier else 3
    return count,points

for name, shift in [('gesture-present',0),('gestures-showcase',1)]:
    path=target/'motions'/f'{name}.motion3.json'
    document=load(path)
    meta=document['Meta']
    entry=next(c for c in document['Curves'] if c['Id']==PALM_ID)
    old_segments,old_points=curve_sizes(entry['Segments'])
    samples=[PALM_KEYS[0],*((round(t+shift,3),v) for t,v in PALM_KEYS[1:]),(meta['Duration'],0)]
    stepped=list(samples[0])
    for t,v in samples[1:]:
        stepped.extend([2,t,v])
    entry['Segments']=stepped
    entry['FadeInTime']=0
    entry['FadeOutTime']=0
    new_segments,new_points=curve_sizes(stepped)
    meta['TotalSegmentCount']+=new_segments-old_segments
    meta['TotalPointCount']+=new_points-old_points
    save(document,path)

old='koyomi-illustration-v8'
model=load(base/f'{old}.model3.json')
refs=model['FileReferences']
refs['Moc']=f'{version}.moc3'
refs['DisplayInfo']=f'{version}.cdi3.json'
refs['Textures']=[f'textures/{p.name}' for p in sorted(builds.glob('texture_*.png'))]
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
