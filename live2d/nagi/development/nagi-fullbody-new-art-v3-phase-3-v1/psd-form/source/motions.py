"""Original animation takes, authored in frames, 30 fps. Input is this rig's own parameter manifest."""
from pathlib import Path
import numpy as np,json,sys,uuid,shutil,zipfile
w=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]
run=out/'runtime'
name='nagi-phase3-v1-form'
run.mkdir(exist_ok=True)
for folder in ['motions','expressions']:(run/folder).mkdir(exist_ok=True)
def write(path,value):
    (run/path).write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
limits={a[0]:list(map(float,a[1:])) for a in map(str.split,(w/'parameters.txt').read_text().splitlines())}
def smooth(n,key,marks):
    start=limits[key][2]
    xy=[(0,start),*marks,(n,start)]
    x=np.arange(n+1)
    arr=np.zeros(n+1)
    for (a,v),(b,u) in zip(xy,xy[1:]):
        assert a<b,(key,a,b)
        t=np.clip((x-a)/(b-a),0,1)
        arr[a:b+1]=(v+(u-v)*t*t*(3-2*t))[a:b+1]
    return arr
def take(n,blink=(),speech=(),**tracks):
    if blink:
        for side in 'RL':
            tracks['Eye'+side+'Open']=[(i+offset,v) for i in blink for offset,v in [(-3,1),(0,0),(1,0),(5,1)]]
    if speech:tracks['MouthOpenY']=speech
    return {k:smooth(n,k,m) for k,m in tracks.items()}
wave=take(81,[31],[(9,.08),(20,.27),(32,.70),(46,.19),(55,.36),(71,0)],
    ArmR=[(4,0),(12,22),(22,25),(30,29),(34,27),(39,17),(46,6),(52,-2),(58,8),(65,14),(76,0)],
    ElbowR=[(4,0),(12,-9),(20,-48),(25,-73),(28,-76),(32,-84),(35,-9),(39,101),(44,150),(50,150),(53,144),(58,92),(65,43),(69,12),(76,0)],
    DepthR=[(4,0),(12,.26),(20,.44),(25,.60),(28,.68),(33,.88),(36,.84),(39,.64),(46,.18),(52,.62),(58,.26),(65,.08),(76,0)],
    WristR=[(10,-10),(21,31),(32,42),(35,45),(39,-4),(44,30),(48,34),(51,21),(53,0),(58,-1),(65,-7),(76,0)],
    PalmR=[(33,0),(39,1),(58,1),(64,0)],Weight=[(22,.09),(55,.08)],
    AngleZ=[(24,2.4),(52,1.6)],MouthSmile=[(14,.48),(59,.58)],
    BrowLY=[(20,.25),(52,.12)],BrowRY=[(20,.22),(54,.15)],
    Hair=[(20,-.24),(33,.24),(56,-.08),(71,.14)],Ribbon=[(15,-.44),(27,.53),(45,-.12),(69,.33)])
explain=take(84,[51],[(10,.2),(18,.58),(26,.12),(33,.31),(39,.15),(49,.58),(55,.23),(61,.42),(72,0)],
    ArmR=[(5,0),(12,1),(20,-3),(27,-5),(34,-7),(39,-9),(52,-9),(60,0),(76,0)],
    ElbowR=[(5,0),(13,20),(20,74),(27,131),(36,109),(49,105),(60,44),(69,14),(76,0)],
    DepthR=[(5,0),(14,.60),(20,.57),(27,.68),(36,.95),(49,.91),(60,.71),(67,.63),(75,0)],
    WristR=[(8,-5),(14,-6),(20,-10),(27,-87),(36,-5),(49,-1),(60,-17),(68,0)],
    Offer=[(10,0),(19,1),(53,1),(61,0)],Weight=[(28,-.17),(59,-.14)],
    AngleX=[(24,-7),(51,-3)],AngleY=[(16,-2),(43,2)],EyeBallX=[(14,-.56),(40,0)],
    BrowRY=[(19,.52),(47,.27)],MouthSmile=[(25,.4),(58,.25)],
    Hair=[(22,.42),(39,-.1),(67,-.23)],Ribbon=[(18,.54),(34,-.28),(66,-.35)])
