"""Original animation takes, authored in frames, 30 fps. Input is this rig's own parameter manifest."""
from pathlib import Path
import numpy as np,json,sys,uuid,shutil,zipfile
w=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]
run=out/'runtime'
name='nagi-phase3-v1-arm-fold'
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
    ArmR=[(4, 0), (12, 22), (20, 24), (25, 26), (29, 29), (32, 28), (35, 26), (37, 23), (39, 19), (42, 14), (45, 11), (47, 9), (50, 3), (52, 0), (55, 1), (58, 3), (61, 6), (65, 7), (69, 5), (76, 0)],
    UpperR=[(4, 0), (12, 0), (20, 0.12), (25, 0.3), (29, 0.46), (32, 0.59), (35, 0.65), (37, 0.7), (39, 0.77), (42, 0.79), (45, 0.77), (47, 0.7), (50, 0.45), (52, 0.28), (55, 0.17), (58, 0.1), (61, 0.03), (65, 0), (69, 0), (76, 0)],
    ElbowR=[(4, 0), (12, -9), (20, -43), (25, -58), (29, -63), (32, -50), (35, -12), (37, 29), (39, 70), (42, 118), (45, 146), (47, 148), (50, 148), (52, 139), (55, 122), (58, 91), (61, 68), (65, 53), (69, 18), (76, 0)],
    DepthR=[(4, 0), (12, 0.26), (20, 0.38), (25, 0.48), (29, 0.63), (32, 0.78), (35, 0.77), (37, 0.72), (39, 0.59), (42, 0.52), (45, 0.53), (47, 0.55), (50, 0.71), (52, 0.77), (55, 0.56), (58, 0.2), (61, 0.12), (65, 0.02), (69, 0.05), (76, 0)],
    WristR=[(4, 0), (12, -10), (20, 26), (25, 14), (29, 7), (32, 10), (35, 22), (37, 26), (39, 23), (42, 20), (45, 29), (47, 32), (50, 23), (52, 15), (55, -1), (58, 5), (61, 8), (65, -10), (69, -8), (76, 0)],
    PalmR=[(33,0),(39,1),(58,1),(64,0)],Weight=[(22,.09),(55,.08)],
    AngleZ=[(24,2.4),(52,1.6)],MouthSmile=[(14,.48),(59,.58)],
    BrowLY=[(20,.25),(52,.12)],BrowRY=[(20,.22),(54,.15)],
    Hair=[(20,-.24),(33,.24),(56,-.08),(71,.14)],Ribbon=[(15,-.44),(27,.53),(45,-.12),(69,.33)])
explain=take(84,[51],[(10,.2),(18,.58),(26,.12),(33,.31),(39,.15),(49,.58),(55,.23),(61,.42),(72,0)],
    ArmR=[(5, 0), (12, 1), (17, 5), (20, 6), (23, 1), (25, -1), (27, -1), (30, -2), (32, -4), (36, -7), (40, -7), (46, -7), (51, -7), (56, -5), (60, -4), (66, -2), (75, 0)],
    UpperR=[(5, 0), (12, 0.12), (17, 0.36), (20, 0.57), (23, 0.79), (25, 0.8), (27, 0.70), (30, 0.56), (32, 0.47), (36, 0.16), (40, 0.18), (46, 0.18), (51, 0.18), (56, 0.21), (60, 0.26), (66, 0.14), (75, 0)],
    ElbowR=[(5, 0), (12, 16), (17, 23), (20, 31), (23, 52), (25, 57), (27, 61), (30, 87), (32, 94), (36, 98), (40, 96), (46, 95), (51, 94), (56, 73), (60, 43), (66, 18), (75, 0)],
    DepthR=[(5, 0), (12, 0.37), (17, 0.48), (20, 0.57), (23, 0.92), (25, 1), (27, 0.99), (30, 0.89), (32, 0.83), (36, 0.98), (40, 0.94), (46, 0.96), (51, 0.95), (56, 0.84), (60, 0.65), (66, 0.49), (75, 0)],
    WristR=[(5, 0), (12, -3), (17, 8), (20, 23), (22, 16), (24, 12), (25, 14), (27, 15), (29, 9), (30, 5), (32, 5), (36, 6), (40, 6), (46, 7), (51, 7), (56, -3), (60, -18), (66, -9), (75, 0)],
    Fan=[(20,0),(23,.65),(25,1),(27,.94),(30,.43),(33,0)],Offer=[(10,0),(19,1),(53,1),(61,0)],Weight=[(28,-.17),(59,-.14)],
    AngleX=[(24,-7),(51,-3)],AngleY=[(16,-2),(43,2)],EyeBallX=[(14,-.56),(40,0)],
    BrowRY=[(19,.52),(47,.27)],MouthSmile=[(25,.4),(58,.25)],
    Hair=[(22,.42),(39,-.1),(67,-.23)],Ribbon=[(18,.54),(34,-.28),(66,-.35)])
