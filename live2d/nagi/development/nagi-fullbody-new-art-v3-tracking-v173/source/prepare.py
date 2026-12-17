from pathlib import Path
import sys
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
p=work/'TrackingModel.java'
s=p.read_text(encoding='utf8').replace('tracking-v172','tracking-v173').replace('追従 v172','追従 v173')
anchor='    void body(BuildNagi.Key selector'
assert s.count(anchor)==1
s=s.replace(anchor,"""    // Video coordinates in the 640 x 960 Core render. Each cel has one pose.
    static void bowEase(float[] xy,int id){
        int f=id<148?id-125:id-116;
        float shoulder=switch(f){
            case 5 -> -6f; case 6 -> -4f; case 7 -> -2f;
            case 49 -> 1.5f; case 50 -> 4.5f; case 51 -> -1.5f;
            default -> 0;
        };
        // Outward and vertical wrist displacement in pixels, tapered into forearms.
        float[] hand=switch(f){
            case 6 -> new float[]{.45f,-.45f};
            case 7 -> new float[]{.85f,-1.3f};
            case 8 -> new float[]{1.25f,-2.3f};
            case 9 -> new float[]{1.4f,-3.35f};
            case 10 -> new float[]{.55f,-1.7f};
            case 61 -> new float[]{.25f,0};
            case 62 -> new float[]{.65f,0};
            case 63 -> new float[]{1.1f,-.25f};
            case 64 -> new float[]{2.2f,-.65f};
            case 65 -> new float[]{1.25f,-2.35f};
            case 66 -> new float[]{1.35f,-1.65f};
            case 67 -> new float[]{.65f,-.55f};
            case 68 -> new float[]{.2f,0};
            default -> null;
        };
        if(shoulder==0 && hand==null)return;
        for(int i=0;i<xy.length;i+=2){
            float x=xy[i]*.9375f+20, y=xy[i+1]*.9375f;
            float w=fade((x-350)/41)*fade((y-186)/50)*(1-fade((y-309)/75));
            xy[i]+=shoulder*w/.9375f;
            if(hand!=null){
                float outer=fade((Math.abs(x-320)-33)/28);
                float arm=outer*fade((y-390)/73)*(1-fade((y-532)/31));
                xy[i]+=Math.signum(x-320)*arm*hand[0]/.9375f;
                xy[i+1]+=arm*hand[1]/.9375f;
            }
        }
    }

"""+anchor)
anchor='            int handId=(entry.name.startsWith'
assert s.count(anchor)==1
s=s.replace(anchor,'            if(entry.name.startsWith("BowJoined53_"))bowEase(points,entry.ids.first());\n'+anchor)
p.write_text(s,encoding='utf8',newline='\n')