bow=take(80,(),[(6,.27),(13,.6),(18,.19),(24,.46),(31,0)],
    Bow=[(10,.03),(34,1),(46,.99),(71,0)],AngleY=[(9,-1),(27,-7),(47,-7),(66,1)],
    ArmR=[(14,-6),(33,-11.5),(55,-11.5),(70,0)],ArmL=[(14,6),(33,11.5),(55,11.5),(70,0)],
    ElbowR=[(14,-10),(34,-13),(55,-13),(70,0)],ElbowL=[(14,10),(34,13),(55,13),(70,0)],
    DepthR=[(14,.30),(34,.40),(55,.40),(70,0)],DepthL=[(14,.30),(34,.41),(55,.41),(70,0)],
    WristR=[(14,13),(34,23),(55,23),(70,0)],WristL=[(14,-13),(34,-23),(55,-23),(70,0)],
    EyeROpen=[(16,1),(24,0),(51,0),(61,1)],EyeLOpen=[(16,1),(24,0),(51,0),(61,1)],
    MouthSmile=[(9,.56),(62,.44)],Hair=[(23,.48),(40,-.36),(57,.52),(71,-.21)],
    Ribbon=[(27,-.6),(40,.37),(55,.21),(66,-.5),(74,.14)])
shift=take(102,[45,88],[(16,.34),(25,.13),(31,.51),(38,.01),(61,.48),(71,.18),(76,.4),(85,0)],
    Weight=[(24,-.49),(33,-.47),(69,.51),(76,.44)],AngleZ=[(26,-2.2),(38,-1),(71,2.3)],
    ArmR=[(22,-2),(45,-1),(69,-1),(84,0)],ArmL=[(25,1),(52,0),(70,1),(84,0)],
    ElbowR=[(23,-2),(53,-2),(75,2)],ElbowL=[(26,1),(70,1)],
    EyeBallX=[(14,-.6),(35,-.26),(56,.6),(80,.22)],
    Hair=[(16,.82),(33,-.36),(52,-.89),(74,.5),(88,.43)],Ribbon=[(18,.82),(31,-.38),(53,-.79),(77,.71),(96,-.24)])
turn=take(96,[],EyeLOpen=[(43,1),(47,.55),(51,1)],EyeROpen=[(43,1),(47,.55),(51,1)],AngleX=[(24,-16),(29,-16),(66,16),(72,16)],
    EyeBallX=[(13,-.32),(31,-.24),(56,.46),(76,.19)],BrowLY=[(27,.2),(69,-.08)],
    Hair=[(16,.40),(29,-.19),(47,-.42),(68,.22),(80,.37),(91,-.14)],Ribbon=[(23,.23),(57,-.25),(78,.11)])
mouth=take(62,[14],[(5,.08),(12,.48),(19,.14),(30,1),(35,1),(42,.28),(48,.62),(55,.07)],
    MouthForm=[(12,.44),(21,-.46),(33,.04),(44,.64),(48,-.61),(54,-.34)],
    MouthSmile=[(13,.16),(31,.05),(51,.23)])
seq=[('Wave','あいさつ',15,wave),('Offer','説明',105,explain),('Thanks','お礼',198,bow),
     ('Balance','左右の重心移動',287,shift),('Look','顔の左右往復',398,turn),('Speak','口の開閉',504,mouth)]
for _,_,start,curves in seq[:-1]:
    n=len(next(iter(curves.values())))-1
    curves['Separate']=smooth(n,'Separate',[(5,1),(n-5,1)])
def breathe(t):return .5-.5*np.cos(np.asarray(t)*2*np.pi/132)
alltracks={k:np.full(567,p[2]) for k,p in limits.items()}
for _,_,start,curves in seq:
    for k,a in curves.items():alltracks[k][start:start+len(a)]=a
