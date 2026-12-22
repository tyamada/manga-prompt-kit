"""Shoulder, elbow, wrist and knuckle anchors for the layered arm rig."""
import numpy as np

CONTROLS=("UpperArm","Forearm","Wrist","Fingers")


def screen(p):
    return np.array([p[0]+256,990-p[1]])


def guide_points(rest,side,pose):
    points=[screen(rest[joint+side]) for joint in ("shoulder","elbow","wrist")]
    knuckle=screen(rest["MiddleMCP"+side])
    if side=="R" and pose is not None:
        pin=pose.posed_fingers()["MiddleMCPR"][:2]
        knuckle=points[2]+np.linalg.solve(pose.hand,pin-pose.wrist)
    return [*points,knuckle]


def arm_anchors(rest,side,pose,mapping):
    guide=guide_points(rest,side,pose)
    groups=[unit+side for unit in ("Arm","Arm","Cuff","Hand")]
    result=[]
    for group,point in zip(groups,guide):
        p=mapping(group,point)
        if side=="R" and pose is not None:
            p=p+pose.delta(group,point)
        result.append(p)
    return result