# Lift the bent forearm as the fingers fan out, keeping the wrist continuous.
explain['UpperR']+=.19*explain['Fan']
explain['WristR']-=2*explain['Fan']
bow=take(80,(),[(6,.19),(10,.30),(13,0),(18,.04),(24,0),(29,.04),(32,.61),(35,.66),(37,0),(41,0),(44,.34),(47,.45),(50,.25),(52,0),(55,.22),(58,0),(63,.14),(67,0),(73,.13),(77,0)],
    HeadDip=[(6,.03),(14,.12),(23,.37),(27,.44),(35,.98),(39,1),(46,.98),(51,.783),(57,.64),(60,.60),(64,.19),(69,0)],
    Bow=[(10,.03),(34,1),(46,.99),(71,0)],AngleY=[(9,-1),(27,-7),(47,-7),(66,1)],
    ArmR=[(14,-6),(33,-11.5),(55,-11.5),(70,0)],ArmL=[(14,6),(33,11.5),(55,11.5),(70,0)],
    ElbowR=[(14,-10),(34,-13),(55,-13),(70,0)],ElbowL=[(14,10),(34,13),(55,13),(70,0)],
    DepthR=[(14,.30),(34,.40),(55,.40),(70,0)],DepthL=[(14,.30),(34,.41),(55,.41),(70,0)],
    WristR=[(14,13),(34,23),(55,23),(70,0)],WristL=[(14,-13),(34,-23),(55,-23),(70,0)],
    EyeROpen=[(16,1),(22,.87),(27,.79),(30,.52),(33,0),(51,0),(56,.88),(61,1)],EyeLOpen=[(16,1),(22,.87),(27,.79),(30,.52),(33,0),(51,0),(56,.88),(61,1)],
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
# Smoothly interpolate the angle samples; both ends return with zero velocity.
def turn_curve(marks,start=398,count=97):
    x,y=np.array(marks,float).T
    d=np.diff(y)/np.diff(x)
    m=np.zeros_like(y)
    for j in range(1,len(y)-1):
        if d[j-1]*d[j]>0:m[j]=2*d[j-1]*d[j]/(d[j-1]+d[j])
    a=np.arange(count)+start
    i=np.clip(np.searchsorted(x,a)-1,0,len(x)-2)
    h=x[i+1]-x[i]; t=(a-x[i])/h
    return y[i]+(y[i+1]-y[i])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*m[i]-t*m[i+1])
bow['HeadDip']=turn_curve([(0,0),(6,.036),(13,.12),(18,.205),(24,.365),(27,.45),(30,.66),(35,.975),(37,1),(44,.975),(47,.946),(52,.80),(57,.659),(60,.614),(62,.481),(65,.161),(67,.104),(71,0),(80,0)],0,81)
turn['AngleX']=turn_curve([(398,0),(404,-2.3),(410,-6.6),(415,-12.7),(420,-16),(425,-16),
    (428,-14.6),(430,-12.5),(433,-7.3),(436,-3.5),(440,-1.7),(445,0),(448,2.5),(452,4.1),
    (457,6.2),(460,9.0),(462,11.8),(465,15.1),(468,16),(471,16),(475,13.6),
    (478,10.3),(481,6.8),(484,4.3),(489,2.2),(494,0)])
