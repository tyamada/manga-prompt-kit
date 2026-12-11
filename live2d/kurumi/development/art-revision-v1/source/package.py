"""Package the new SDK 5.0 runtime using the existing input assignments."""
import argparse
import json
from pathlib import Path
import shutil
import uuid
from zipfile import ZipFile, ZIP_DEFLATED

NAME='kurumi-art-revision-cuff-hem'
POSE='ParamKurumiNewPose'
ORDERS={'wave':(0,4,'Wave'), 'point':(6,4,'Point'),
        'palm':(12,6,'Palm'), 'bow':(20,4,'Bow')}
FACE_DEFAULTS={'ParamEyeLOpen':1,'ParamEyeROpen':1,'ParamMouthOpenY':0,
               'ParamMouthForm':0,'ParamBrowLY':0,'ParamBrowRY':0}
SUPPORTED=set(FACE_DEFAULTS)|{POSE,'ParamEyeBallX','ParamEyeBallY','ParamBreath',
                             'ParamAngleX','ParamAngleY','ParamAngleZ',
                             'ParamBodyAngleX','ParamBodyAngleY','ParamBodyAngleZ'}

def write(path,d):
    path.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')

def uid(label):
    return uuid.uuid5(uuid.NAMESPACE_URL,f'manga-prompt-kit/{NAME}/{label}').hex

def steps(keys,mode=0):
    output=list(keys[0])
    for t,v in keys[1:]:
        output.extend((mode,t,v))
    return output

def curve(id_,segments):
    return {'Target':'Parameter','Id':id_,'Segments':segments}

