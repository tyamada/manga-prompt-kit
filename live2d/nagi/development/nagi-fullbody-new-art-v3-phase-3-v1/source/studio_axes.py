import json
from pathlib import Path
poses=[(0,0,0),(0,7,0),(0,-7,0),(0,0,0),(0,0,7),(0,0,-7),(0,0,0),(-12,7,7),(12,-7,-7),(0,0,0)]
curves=[]
for i,key in enumerate(['ParamAngleX','ParamAngleY','ParamAngleZ','ParamEyeLOpen','ParamEyeROpen','ParamMouthOpenY','ParamBrowLY','ParamBrowRY','ParamEyeBallX','ParamEyeBallY']):
    seg=[]
    for j,xyz in enumerate(poses):
        val=(*xyz,1,1,.23,0,0,0,0)[i]
        for t in (j*1.5,j*1.5+1):
            if seg:seg.append(0)
            seg.extend([t,val])
    seg.extend([0,15,seg[-1]])
    curves.append(dict(Target='Parameter',Id=key,Segments=seg))
meta=dict(Duration=15,Fps=30,Loop=True,AreBeziersRestricted=True,CurveCount=len(curves),TotalSegmentCount=20*len(curves),TotalPointCount=21*len(curves),UserDataCount=0,TotalUserDataSize=0,FadeInTime=0,FadeOutTime=0)
Path(__file__).with_name('studio-axes.motion3.json').write_text(json.dumps(dict(Version=3,Meta=meta,Curves=curves),indent=2)+'\n',encoding='utf8')
