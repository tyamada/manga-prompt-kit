from pathlib import Path
import csv,json,sys,uuid,shutil,zipfile
import numpy as np
out=Path(__file__).resolve().parents[1]
base=out.parent/'psd-arm-fold'
bones=base/'preview/frame-audit/arms/ray-fit'
def data(file,cols,n):
    with (bones/(file+'.csv')).open(encoding='utf-8-sig') as f:
        rows=list(csv.reader(f))[1:]
    assert all(int(row[0])==i//(2*n) and row[3]=='RL'[i//n%2] for i,row in enumerate(rows))
    return np.array([[float(row[k]) for k in cols] for row in rows]).reshape(567,2,n,-1)
points=data('motion',[6,7,8],5)
twist=data('twist',[7,9,10],1)[:,:,0]
bend=data('segments',[10],14)[...,0]
def read(f):return json.loads(f.read_text('utf8'))
def tracks(file):return {c['Id'][5:]:np.array(c['Segments'][1::3],float) for c in read(file)['Curves']}
digits=data('fingers',range(5,11),5)
original=tracks(base/'runtime/motions/Sequence.motion3.json')
def wrap(a):return (a+180)%360-180

run=out/'runtime'
w=Path(sys.argv[1])
old='nagi-phase3-v1-arm-fold'
name='nagi-3d-bone-v2'
shutil.copytree(base/'runtime',run,dirs_exist_ok=True,ignore=shutil.ignore_patterns(old+'*'))
for f in [name+'.moc3','texture_0.png']:
    shutil.copyfile(w/f,run/f)
shutil.copyfile(w/(name+'.cmo3'),out/(name+'.cmo3'))
def write(f,m):f.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n','utf8')
for suffix in ['.model3.json','.vtube.json']:
    m=read(base/'runtime'/(old+suffix))
    if 'ModelID' in m:
        m['Name']='瀬尾凪 3Dボーンv2'
        for item,key in [(m,'ModelID')]+[(x,'HotkeyID') for x in m['Hotkeys']]:
            item[key]=uuid.uuid5(uuid.NAMESPACE_URL,name+item[key]).hex
    write(run/(name+suffix),json.loads(json.dumps(m).replace(old,name)))
(run/'CREDIT.txt').write_text('瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ CC BY 4.0\nhttps://creativecommons.org/licenses/by/4.0/\n3Dボーンv2・開発版\n','utf8')
takes=[('Wave',15,96),('Offer',105,189),('Thanks',198,278),('Balance',287,389),('Look',398,494),('Speak',504,566)]
gate=np.zeros(567)
for _,lo,hi in takes:
    t=np.arange(hi-lo+1)
    gate[lo:hi+1]=np.sin(np.minimum(1,np.minimum(t,t[::-1])/6)*np.pi/2)**2
driven={'BowHand':np.where(original['Bow']>=.16,np.maximum(.5,original['Bow']),0.)}
def smooth(x):return np.convolve(x,[1,4,6,4,1],'same')/16
for side,sg,i in [('R',1,0),('L',-1,1)]:
    def prior(k):return original[k+side]
    def setkey(k,goal,limit=1,weight=.85,low=-1,high=1):
        a=prior(k)
        driven[k+side]=np.clip(a+gate*weight*smooth(np.clip(goal-a,-limit,limit)),low,high)
        return driven[k+side]
    v=np.diff(points[:,i],axis=1)
    uv=v[...,0]+1j*v[...,1]
    rig=np.array([-19*sg+123j,-25*sg+130j])
    # The calibrated neutral shafts differ slightly from the common bones.
    # Use signed residuals in the parent frame, independent of depth sign.
    def compensate(name,ratio,depth,amount):
        residual=ratio-(1-amount*abs(depth))
        fit=gate*np.clip(.82*residual+.18*smooth(residual),-.024,.024)/.024
        driven[name+side]=fit
        return .024*fit
    def align(k,goal,lo,hi):
        delta=wrap(goal-prior(k))
        return np.clip(prior(k)+gate*(.78*delta+.22*smooth(delta)),lo,hi)
    # First aim at the elbow. Then solve the remaining vector from
    # the attainable elbow to the projected wrist, preserving the depth sign.
    arm=driven['Arm'+side]=align('Arm',np.angle(uv[:,0]/rig[0],deg=True),-100,100)
    up=setkey('Upper',np.sign(v[:,0,2])*np.clip((1-abs(uv[:,0]/rig[0]))/.4,0,1),.9,.98)
    extra=compensate('HumerusFit',abs(uv[:,0]/rig[0]),up,.40)
    reached=rig[0]*(1-.40*abs(up)+extra)*np.exp(1j*np.deg2rad(arm))
    target=uv[:,0]+uv[:,1]-reached
    aim=np.angle(target/rig[1],deg=True)
    elbow=driven['Elbow'+side]=align('Elbow',aim-arm,-150,150)
    depth=setkey('Depth',np.sign(v[:,1,2])*np.clip((1-abs(target/rig[1]))/.78,0,1),.9,.98)
    compensate('RadiusFit',abs(target/rig[1]),depth,.78)
    driven['UpperTaper'+side]=np.zeros(567)
    driven['LowerTaper'+side]=np.zeros(567)
    driven['Rim'+side]=gate*smooth(np.clip(.65*v[:,1,2]/134.3933+.35*twist[:,i,2]/90,-1,1))
    # Distal spread in the rotating palm frame, projected length retained.
    vec=digits[:,i,:,3:]-digits[:,i,:,:3]
    lateral=((vec[:,:,0]+1j*vec[:,:,1])*np.exp(-1j*np.angle(uv[:,2,None]))).imag
    for n,digit in enumerate(['Thumb','Index','Middle','Ring','Little']):
        driven[digit+'Fan'+side]=gate*smooth(np.clip((lateral[0,n]-lateral[:,n])/28,-1,1))
    palm=np.angle(uv[:,2]/uv[0,2],deg=True)
    correction=wrap(palm-arm-elbow-prior('Wrist'))
    setkey('Wrist',prior('Wrist')+correction,20,.68,-90,90)
    u,roll,f=(twist[:,i]-twist[0,i]).T
    setkey('ArmTwist',u/100,weight=.65)
    setkey('ForeTwist',f/100,weight=.65)
    setkey('HandRoll',roll/120,weight=.55)
    setkey('HandPitch',(v[:,2,2]-v[0,2,2])/55,weight=.55)
    setkey('HandDepth',(points[:,i,2,2]-points[0,i,2,2])/260)
    setkey('CuffOpen',.72*(v[:,1,2]/134.3933)**2,low=0)
    for digit,first,end in zip(['Thumb','Index','Middle','Ring','Little'],[0,2,5,8,11],[2,5,8,11,14]):
        flex=bend[:,i,first:end].sum(axis=1)
        setkey(digit+'Curl',(flex-flex[0])/135,weight=.72,low=0)
    # Preserve the intact artwork at rest and the rig's hand switches.
    driven['SeparateFingers'+side]=(gate>0).astype(float)
profile=Path(__file__).with_name('taper.csv')
if profile.exists():
    tab=np.genfromtxt(profile,delimiter=',',names=True)
    for key in tab.dtype.names:
        assert key in driven and len(tab)==567
        driven[key]=gate*tab[key]
for key,lo,hi in takes+[('Sequence',0,566)]:
    path=run/'motions'/(key+'.motion3.json')
    m=read(path)
    curves={c['Id']:c for c in m['Curves']}
    for k,values in driven.items():
        a=values[lo:hi+1]
        assert a[0]==a[-1]==0
        seg=[0,0]
        for j,val in enumerate(a[1:],1):seg.extend([0,round(j/30,8),round(float(val),6)])
        curves['Param'+k]=dict(Target='Parameter',Id='Param'+k,Segments=seg)
    m['Curves']=list(curves.values())
    n=len(curves)
    m['Meta'].update(CurveCount=n,TotalSegmentCount=n*(hi-lo),TotalPointCount=n*(hi-lo+1))
    write(path,m)
with zipfile.ZipFile(out/(name+'-VTS.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for file in sorted(run.rglob('*')):
        if file.is_file():z.write(file,name+'/'+file.relative_to(run).as_posix())