def motion(duration,curves,loop=False):
    count=sum((len(c['Segments'])-2)//3 for c in curves)
    return {'Version':3,'Meta':{'Duration':duration,'Fps':60,'Loop':loop,
            'AreBeziersRestricted':True,'CurveCount':len(curves),
            'TotalSegmentCount':count,'TotalPointCount':count+len(curves),
            'UserDataCount':0,'TotalUserDataSize':0,'FadeInTime':0.15,'FadeOutTime':0.15},
            'Curves':curves}

def used_keys(original):
    seg=original['Segments']
    assert all(seg[i]==2 for i in range(2,len(seg),3))
    return [tuple(seg[:2])]+[(seg[i+1],seg[i+2]) for i in range(2,len(seg),3)]

def transition_keys(keys, offset, duration, name):
    changes=[keys[i][0] for i in range(1,len(keys)-1)]
    result=[(0.,0.,0),(.025,float(offset),2)]
    for i,t in enumerate(changes):
        old_time=changes[i-1] if i else 0.0
        new_time=changes[i+1] if i+1<len(changes) else duration
        width=(.30 if name!='bow' else (.53 if i>=3 else .38)) if i not in (0,len(changes)-1) else .62 if name=='bow' and i else .54
        begin=max(.038,t-min(width*.58,(t-old_time)*(.63 if name=='bow' and i==len(changes)-1 else .49)))
        end=min(duration-.051,t+min(width*.42,(new_time-t)*(.70 if name=='bow' and i==len(changes)-1 else .49)))
        for fraction,eased in ((0.,0.),(.25,.15625),(.5,.5),(.75,.84375),(1.,1.)):
            result.append((round(begin+(end-begin)*fraction,5),offset+i+eased,0))
    result.append((duration,0.,2))
    return result


def mixed_segments(keys):
    out=list(keys[0][:2])
    for t,v,mode in keys[1:]:
        out.extend((mode,t,v))
    return out


def pose_curve(keys):
    data=curve(POSE,mixed_segments(keys))
    # The short switches between identical idle drawings stay discrete.
    data.update(FadeInTime=0,FadeOutTime=0)
    return data


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for v in ('output','build','v1'): p.add_argument(v,type=Path)
    a=p.parse_args()
    out=a.output/NAME
    out.mkdir(parents=True,exist_ok=True)
    for folder in ('textures','motions','expressions'): (out/folder).mkdir(exist_ok=True)
    for ext in ('moc3','cdi3.json'):
        shutil.copy2(a.build/f'{NAME}.{ext}',out)
    shutil.copy2(a.v1/'LICENSE.md',out)
    shutil.copy2(a.v1/'kurumi-icon.png',out)
    textures=sorted(a.build.glob('texture_*.png'),key=lambda f:int(f.stem.split('_')[1]))
    for f in textures: shutil.copy2(f,out/'textures'/f.name)
    docs={'Version':3,'FileReferences':{'Moc':NAME+'.moc3','DisplayInfo':NAME+'.cdi3.json',
            'Textures':[f'textures/{f.name}' for f in textures],
            'Motions':{},'Expressions':[]},'Groups':[],'HitAreas':[]}
    combined=[(0,0,0)]
    slot_time=0.
    curves_by_motion={}
    for name,(offset,count,label) in ORDERS.items():
        previous=json.loads((a.v1/'motions'/f'{name}.motion3.json').read_text())
        duration=previous['Meta']['Duration']
        target='ParamKurumiBowCel' if name=='bow' else 'ParamKurumiArmCel'
        old=next(c for c in previous['Curves'] if c['Id']==target)
        keys=used_keys(old)
        if name=='bow': keys=[(t,v+14 if v else 0) for t,v in keys]
        assert len(set(v for _,v in keys))==count+1,keys
        assert keys[-1]==(duration,0)
        if name=='bow':
            # Reuse the shallow drawing on the way up, carrying the hair
            # and skirt into the standing contour through a separate interval.
            duration=3.78
            keys=[(t,v) for t,v in keys if t<2.85]
            keys.extend([(2.88,15),(3.40,0),(duration,0)])
        revised=transition_keys(keys,offset,duration,name)
        curves=[pose_curve(revised)]
        if name!='bow':
            mid=keys[3][0]
            accents={
                'ParamEyeLOpen':[(0,1),(mid-.19,1),(mid-.08,.22),(mid+.05,1),(duration,1)],
                'ParamEyeROpen':[(0,1),(mid-.19,1),(mid-.08,.22),(mid+.05,1),(duration,1)],
                'ParamMouthOpenY':[(0,0),(mid-.19,0),(mid+.05,.42),(mid+.52,0),(duration,0)],
                'ParamBrowLY':[(0,0),(mid-.25,0),(mid,.38),(mid+.5,0),(duration,0)],
                'ParamBrowRY':[(0,0),(mid-.25,0),(mid,.30),(mid+.5,0),(duration,0)]}
            curves.extend(curve(id_,steps(k)) for id_,k in accents.items())
        curves_by_motion[name]=(duration,keys)
        write(out/'motions'/f'{name}.motion3.json', motion(duration,curves))
        docs['FileReferences']['Motions'][label]=[{'File':f'motions/{name}.motion3.json'}]
        combined.extend((round(t+slot_time,5),v,m) for t,v,m in revised[1:])
        slot_time+=duration+.52
    combined.append((round(slot_time,5),0,2))
    write(out/'motions'/'illustration-introduction.motion3.json',motion(round(slot_time,5),
        [pose_curve(combined)]))
    docs['FileReferences']['Motions']['Illustration Introduction']=[{'File':'motions/illustration-introduction.motion3.json'}]
    write(out/'motions'/'breathing.motion3.json',motion(4.2,[curve('ParamBreath',
        steps([(0,0),(1.05,.5),(2.1,1),(3.15,.5),(4.2,0)]))],True))
    docs['FileReferences']['Motions']['Idle']=[{'File':'motions/breathing.motion3.json'}]
    for name,items in {'smug':{'ParamMouthForm':.58,'ParamBrowRY':.52,'ParamBrowLY':-.28},
                       'surprise':{'ParamMouthOpenY':.82,'ParamBrowRY':.8,'ParamBrowLY':.8}}.items():
        path=f'expressions/{name}.exp3.json'
        write(out/path,{'Type':'Live2D Expression','FadeInTime':.2,'FadeOutTime':.2,
              'Parameters':[{'Id':k,'Value':v,'Blend':'Overwrite'} for k,v in items.items()]})
        docs['FileReferences']['Expressions'].append({'Name':name,'File':path})
    write(out/(NAME+'.model3.json'),docs)
    settings=json.loads(next(a.v1.glob('*.vtube.json')).read_text())
    settings.update(Name=NAME,ModelID=uid('model'),SavedActiveExpressions=[],
                    ArtMeshDetails={},ParameterCustomization={},PhysicsCustomizationSettings={})
    settings['FileReferences']['Model']=NAME+'.model3.json'
    settings['ParameterSettings']=[key for key in settings['ParameterSettings']
                                   if key['OutputLive2D'] in SUPPORTED]
    hotkeys={'Wave','Point','Palm','Bow','Illustration Introduction','Smug','Surprise','Clear expressions'}
    settings['Hotkeys']=[key for key in settings['Hotkeys'] if key['Name'] in hotkeys]
    for key in settings['Hotkeys']:
        key['HotkeyID']=uid(key['Name'])
    write(out/(NAME+'.vtube.json'),settings)

if __name__=='__main__':
    main()