# Subpixel vertical offsets in canvas pixels, sampled against the preceding rig.
levels=np.genfromtxt(Path(__file__).with_name("levels.csv"),names=True,delimiter=",")
for key in ("LevelR","LevelL","LevelLip"):turn[key]=levels[key]
# Ease into neutral. Preserve the vertical registration of both irises and lip.
old_x=turn['AngleX'].copy()
turn['AngleX'][86:]=[4.3,3.53,2.8,2.14,1.56,1.06,.67,.36,.16,.04,0]
for key,gain in zip(("LevelR","LevelL","LevelLip"),(.015,.020,.004125)):
    turn[key]+=(old_x-turn['AngleX'])*gain
# Chest-level carry and independent lower curvature; no offsets at rest.
turn['LockCarry']=turn_curve([(398,0),(410,.08),(416,.04),(422,.09),(430,.19),(438,.22),
    (441,.26),(444,.41),(446,.59),(449,.80),(451,.77),(454,.59),(457,.35),(461,.08),(468,-.02),
    (476,-.08),(484,.23),(488,.27),(494,0)])
turn['LockCurve']=turn_curve([(398,0),(409,.58),(415,.38),(421,.55),(430,.79),
    (442,.95),(448,.89),(454,1),(462,.65),(468,1),(477,.92),(485,.78),(494,0)])
mouth=take(62,[14],[(5,.08),(12,.48),(19,.14),(30,1),(35,1),(42,.28),(48,.62),(55,.07)],
    MouthForm=[(12,.44),(21,-.46),(33,.04),(44,.64),(48,-.61),(54,-.34)],
    MouthSmile=[(13,.16),(31,.05),(51,.23)])
# 2D offsets relative to the first take, sampled on the reference timeline.
# Solve the projected upper arm first, then aim the forearm at the wrist.
def reach(take,start,side,marks):
    length=len(take['ArmR'])
    def get(name):return take.get(name+side,np.zeros(length))
    def vec(a,r):return r*np.exp(1j*np.deg2rad(a))
    def angle(a):return (np.rad2deg(np.angle(a))+180)%360-180
    def ease(a):
        a=np.pad(a,(2,2),mode='edge')
        return np.convolve(a,[1,4,6,4,1],'valid')/16
    values=np.array(marks)
    ex,ey,wx,wy,tilt=[turn_curve(list(zip(values[:,0],v)),start,length) for v in values.T[1:]]
    sign=1 if side=='R' else -1
    upper=complex(-19*sign,123)
    lower=complex(-25*sign,130)
    arm,bend=get('Arm'),get('Elbow')
    elbow=upper*vec(arm,1-.40*get('Upper'))
    wrist=elbow+lower*vec(arm+bend,1-.78*get('Depth'))
    goal=elbow+ex+1j*ey
    a=angle(goal/upper)
    scale=np.clip(abs(goal/upper),.60,1)
    end=wrist+wx+1j*wy-upper*vec(a,scale)
    b=angle(end/lower/vec(a,1))
    b+=360*(b-bend < -180)
    b-=360*(b-bend > 180)
    b=np.clip(b,-150,150)
    roll=get('Wrist')+arm+bend-a-b+tilt
    for name,v in [('Arm',a),('Upper',(1-scale)/.40),('Elbow',b),('Depth',(1-abs(end/lower))/.78),('Wrist',roll)]:
        k=name+side
        lo,hi,_=limits[k]
        if k.startswith(('Upper','Depth')):lo=0
        change=np.clip(v,lo,hi)-get(name)
        curve=np.clip(get(name)+ease(change),lo,hi)
        curve[0]=curve[-1]=0
        take[k]=curve
reach(wave,15,'R',[
 (15,0,0,0,0,0),(19,0,0,0,0,0),(23,7,-5,13,-18,4),(27,7,-1,0,3,12),
 (31,4,-6,-7,4,2),(34,3,-11,-9,-4,-8),(37,1,-16,-5,-21,-9),
 (41,0,-20,-6,-36,-4),(44,0,-16,-4,-27,-2),(47,5,-13,-1,-6,0),
 (49,13,-17,-6,1,-12),(51,27,-31,-15,2,-3),(52,19,-19,-7,3,0),(54,8,-3,5,5,0),(57,1,7,7,13,-3),
 (61,2,9,-1,9,-5),(65,1,7,1,16,0),(68,-3,-2,-3,8,-6),
 (70,-3,-5,-5,8,0),(73,1,-3,4,8,0),(76,6,3,5,21,-12),
 (78,6,4,1,16,-17),(81,5,1,-3,6,5),(84,4,0,-7,-1,10),(87,2,0,7,6,4),(92,0,0,0,0,0),(96,0,0,0,0,0)])