alltracks['Breath']=breathe(np.arange(567))
alltracks['Breath'][537:]*=np.linspace(1,0,30)**2
idle={'Breath':breathe(np.arange(133)),'Ribbon':.12*np.sin(np.arange(133)*np.pi/66)}
expressions=[
 ('Rest','通常顔',dict(BrowLY=0,BrowRY=0,BrowAngle=0,MouthSmile=0,MouthForm=0,EyeLSmile=0,EyeRSmile=0)),
 ('Ponder','少し考える',dict(BrowLY=.58,BrowRY=-.22,BrowAngle=.46,EyeBallY=.46,EyeBallX=-.32,MouthForm=-.39,MouthSmile=-.24)),
 ('Quiet','静かに驚く',dict(BrowLY=.83,BrowRY=.77,MouthOpenY=.53,MouthForm=-.8)),
 ('Relief','安心して笑う',dict(EyeLOpen=.06,EyeROpen=.06,EyeLSmile=1,EyeRSmile=1,BrowLY=-.23,BrowRY=-.23,MouthSmile=.97,MouthOpenY=.27)),
 ('Soft','微笑む',dict(MouthSmile=.82,MouthForm=.32,BrowAngle=-.18,EyeLOpen=.84,EyeROpen=.84)),
 ('Uneasy','少し困る',dict(BrowAngle=-.9,BrowLY=.08,BrowRY=.14,MouthSmile=-.69,MouthForm=-.29,EyeBallY=-.36))]
refs=dict(Moc=name+'.moc3',Textures=[f.name for f in sorted(w.glob('texture_*.png'))],Expressions=[],Motions={})
for f in [refs['Moc'],*refs['Textures']]:shutil.copyfile(w/f,run/f)
def write_motion(id,title,tr,loop=False):
    n=len(next(iter(tr.values())))-1
    curves=[]
    for k,a in tr.items():
        lo,hi,rest=limits[k]
        assert len(a)==n+1 and a.min()>=lo-1e-5 and a.max()<=hi+1e-5
        assert abs(a[0]-rest)<1e-5 and abs(a[-1]-rest)<1e-5
        segments=[0,round(float(a[0]),6)]
        for i,val in enumerate(a[1:],1):segments.extend([0,round(i/30,8),round(float(val),6)])
        curves.append(dict(Target='Parameter',Id='Param'+k,Segments=segments))
    meta=dict(Duration=n/30,Fps=30,Loop=loop,AreBeziersRestricted=True,CurveCount=len(curves),
              TotalSegmentCount=n*len(curves),TotalPointCount=(n+1)*len(curves),UserDataCount=0,TotalUserDataSize=0,FadeInTime=0,FadeOutTime=0)
    file='motions/'+id+'.motion3.json'
    write(file,dict(Version=3,Meta=meta,Curves=curves))
    refs['Motions'][title]=[dict(File=file,FadeInTime=0,FadeOutTime=0)]
for id,title,_,tr in seq:write_motion(id,title,tr)
write_motion('Breathing','呼吸',idle,True)
write_motion('Sequence','全6動作',alltracks)
for id,title,vals in expressions:
    file='expressions/'+id+'.exp3.json'
    write(file,dict(Type='Live2D Expression',FadeInTime=.25,FadeOutTime=.32,
          Parameters=[dict(Id='Param'+k,Value=v,Blend='Overwrite') for k,v in vals.items()]))
    refs['Expressions'].append(dict(Name=title,File=file))
