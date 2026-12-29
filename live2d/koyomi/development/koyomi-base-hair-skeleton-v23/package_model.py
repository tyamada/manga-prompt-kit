import json, shutil
from pathlib import Path
def save(name,obj):
    Path(name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
for name in ['Hair23.cdi3.json','Hair23.moc3','texture_0.png']:
    shutil.copyfile(Path('scratch')/name,name)
motions={}
for i,k in enumerate(['Turn','ShoulderCycle','ShoulderRaised']):
    file=k+'.motion3.json'
    curves=[dict(Target='Parameter',Id='ParamHairTurn',Segments=[0,0,0,6,360]),dict(Target='Parameter',Id='ParamHairMode',Segments=[0,i,0,6,i])]
    save(file,dict(Version=3,Meta=dict(Duration=6,Fps=120,Loop=True,AreBeziersRestricted=True,CurveCount=2,TotalSegmentCount=2,TotalPointCount=4,UserDataCount=0,TotalUserDataSize=0),Curves=curves))
    motions[k]=[dict(File=file,FadeInTime=0,FadeOutTime=0)]
save('Hair23.model3.json',dict(Version=3,FileReferences=dict(Moc='Hair23.moc3',Textures=['texture_0.png'],DisplayInfo='Hair23.cdi3.json',Motions=motions)))