reach(explain,105,'R',[
 (105,0,0,0,0,0),(109,0,0,0,0,0),(113,-2,-14,-4,-12,-4),
 (116,-3,-32,-8,-21,-6),(119,2,-31,-3,-25,1),(122,7,-20,12,-15,2),
 (125,5,-6,7,-6,4),(128,0,1,-4,-2,9),(130,-1,2,3,6,3),(132,-4,3,4,5,0),
 (135,-4,4,9,10,10),(137,-3,2,3,4,16),(139,-3,0,4,4,4),(141,-3,-6,4,3,0),
 (151,-3,-7,6,1,0),(156,-3,-7,6,2,0),(159,-4,-7,10,1,-3),
 (162,-4,-9,10,0,-10),(165,-4,-8,4,-9,-5),(169,-2,-9,-2,-26,-1),
 (171,-1,-9,-5,-27,0),(175,1,-4,0,-9,0),(181,0,0,0,0,0),(189,0,0,0,0,0)])
wave['Fold']=smooth(81,'Fold',[(32,0),(36,.65),(38,.45),(41,0),(55,0),(60,.76),(62,.68),(65,0)])
explain['Reach']=smooth(84,'Reach',[(5,0),(11,.76),(14,1),(17,.89),(20,.21),(23,0),(29,0),(32,.13),(35,.31),(37,.57),(40,.17),(46,.25),(51,.21),(54,.31),(57,.84),(60,.55),(63,.55),(68,.56),(75,0)])
for side,sg in [('R',1),('L',-1)]:
    reach(bow,198,side,[(i,sg*x+(np.interp(i,[205,220,240,255,265],[0,2,3,2,0])*sg),y,sg*w,h+12*bow["Bow"][i-198],sg*t) for i,x,y,w,h,t in [
        (198,0,0,0,0,0),(205,-6,0,-13,6,-2),(211,-4,0,-9,5,-2),
        (221,-2,-3,-4,-6,0),(228,-4,-4,-6,-11,2),(235,-2,-4,-2,-11,2),
        (247,-2,-4,-2,-11,2),(252,0,-2,-1,-2,11),(255,1,-1,0,1,14),(258,2,0,5,0,2),(263,2,0,4,-3,0),(269,0,0,0,0,0),(278,0,0,0,0,0)]])
    if side=='L':
        # Lengthen on the descent and recovery, keeping the deepest pose fixed.
        f=np.arange(81)+198
        correction=np.interp(f,[198,207,211,221,225,230,235,248,253,256,261,266,273,278],[0,0,2,4,2,1,0,0,4,7,5,3,0,0])
        bow['DepthL']=np.maximum(0,bow['DepthL']-correction/103)
    reach(shift,287,side,[(i,x*.4,y*.18,x,y,0) for i,x,y in [
        (287,0,0),(296,0,0),(304,3 if sg>0 else 5,-7),(311,-4,-7),
        (319,-7,-9),(324,-9 if sg>0 else -4,-18 if sg>0 else -14),(329,-5,-5),(335,-2,-2),
        (343,-4,-1),(351,0,0),(359,4,-2),(365,7 if sg>0 else 2,-2),
        (370,5 if sg>0 else 0,-1),(378,-1,0),(385,0,0),(389,0,0)]])
