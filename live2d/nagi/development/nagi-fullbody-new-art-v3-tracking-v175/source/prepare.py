from pathlib import Path
import sys
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
p=work/'TrackingModel.java'
s=(base/p.name).read_text(encoding='utf8').replace('tracking-v174','tracking-v175').replace('追従 v174','追従 v175')
def insert(anchor,code):
    global s
    assert s.count(anchor)==1,anchor
    s=s.replace(anchor,code+anchor)
insert('    BuildNagi.Key handSettle;',"""
    BuildNagi.Key shiftHands;
    static void adjustShift(float[] xy,int id,float left,float down,float right,float drop){
        float edge=switch(id){
            case 187,254 -> 5.8f;
            case 188,253 -> 4.4f;
            case 189,252 -> 2.7f;
            case 190,251 -> 1.3f;
            case 191,250 -> .45f;
            default -> 0;
        };
        for(int i=0;i<xy.length;i+=2){
            float x=20+xy[i]*.9375f,y=xy[i+1]*.9375f;
            float mask=fade((Math.abs(x-320)-37)/35)*fade((y-183)/52)*(1-fade((y-298)/36));
            xy[i]-=Math.signum(x-320)*edge*mask/.9375f;
            float wrist=fade((y-388)/78)*(1-fade((y-534)/16));
            float l=wrist*fade((244-x)/26),r=wrist*fade((x-381)/23);
            xy[i]+=(left*l+right*r)/.9375f;
            xy[i+1]+=(down*l+drop*r)/.9375f;
        }
    }
    void holdShift(CArtMeshSource mesh,BuildNagi.Key pose,TreeMap<Float,Float> values,float[] points,int order){
        var forms=new ArrayList<BuildNagi.Form>();
        float[][] delta={{1.65f,2.1f,3.25f,1.1f},{0,0,1.9f,0},{-2.25f,-1.25f,4.15f,-1.35f}};
        for(int k=0;k<3;k++){
            var d=delta[k];
            var xy=points.clone();
            adjustShift(xy,0,d[0],d[1],d[2],d[3]);
            int j=0;
            for(float alpha:values.values())forms.add(new BuildNagi.Form(xy.clone(),order,alpha,BuildNagi.CANVAS,List.of(j++,k)));
        }
        BuildNagi.setKeys(mesh,List.of(pose,shiftHands),forms);
    }
""")
insert('        handSettle=','        shiftHands=withValues(BuildNagi.parameter(model,"ParamNagiShiftHands","重心移動・両手の開き",-1,1,0),-1,0,1);\n')
insert('            if(entry.name.startsWith("BowJoined53_"))bowEase',"""
            int sid=entry.ids.first();
            if(entry.ids.size()==1 && sid>=187 && sid<=254 && entry.name.startsWith("Body") && entry.y<646){
                // The two strips meet at canvas row 357. Overlap only the outermost row.
                for(int j=1;j<points.length;j+=2)
                    if(Math.abs(points[j]-357)<.01f)points[j]+=entry.y==357?-.65f:.65f;
                if(sid==210 && entry.y==357){
                    holdShift(mesh,new BuildNagi.Key(selector.parameter(),List.copyOf(values.keySet()),null),values,points,entry.order);
                    continue;
                }
                float[] d=switch(sid){
                    case 206 -> new float[]{.2f,.2f,.4f,.1f};
                    case 207 -> new float[]{.65f,.6f,1.2f,.3f};
                    case 208 -> new float[]{1.15f,1.15f,2.15f,.6f};
                    case 209 -> new float[]{1.5f,1.85f,2.95f,.85f};
                    case 211 -> new float[]{-1.45f,-.8f,3.85f,-.95f};
                    case 212 -> new float[]{-.65f,-.3f,3.15f,-.5f};
                    case 213 -> new float[]{-.2f,0,2.15f,-.15f};
                    case 214 -> new float[]{0,0,1.35f,0};
                    case 215 -> new float[]{0,0,.65f,0};
                    case 216 -> new float[]{0,0,.2f,0};
                    case 233,239 -> new float[]{0,0,.25f,0};
                    case 234,238 -> new float[]{0,0,.8f,0};
                    case 235 -> new float[]{0,0,1.55f,0};
                    case 236 -> new float[]{0,0,2.1f,0};
                    case 237 -> new float[]{0,0,1.85f,0};
                    default -> new float[4];
                };
                adjustShift(points,sid,d[0],d[1],d[2],d[3]);
            }
""")
insert('            BuildNagi.setKeys(arm,List.of(strength),new ArrayList<>(List.of(\n                new BuildNagi.Form(armXY.clone(),101,0f,BuildNagi.CANVAS,List.of(0)),\n                new BuildNagi.Form(armXY.clone(),101,1f,BuildNagi.CANVAS,List.of(1)))));\n        }\n        var progress=',"""
            if(frame==31 || frame==34){
                var opacity=new TreeMap<Float,Float>();opacity.put(0f,0f);opacity.put(1f,1f);
                holdShift(arm,strength,opacity,armXY,101);
                continue;
            }
""")
p.write_text(s,encoding='utf8')