groups=[dict(Target='Parameter',Name='EyeBlink',Ids=['ParamEyeLOpen','ParamEyeROpen']),dict(Target='Parameter',Name='LipSync',Ids=['ParamMouthOpenY'])]
write(name+'.model3.json',dict(Version=3,FileReferences=refs,Groups=groups,HitAreas=[]))
def uid(s):return uuid.uuid5(uuid.NAMESPACE_URL,name+'-art1/'+s).hex
keys=[]
def hot(id,title,key,button,kind='TriggerAnimation'):
    act=kind=='TriggerAnimation'
    keys.append(dict(HotkeyID=uid(id),Name=title,Action=kind,File=id+('.motion3.json' if act else '.exp3.json'),
        Folder='motions' if act else 'expressions',Triggers=dict(Trigger1=key,Trigger2='',Trigger3='',ScreenButton=button),
        IsGlobal=False,IsActive=True,StopsOnLastFrame=False,DeactivateAfterKeyUp=False,DeactivateAfterSeconds=False,FadeSecondsAmount=0 if act else .25))
for i,(id,title,_,_) in enumerate(seq):
    hot(id,title,['N1','N2','N3','N4','F7','F8'][i],[1,2,3,4,-1,-1][i])
for i,(id,title,_) in enumerate(expressions):hot(id,title,'F'+str(i+1),-1,'ToggleExpression')
hot('Sequence','全6動作','F9',6)
keys.append(dict(HotkeyID=uid('home'),Name='全身表示',Action='MoveModel',File='',Folder='',
    Triggers=dict(Trigger1='',Trigger2='',Trigger3='',ScreenButton=5),
    Position=dict(X=0,Y=0,Z=.8,Rotation=0),IsGlobal=False,IsActive=True,FadeSecondsAmount=.3))
links=[]
for inp,k,low,high in [('FaceAngleX','AngleX',-30,30),('FaceAngleY','AngleY',-20,20),('FaceAngleZ','AngleZ',-30,30),
    ('EyeOpenLeft','EyeLOpen',0,1),('EyeOpenRight','EyeROpen',0,1),('EyeRightX','EyeBallX',-1,1),('EyeRightY','EyeBallY',-1,1),
    ('BrowLeftY','BrowLY',-1,1),('BrowRightY','BrowRY',-1,1),('MouthSmile','MouthSmile',0,1),('MouthOpen','MouthOpenY',0,1)]:
    lo,hi,_=limits[k]
    if k=='MouthSmile':lo=0
    if k=='AngleZ':lo,hi=-7,7
    links.append(dict(Folder='',Name=k,Input=inp,InputRangeLower=low,InputRangeUpper=high,OutputRangeLower=lo,OutputRangeUpper=hi,
        ClampInput=True,ClampOutput=True,UseBlinking=False,UseBreathing=False,OutputLive2D='Param'+k,Smoothing=12 if k.startswith('Angle') else 2,Minimized=False))
write(name+'.vtube.json',dict(Version=1,Name='瀬尾凪 フェーズ3 v1 原画PSD 形状調整版',ModelID=uid('model'),
    FileReferences=dict(Icon='',Model=name+'.model3.json',IdleAnimation='Breathing.motion3.json',IdleAnimationWhenTrackingLost='Breathing.motion3.json'),
    SavedModelPosition=dict(Position=dict(x=0,y=0,z=0),Rotation=dict(x=0,y=0,z=0,w=1),Scale=dict(x=.8,y=.8,z=1)),
    ModelPositionMovement=dict(Use=False,X=0,Y=0,Z=0,SmoothingX=6,SmoothingY=6,SmoothingZ=6),
    ParameterSettings=links,ModelFolder='<VTS_MODEL_BASE_PATH_PLACEHOLDER>',Hotkeys=keys,
    HotkeySettings=dict(UseKeyboardHotkeys=True,SendOnScreenHotkeysToPC=True,OnScreenHotkeyAlpha=75,UseOnScreenHotkeys=True)))
shutil.copyfile(out.parents[2]/'LICENSE.md',run/'LICENSE.md')
(run/'CREDIT.txt').write_text('瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ CC BY 4.0\nhttps://creativecommons.org/licenses/by/4.0/\nフェーズ3 v1　原画PSD 形状調整版・開発版\n',encoding='utf8')
with zipfile.ZipFile(out/(name+'-VTS.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(run.rglob('*')):
        if f.is_file():z.write(f,name+'/'+f.relative_to(run).as_posix())