# At sampled poses keep just one hand silhouette. Start the change with
# shortened fingers and open them progressively while turning the wrist.
explain['Offer'][:15]=0
explain['Offer'][15:19]=[.75,.80,.88,.96]
explain['Offer'][54:59]=[.97,.93,.86,.80,.75]
explain['Offer'][59:]=0
explain['WristR'][54:61]-=[1,4,9,14,10,5,1]
wave['PalmR'][:36]=0
wave['PalmR'][36:39]=[.75,.84,.95]
wave['PalmR'][59:63]=[.96,.88,.80,.75]
wave['PalmR'][63:]=0
wave['WristR'][60:65]-=[0,1,2,2,1]
# One fully visible hand per 30 fps sample, with a finger-closing drawing.
wave['PalmR'][35:39]=[.25,.25,.75,.94]
wave['PalmR'][59:65]=[.94,.86,.79,.75,.25,0]
wave['Fold'][35:39]=[.6,.58,.46,.22]
wave['Fold'][59:64]=[.35,.46,.53,.65,.74]
explain['WristR'][10:18]-=[2,4,7,10,12,9,5,2]
explain['Offer'][15:19]=[.25,.66,.78,.95]
explain['Offer'][57:60]=[.71,.61,.25]
explain['Front']=np.zeros(85)
explain['Front'][24:27]=1
explain['Fan'][22:34]=[.42,.66,.85,1,.98,.92,.83,.68,.5,.32,.16,.05]
explain['Front'][27:29]=.5
explain['Front'][29:32]=.75
explain['Front'][32:34]=.25
explain['Uncurl']=smooth(84,'Uncurl',[(29,0),(30,.05),(31,.65),(33,0)])
explain['WristR'][30:34]+=[1,-7,1,0]
shift['SleeveProfile']=smooth(102,'SleeveProfile',[(3,-.42),(6,-.11),(9,.13),(12,0),(15,-.20),(17,.33),(20,.17),(23,.42),(25,.04),(28,0),(31,-.17),(34,.72),(37,.81),(40,-.32),(42,.16),(45,0),(48,-.13),(50,-.11),(53,-.44),(56,-.04),(59,-.14),(62,0),(65,-.31),(68,-.13),(71,-.29),(74,-.22),(77,.30),(80,.18),(82,.16),(85,-.30),(88,.25),(91,-.95),(94,-.92),(97,-.64),(99,-.50)])
shift['ShoulderFit']=smooth(102,'ShoulderFit',[(3,.56),(6,.46),(9,.80),(12,.73),(15,.69),(17,1),(20,.76),(23,.79),(26,0),(28,0),(31,-.46),(34,-.55),(37,-.97),(40,-.8),(42,-.5),(45,-.68),(48,-.43),(50,.05),(53,-.44),(59,-.69),(64,-.15),(68,-.23),(72,.23),(76,.25),(81,.15),(84,-.12),(88,-.61),(91,-.64),(96,.1),(99,.19)])
wave['ClothTurn']=smooth(81,'ClothTurn',[(27,0),(29,-.19),(30,-.44),(31,-1),(32,-1),(33,-.28),(34,0),(35,0)])
explain['ClothTurn']=smooth(84,'ClothTurn',[(21,0),(24,.46),(25,.5),(26,.47),(29,.13),(31,0)])
shift['TuckLine']=smooth(102,'TuckLine',[(16,0),(23,.53),(28,.90),(34,.42),(40,0)])
shift['SleeveTuck']=smooth(102,'SleeveTuck',[(3,.25),(6,.05),(9,0),(12,.5),(15,.76),(17,.49),(20,.78),(23,1),(25,.48),(28,1),(31,.28),(37,0),(40,.56),(42,.45),(45,0),(48,.14),(53,.37),(58,.35),(62,.5),(65,.73),(68,.49),(73,0),(77,0),(80,.25),(83,0),(90,.19),(94,.52),(98,.48),(100,.32)])
explain['WristR'][14:21]+=[0,-1,-3,-5,-3,-1,0]
explain['WristR'][52:61]-=[0,1,2,4,6,8,5,2,0]
explain['RoundCuff']=smooth(84,'RoundCuff',[(21,0),(24,.87),(25,.86),(27,.91),(30,.67),(33,0)])
wave['TurnCrease']=smooth(81,'TurnCrease',[(27,0),(30,.62),(31,.93),(32,.97),(33,.78),(34,.30),(35,0)])
wave['WaveFold']=smooth(81,'WaveFold',[(31,0),(35,.82),(36,1),(38,.55),(41,0)])
# The tucked shirt stays curved as the torso starts to rise.
bow['WaistBend']=smooth(80,'WaistBend',[(10,0),(17,.23),(24,.62),(34,1),(47,1),(53,.94),(59,.83),(61,.76),(63,.51),(66,.04),(70,0)])
bow['CuffEase']=smooth(80,'CuffEase',[(3,0),(6,.33),(10,.47),(16,.17),(18,.50),(20,.12),(22,.43),(24,.34),(27,.75),(30,.76),(32,.83),(35,-.43),(37,-.14),(42,-.33),(47,-.11),(50,-.26),(52,1),(55,.02),(58,.02),(60,.29),(63,-1),(65,-.29),(69,0),(72,.66),(77,.02)])
wave['BentFold']=smooth(81,'BentFold',[(16,0),(20,.4),(21,.51),(24,1),(27,.76),(28,.65),(29,.45),(30,.54),(31,.32),(32,.29),(33,.16),(34,.16),(35,0)])
# Correct wrist position in screen space with the elbow as pivot.
f=np.arange(81)+198
dx=np.interp(f,[198,204,207,211,216,221,225,230,235,245,249,254,258,261,265,270,278],[0,2,-1,-4,-3,-1,2,0,-3,-3,-1,3,-1,-3,-1,0,0])
dy=np.interp(f,[198,204,207,211,219,225,232,245,250,254,258,263,268,278],[0,1,-2,-1,-3,-1,1,1,0,-1,-4,-4,0,0])
# Raise the elbow while keeping the hand goal in image space.
lift=np.interp(f,[198,207,215,221,228,235,248,254,260,264,269,278],[0,0,2.6,2.6,1,0,0,2,3.5,3,0,0])
lift=np.minimum(lift,(1-bow['UpperL'])*49.2)
bow['UpperL']+=lift/49.2
dy+=lift
q=(25+130j)*np.exp(1j*np.deg2rad(bow['ArmL']+bow['ElbowL']))*(1-.78*bow['DepthL'])
target=q+dx+1j*dy
turnBy=np.rad2deg(np.angle(target/q))
bow['ElbowL']+=turnBy
bow['WristL']-=turnBy
bow['DepthL']=np.clip((1-abs(target)/np.hypot(25,130))/.78,0,1)
bow['DepthL'][[0,-1]]=0
# Rotate the upper arm and solve back to the old wrist, keeping the hand direction.
def align_bow():
    a=bow['ArmL']
    b=bow['ElbowL']
    upper=(19+123j)*(1-.4*bow['UpperL'])*np.exp(1j*np.deg2rad(a))
    lower=(25+130j)*(1-.78*bow['DepthL'])*np.exp(1j*np.deg2rad(a+b))
    offset=smooth(80,'ArmL',[(3,0),(7,-3.5),(12,-5.4),(16,-5.1),(21,-2.1),(26,-2.8),(31,-3.9),(35,-2.3),(41,-1.6),(47,-2.8),(52,-5.3),(55,-2.2),(57,1.4),(60,5.3),(64,2.9),(67,1.8),(71,.6),(76,.4)])
    da=np.arcsin(np.clip(-offset/abs(upper),-.1,.1))
    newlower=lower+upper*(1-np.exp(1j*da))
    turn=np.rad2deg(np.angle(newlower/lower))
    a+=np.rad2deg(da)
    b+=turn-np.rad2deg(da)
    bow['WristL']-=turn
    bow['DepthL']=np.clip((1-abs(newlower)/np.hypot(25,130))/.78,0,1)
    bow['DepthL'][[0,-1]]=0
