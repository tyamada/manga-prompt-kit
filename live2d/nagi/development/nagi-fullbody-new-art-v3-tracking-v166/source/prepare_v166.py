"""Ease the existing screen-right uniform deformation at Explain exposure boundaries."""
import argparse
from pathlib import Path
import sys

DEV = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(DEV/"nagi-fullbody-new-art-v3-tracking-v151/source"))
from prepare_v151 import copy_inputs, write_json

WEIGHT = {73:.92,74:.73,75:.49,76:.26,77:.09,
          125:.09,126:.26,127:.49,128:.73,129:.92}


def replace_once(text,source,target):
    if text.count(source)!=1:
        raise ValueError("Unexpected TrackingModel source at: "+source[:90])
    return text.replace(source,target,1)


def main(base,work,output):
    work.mkdir(parents=True,exist_ok=True)
    copy_inputs(base,work)
    # Also restore original exposure textures when regenerating in a work
    # directory already used for this revision.
    for pose in WEIGHT:
        name = f"ExplainJoined47_{pose:03}.png"
        (work/name).write_bytes((base/name).read_bytes())

    java = work/"TrackingModel.java"
    source = (base/"TrackingModel.java").read_text(encoding="utf-8")
    source = source.replace("tracking-v165","tracking-v166").replace("追従 v165","追従 v166")
    cases = "\n".join(f"            case {pose} -> {value}f;" for pose,value in WEIGHT.items())
    helper = (
        '    static float explainRightShoulderRest(String name,int pose){\n'
        '        if(!name.startsWith("ExplainJoined47_"))return 0f;\n'
        '        return switch(pose){\n'+cases+'\n'
        '            default -> 0f;\n'
        '        };\n'
        '    }\n\n'
        '    static void settleExplainRightShoulder(float[] xy,float[] neutral,int i,\n'
        '                                           double[] uniform,float amount){\n'
        '        float x=neutral[i]*.9375f+20, y=neutral[i+1]*.9375f;\n'
        '        float outerR=fade((x-363)/40)*(1-fade((x-413)/34));\n'
        '        float height=fade((y-211)/21)*(1-fade((y-257)/54));\n'
        '        xy[i]-=amount*height*outerR*(float)uniform[17]/.9375f;\n'
        '    }\n\n'
    )
    source = replace_once(source,'    void setLocalJawKeys(',helper+'    void setLocalJawKeys(')
    source = replace_once(source,'float[] base,int drawOrder){','float[] base,int drawOrder,float rightShoulderRest){')
    source = replace_once(source,'                uniformFit(points,i,uniformKeys.get(angle));',
                          '                uniformFit(points,i,uniformKeys.get(angle));\n'
                          '                if(rightShoulderRest>0f)\n'
                          '                    settleExplainRightShoulder(points,base,i,uniformKeys.get(angle),rightShoulderRest);')
    source = replace_once(source,'                setLocalJawKeys(mesh,selector,jaw,values,points,entry.order);',
                          '                setLocalJawKeys(mesh,selector,jaw,values,points,entry.order,\n'
                          '                                explainRightShoulderRest(entry.name,entry.ids.first()));')
    java.write_text(source,encoding="utf-8",newline="\n")
    preview = output/"preview"
    preview.mkdir(parents=True,exist_ok=True)
    write_json(preview/"edits.json",{"method":"taper_existing_right_uniform_deformation",
                                   "idle_shoulder_weights_by_pose":WEIGHT,"texture_edits":False})


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base","work","output"):
        parser.add_argument(name,type=Path)
    main(**vars(parser.parse_args()))
