"""Evaluate the authored 61-node skeleton in three dimensions."""
from pathlib import Path
import csv
import math
import json
from functools import lru_cache

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
with (ROOT/'art/bone-tree.csv').open(encoding='utf-8-sig') as stream:
    PARENT = {row['bone_id']: row['parent_id'] for row in csv.DictReader(stream)}
ORIGIN_X = 210
CONTROL = 'ParamKurumiFullBody'
MOTIONS = (('explain',4.30), ('weight-shift',4.80), ('bow',3.78), ('wave',3.20))
NAMES = ('Thumb','Index','Middle','Ring','Little')
DIGITS = {'Thumb':('Base','Proximal','Distal')}
FINGER_CONTROLS = {
    (side,finger): f'ParamKurumi{finger}Curl{side}'
    for side in 'RL' for finger in NAMES
}
FINGER_CHAIN = {
    finger+joint+side: (side,finger)
    for side,finger in FINGER_CONTROLS
    for joint in DIGITS.get(finger,('Proximal','Middle','Distal'))
}
FINGERS = {
    'Thumb':[(83,932),(81,951),(77,973),(78,988)],
    'Index':[(61,938),(50,956),(39,977),(41,1018)],
    'Middle':[(63,948),(55,969),(52,992),(56,1026)],
    'Ring':[(69,947),(63,971),(60,989),(64,1009)],
    'Little':[(75,946),(70,962),(68,980),(71,996)],
}

def mirrored_finger(side,name):
    if side=='R':
        return FINGERS[name]
    return [(810-x,y+(3 if name=='Thumb' else 0)) for x,y in FINGERS[name]]

REST = {
    'Root':(410,1798,0),'Pelvis':(410,728,0),'SpineLower':(410,676,0),
    'Chest':(410,525,0),'Neck':(410,386,0),'Head':(410,354,0),
    'PonyBase':(495,87,-14),'PonyMid':(566,179,-18),'PonyTip':(565,314,-15),
    'RibbonKnot':(410,477,14),'RibbonTailR':(395,488,15),'RibbonTailL':(425,488,15),
    'ClavicleR':(384,438,0),'ClavicleL':(436,438,0),
    'UpperArmR':(274,455,0),'UpperArmL':(553,455,0),
    'ForearmR':(221,647,0),'ForearmL':(601,648,0),
    'PalmR':(100,887,0),'PalmL':(712,875,0),'WatchL':(713,860,6),
    'ThighR':(324,818,0),'ThighL':(495,818,0),
    'ShinR':(311,1231,23),'ShinL':(510,1231,23),
    'FootR':(280,1658,4),'FootL':(542,1658,4),
    'ToeR':(281,1751,25),'ToeL':(542,1751,25),
    'SkirtCarrierR':(306,732,0),'SkirtCarrierL':(514,732,0),
}
for side in 'RL':
    for finger in NAMES:
        names=DIGITS.get(finger,('Proximal','Middle','Distal'))
        for j,(name,point) in enumerate(zip(names,mirrored_finger(side,finger))):
            REST[finger+name+side]=(*point,{'Thumb':4,'Index':7,'Middle':4,'Ring':1,'Little':-3}[finger])
REST={name:np.array(REST[name],float) for name in PARENT}
assert len(REST)==61

def axis_rotation(axis,angle):
    axis=np.asarray(axis,dtype=float)
    axis/=np.linalg.norm(axis)
    x,y,z=axis
    cross=np.array(((0,-z,y),(z,0,-x),(-y,x,0)))
    r=math.radians(angle)
    return math.cos(r)*np.eye(3)+(1-math.cos(r))*np.outer(axis,axis)+math.sin(r)*cross

def euler(x=0,y=0,z=0):
    return axis_rotation((0,0,1),z)@axis_rotation((0,1,0),y)@axis_rotation((1,0,0),x)

def aim(source,target):
    a=source/np.linalg.norm(source)
    b=target/np.linalg.norm(target)
    normal=np.cross(a,b)
    sine=np.linalg.norm(normal)
    if sine<1e-8:
        return np.eye(3)
    return axis_rotation(normal,math.degrees(math.atan2(sine,a@b)))

def interpolate(t,keys):
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if t<=b:
            u=np.clip((t-a)/(b-a),0,1)
            u=u*u*(3-2*u)
            return np.array(p)+(np.array(q)-p)*u
    return np.array(keys[-1][1])

@lru_cache(maxsize=1)
def calibration_data():
    return json.loads((ROOT/'art/view-calibration.json').read_text())


@lru_cache(maxsize=1)
def bow_arm_guides():
    return json.loads((ROOT/'art/bow-arm-fit.json').read_text())