align_bow()
# Lift the far elbow behind the palm without rotating the hand.
for j,lift_px in enumerate([.8,2.1,2.6,2.8,2.7,1.8,.6],22):
    a=explain['ArmR'][j]
    ab=a+explain['ElbowR'][j]
    up=(-19+123j)*(1-.40*explain['UpperR'][j])*np.exp(1j*np.deg2rad(a))
    low=(-25+130j)*(1-.78*explain['DepthR'][j])*np.exp(1j*np.deg2rad(ab))
    delta=complex(-.24,-1)*lift_px
    da=np.rad2deg(np.angle((up+delta)/up))
    db=np.rad2deg(np.angle((low-delta)/low))
    explain['ArmR'][j]+=da
    explain['UpperR'][j]=(1-abs(up+delta)/np.hypot(19,123))/.40
    explain['ElbowR'][j]+=db-da
    explain['DepthR'][j]=(1-abs(low-delta)/np.hypot(25,130))/.78
    explain['WristR'][j]-=db
# Bend the left sleeve around the crease while keeping the wrist fixed.
for i,dx,dy in [(33,.45,0),(34,1.3,0),(35,2.4,-2),(36,3.7,-5.6),(37,2.1,-6.2),
                (38,-4.1,-14.9),(39,-8.1,-21.5),(40,-5.5,-14.1),(41,-2,-3.7),
                (42,0,3.0),(43,0,2.5),(44,0,1),(45,0,.2),(58,.3,.6),(59,1,2.3),(60,2,4.4),(61,2.5,5.8),(62,2,4.5),(63,1,2.3),(64,.3,.6)]:
    j=i-15
    a=wave['ArmR'][j]
    b=wave['ElbowR'][j]
    upper=(-19+123j)*(1-.4*wave['UpperR'][j])*np.exp(1j*np.deg2rad(a))
    lower=(-25+130j)*(1-.78*wave['DepthR'][j])*np.exp(1j*np.deg2rad(a+b))
    delta=complex(dx,dy)
    da=np.rad2deg(np.angle((upper+delta)/upper))
    db=np.rad2deg(np.angle((lower-delta)/lower))
    wave['ArmR'][j]+=da
    wave['ElbowR'][j]+=db-da
    wave['WristR'][j]-=db
    wave['UpperR'][j]=(1-abs((upper+delta)/(-19+123j)))/.4
    wave['DepthR'][j]=(1-abs((lower-delta)/(-25+130j)))/.78
    assert 0<=wave['UpperR'][j]<=1 and 0<=wave['DepthR'][j]<=1
# In speech only, shorten the projected forearms and bring the cuffs inward.
for side,sg in [('R',1),('L',-1)]:
    mouth['Depth'+side]=smooth(62,'Depth'+side,[(11,.142),(37,.142),(47,.12)])
    mouth['Elbow'+side]=smooth(62,'Elbow'+side,[(11,-1.1*sg),(37,-1.1*sg),(47,-.9*sg)])
    mouth['Wrist'+side]=-mouth['Elbow'+side]
seq=[('Wave','あいさつ',15,wave),('Offer','説明',105,explain),('Thanks','お礼',198,bow),
     ('Balance','左右の重心移動',287,shift),('Look','顔の左右往復',398,turn),('Speak','口の開閉',504,mouth)]
for _,_,start,curves in seq[:-1]:
    n=len(next(iter(curves.values())))-1
    curves['Separate']=smooth(n,'Separate',[(5,1),(n-5,1)])
# Projection magnitudes retain the fitted axes. Positive means toward the viewer.
# Pitch at the wrist corrects the orientation already drawn into each hand tile.
def volume(tr,side,direction,poses):
    n=len(tr['Arm'+side])-1
    for key in ['Depth','Upper']:
        name=key+side
        tr[name]=np.abs(tr.get(name,np.zeros(n+1))) * (direction if key=='Upper' else 1)
    up=tr['Upper'+side]
    fore=tr['Depth'+side]
    z1=np.sign(up)*np.sqrt(np.maximum(0,1-(1-.4*np.abs(up))**2))
    z2=np.sign(fore)*np.sqrt(np.maximum(0,1-(1-.78*np.abs(fore))**2))
    for j,key in enumerate(['ArmTwist','ForeTwist','HandPitch','HandRoll','CuffOpen','Grip']):
        v=smooth(n,'HandPitch'+side,[(p[0],p[j+1]) for p in poses])
        if key=='Grip':
            for digit,factor in zip(['Thumb','Index','Middle','Ring','Little'],[.38,.32,.53,.76,1]):
                tr[digit+'Curl'+side]=np.clip(v*factor,0,1)
        else:tr[key+side]=v
    tr['HandDepth'+side]=np.clip((125*z1+138*z2)/263,-1,1)
volume(explain,'R',1,[(5,0,0,0,0,0,0),(13,.12,.13,.09,.21,.14,.17),
    (20,.26,.24,.19,.28,.26,.26),(25,.21,.12,.11,.16,.18,.09),
    (30,.19,.12,.07,.13,.58,.24),(34,.12,-.13,.2,-.14,.43,.05),(36,.11,-.16,.32,-.16,.42,.05),(40,.09,-.18,.15,-.18,.42,.04),
    (44,.08,-.22,.1,-.24,.41,.04),(50,.1,-.19,.1,.02,.4,.08),(54,.1,-.16,.06,.18,.38,.1),
    (65,.15,.13,.11,.2,.17,.22),(75,0,0,0,0,0,0)])