def pose(motion,t,*,calibrated=True,adjustments=None,mirror_bow=True,finger_controls=None,
         arm_fit=None):
    if adjustments is None and calibrated:
        data=calibration_data()[motion]
        adjustments=dict(zip(data['channels'],interpolate(t,data['keys'])))
    adjustments=adjustments or {}

    local={}
    shift=np.zeros(3)
    wave_spread=0
    bow_hands=0
    if motion=='explain':
        u,v,turn=interpolate(t,[(0,(0,0,0)),(.23,(0,0,0)),(.9,(.57,.36,.12)),
            (1.38,(.94,.91,.24)),(1.85,(1,1,1)),(2.53,(.96,.98,1)),
            (3.05,(.75,.64,.52)),(3.55,(.32,.24,.12)),(4.06,(0,0,0)),(4.3,(0,0,0))])
        shift[:]=(-8*u,5*u,5*u)
        local.update(Chest=euler(-3*u,-5*u,2*u),Neck=euler(0,0,-2*u),Head=euler(3*u,-8*u,-2*u),
                     ClavicleR=euler(0,0,3*u), UpperArmR=euler(15*u,0,7*u),
                     ForearmR=euler(30*v,-6*turn,64*v),
                     PalmR=axis_rotation(REST['PalmR']-REST['ForearmR'],21*turn)@euler(1*u,0,-7*v),
                     UpperArmL=euler(3*u,0,-3*u),ForearmL=euler(4*u,0,5*u))
        digits={'R':(5*turn,-5*turn),'L':(3*u,1*u)}
    elif motion=='weight-shift':
        w=float(interpolate(t,[(0,0),(.30,0),(1.30,-1),(2.34,0),(3.36,1),(4.48,0),(4.8,0)]))
        shift[:]=(45*w,15*abs(w),-4*abs(w))
        local.update(Pelvis=euler(0,-4*w,-4*w),SpineLower=euler(0,2*w,3*w),
                     Chest=euler(-3*abs(w),2*w,4*w),Neck=euler(0,0,-2*w),Head=euler(0,6*w,-2*w),
                     UpperArmR=euler(4*abs(w),0,4*w), UpperArmL=euler(4*abs(w),0,4*w),
                     ForearmR=euler(5*abs(w),0,-2*w),ForearmL=euler(5*abs(w),0,-2*w))
        digits={s:(3*abs(w),0) for s in 'RL'}
    elif motion=='wave':
        lift=float(interpolate(t,[(0,0),(.13,0),(.84,1),(2.24,1),(3.02,0),(3.20,0)]))
        oscillation=float(interpolate(t,[(0,0),(.84,0),(1.08,-1),(1.38,1),
            (1.68,-1),(1.98,1),(2.24,0),(3.20,0)]))
        wave_spread=lift*lift*(3-2*lift)
        upper_reach=lift**2
        elbow_fold=lift*(1.45-.45*lift)
        mid_lift=math.sin(math.pi*lift)**2
        depth=24*mid_lift
        local.update(Chest=euler(0,-2*lift,1.5*lift),
                     Neck=euler(0,0,-1.5*lift),Head=euler(0,0,-1.5*lift),
                     ClavicleR=euler(0,0,3*lift),
                     UpperArmR=euler(8*lift+depth,0,26*upper_reach-22*mid_lift),
                     ForearmR=euler(5*lift,0,114*elbow_fold+4*oscillation),
                     PalmR=euler(-6*lift,0,3*lift+15*oscillation))
        digits={'R':(-3*lift,0),'L':(0,0)}
    elif motion=='bow':
        u=float(interpolate(t,[(0,0),(.25,0),(1.48,1),(2.11,1),(3.48,0),(3.78,0)]))
        bow_hands=float(interpolate(t,[(0,0),(.39,0),(.82,.29),(1.30,.86),
            (1.50,1),(2.11,1),(2.70,.56),(3.18,.12),(3.48,0),(3.78,0)]))
        shift[:]=(0,22*u,-21*u)
        local.update(Pelvis=euler(-8*u),SpineLower=euler(-13*u),Chest=euler(-18*u),
                     Neck=euler(-10*u),Head=euler(2*u),PonyBase=euler(16*u),PonyMid=euler(7*u),
                     UpperArmR=euler(19*u+8*bow_hands,0,-3*u-13*bow_hands),
                     UpperArmL=euler(19*u+8*bow_hands,0,3*u+13*bow_hands),
                     ForearmR=euler(14*u+12*bow_hands,0,-5*u-16*bow_hands),
                     ForearmL=euler(14*u+12*bow_hands,0,5*u+16*bow_hands),
                     PalmR=euler(-5*bow_hands,4*bow_hands,5*bow_hands),
                     PalmL=euler(-5*bow_hands,-4*bow_hands,-5*bow_hands),
                     RibbonKnot=euler(13*u),SkirtCarrierR=euler(5*u),SkirtCarrierL=euler(5*u))
        digits={s:(6*u-3*bow_hands,0) for s in 'RL'}
    else:
        raise ValueError(motion)
    for side,(bend,fan) in digits.items():
        sign=1 if side=='R' else -1
        for i,finger in enumerate(NAMES):
            for j,part in enumerate(DIGITS.get(finger,('Proximal','Middle','Distal'))):
                bone=finger+part+side
                swivel=sign*fan*(i-2)*.55 if j==0 else 0
                if side=='R' and wave_spread:
                    spread=(-54,26,13,-2,-17)[i]
                    swivel+=wave_spread*spread*(1,.12,0)[j]
                local[bone]=euler(bend*(1+.12*i)*(1 if j==0 else .6),0,swivel)
                if bow_hands:
                    points=np.asarray(mirrored_finger(side,finger),float)
                    direction=points[1]-points[0]
                    axis=(-direction[1],direction[0],0)
                    relaxed_curl=(3,3.5,4.5,6,8)[i]*(1,.72,.42)[j]
                    bring_together=sign*(2-i)*1.6 if j==0 else 0
                    local[bone]=local[bone]@axis_rotation(axis,relaxed_curl*bow_hands)@euler(
                        z=bring_together*bow_hands)

    for channel,value in adjustments.items():
        bone,axis=channel.split('.')
        if bone=='offset':
            shift[{'x':0,'y':1,'z':2}[axis]]+=value
        else:
            delta=euler(**{axis:value})
            local[bone]=local.get(bone,np.eye(3))@delta
            if mirror_bow and motion=='bow' and bone in ('UpperArmR','ForearmR'):
                opposite=bone[:-1]+'L'
                local[opposite]=local.get(opposite,np.eye(3))@delta
    if motion=='bow':
        if arm_fit is None:
            guide=bow_arm_guides()
            arm_fit=dict(zip(guide['channels'],interpolate(t,guide['keys'])))
        for channel,value in arm_fit.items():
            segment,axis=channel.split('.')
            if segment.startswith('Digits'):
                side=segment[-1]
                for finger in NAMES:
                    for j,joint in enumerate(DIGITS.get(finger,('Proximal','Middle','Distal'))):
                        node=finger+joint+side
                        local[node]=local[node]@euler(**{axis:value*(1,.65,.33)[j]})
            else:
                local[segment]=local[segment]@euler(**{axis:value})
    for (side,finger),amount in (finger_controls or {}).items():
        points=np.asarray(mirrored_finger(side,finger),float)
        direction=points[1]-points[0]
        axis=(-direction[1],direction[0],0)
        flex=(11,20,16) if finger!='Thumb' else (14,17,13)
        extend=(7,13,10)
        for j,joint in enumerate(DIGITS.get(finger,('Proximal','Middle','Distal'))):
            node=finger+joint+side
            pitch=(flex if amount>0 else extend)[j]*amount
            # An extended digit also straightens the drawn arc in the palm plane.
            relax=(1 if side=='R' else -1)*(4,7,9)[j]*min(amount,0)
            local[node]=local[node]@axis_rotation(axis,pitch)@euler(z=relax)
    xyz={}
    basis={}
    for node,parent in PARENT.items():
        if not parent:
            xyz[node],basis[node]=REST[node],np.eye(3)
            continue
        xyz[node]=xyz[parent]+basis[parent]@(REST[node]-REST[parent])
        basis[node]=basis[parent]@local.get(node,np.eye(3))
        if node=='Pelvis':
            xyz[node]+=shift
        if node.startswith('Thigh'):
            side=node[-1]
            shin,foot='Shin'+side,'Foot'+side
            if np.linalg.norm(shift)>1e-8:
                hip,ankle=xyz[node],REST[foot]
                limb=ankle-hip
                distance=np.linalg.norm(limb)
                direction=limb/distance
                a=np.linalg.norm(REST[shin]-REST[node])
                b=np.linalg.norm(REST[foot]-REST[shin])
                assert abs(a-b)<distance<a+b,(motion,t,node,distance)
                rest_axis=REST[foot]-REST[node]
                rest_axis/=np.linalg.norm(rest_axis)
                pole=(REST[shin]-REST[node])
                pole-=rest_axis*(pole@rest_axis)
                pole-=direction*(pole@direction)
                pole/=np.linalg.norm(pole)
                along=(a*a+distance*distance-b*b)/(2*distance)
                knee=hip+along*direction+math.sqrt(max(0,a*a-along*along))*pole
                basis[node]=aim(REST[shin]-REST[node],knee-hip)
        if node.startswith('Shin'):
            ankle=REST['Foot'+node[-1]]
            basis[node]=aim(ankle-REST[node],ankle-xyz[node])
        if node.startswith(('Foot','Toe')):
            xyz[node]=REST[node]
            basis[node]=np.eye(3)
    return xyz,basis

def projection(xyz,basis):
    angles={}
    forms={}
    for node,parent in PARENT.items():
        linear=basis[node][:2,:2]
        angle=math.atan2(linear[1,0]-linear[0,1],linear[0,0]+linear[1,1])
        angles[node]=angle
        prev=angles[parent] if parent else 0
        inverse=euler(z=-math.degrees(prev))[:2,:2]
        center=inverse@(xyz[node][:2]-xyz[parent][:2]) if parent else xyz[node][:2]+[ORIGIN_X,0]
        residual=euler(z=-math.degrees(angle))[:2,:2]@linear
        relative=angle-prev
        if abs(relative)>math.pi:
            relative=math.atan2(math.sin(relative),math.cos(relative))
        forms[node]=[*center,math.degrees(relative),*residual.flatten()]
    return forms