volume(wave,'R',1,[(4,0,0,0,0,0,0),(16,.17,-.2,-.09,.12,.1,.12),
    (25,.25,-.28,-.1,.09,.23,.16),(32,.24,-.15,.08,.03,.49,.06),
    (39,-.2,.24,.13,.16,.17,.04),(46,.14,-.29,-.09,-.14,.11,.16),
    (53,-.16,.23,.08,.18,.17,.02),(61,.21,-.21,.06,-.07,.19,.09),
    (69,.09,.12,-.06,.07,.05,.12),(76,0,0,0,0,0,0)])
for side,sg in [('R',1),('L',-1)]:
    volume(bow,side,-1,[(5,0,0,0,0,0,0),(18,.09,.12,.05,.09,.12,.06),
        (27,.16,.16,.04,.12,.22,.09),(39,.18,.12,.08,.17,.16,.11),
        (54,.12,.1,.05,.11,.11,.08),(70,0,0,0,0,0,0)])
    volume(shift,side,sg,[(5,0,0,0,0,0,0),(25,.12,.06,.04,.06,.04,.07),
        (37,.17,.09,-.06,.11,.06,.09),(50,0,0,0,0,0,0),
        (70,-.14,-.08,.06,-.09,.05,.07),(94,0,0,0,0,0,0)])
# Adjust the local angle about the fixed wrist as the palm opens.
explain['WristR']+=smooth(84,'WristR',[(21,0),(25,.2),(28,0),(32,0),(36,-5),(40,0)])
wave['SleeveRoll']=smooth(81,'SleeveRoll',[(31,0),(32,.08),(33,.46),(34,.65),(35,.86),(36,.44),(38,0)])
# Use the original uncut hands at zero; only the articulated version moves.
for tr in (wave,explain,bow,shift):
    for side in 'RL':
        if 'LittleCurl'+side in tr:
            # Keep the same hand across zero crossings inside a gesture.
            active=np.flatnonzero(tr['LittleCurl'+side]>0)
            split=np.zeros_like(tr['LittleCurl'+side])
            if len(active):split[active[0]:active[-1]+1]=1
            tr['SeparateFingers'+side]=split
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
        assert len(a)==n+1 and a.min()>=lo-1e-5 and a.max()<=hi+1e-5,(k,lo,hi,a.min(),a.max(),a[22:29])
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
write(name+'.vtube.json',dict(Version=1,Name='瀬尾凪 フェーズ3 v1 原画PSD 肘・袖口・両手調整版',ModelID=uid('model'),
    FileReferences=dict(Icon='',Model=name+'.model3.json',IdleAnimation='Breathing.motion3.json',IdleAnimationWhenTrackingLost='Breathing.motion3.json'),
    SavedModelPosition=dict(Position=dict(x=0,y=0,z=0),Rotation=dict(x=0,y=0,z=0,w=1),Scale=dict(x=.8,y=.8,z=1)),
    ModelPositionMovement=dict(Use=False,X=0,Y=0,Z=0,SmoothingX=6,SmoothingY=6,SmoothingZ=6),
    ParameterSettings=links,ModelFolder='<VTS_MODEL_BASE_PATH_PLACEHOLDER>',Hotkeys=keys,
    HotkeySettings=dict(UseKeyboardHotkeys=True,SendOnScreenHotkeysToPC=True,OnScreenHotkeyAlpha=75,UseOnScreenHotkeys=True)))
shutil.copyfile(out.parents[2]/'LICENSE.md',run/'LICENSE.md')
(run/'CREDIT.txt').write_text('瀬尾凪 ／ こまいろ日和・校内くらし試作部 ／ CC BY 4.0\nhttps://creativecommons.org/licenses/by/4.0/\nフェーズ3 v1　原画PSD 肘・袖口・両手調整版・開発版\n',encoding='utf8')
with zipfile.ZipFile(out/(name+'-VTS.zip'),'w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(run.rglob('*')):
        if f.is_file():z.write(f,name+'/'+f.relative_to(run).as_posix())
