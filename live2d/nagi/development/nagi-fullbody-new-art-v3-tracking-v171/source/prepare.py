"""Retarget only the hand, cuff and distal forearm, preserving the existing artwork."""
from pathlib import Path
import sys
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(exist_ok=True,parents=True)
copy_inputs(base,work)
p=work/'TrackingModel.java'
s=p.read_text(encoding='utf8').replace('tracking-v170','tracking-v171').replace('追従 v170','追従 v171')
def edit(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
anchor='    void setLocalJawKeys('
edit(anchor,'''    BuildNagi.Key handSettle;

    // Deltas are measured in the 360 x 720 full-body panel. Both layers
    // must use the same displacement so the fingertip infill follows the hand.
    static void moveHand(float[] points,boolean local,float dx,float dy,float cuffY){
        if(dx==0 && dy==0)return;
        float sx=local?BuildNagi.WIDTH:1, sy=local?BuildNagi.HEIGHT:1;
        for(int i=0;i<points.length;i+=2){
            float x=(points[i]*sx+(local?BuildNagi.X0:0))*.703125f-12;
            float y=(points[i+1]*sy+(local?BuildNagi.Y0:0))*.703125f;
            // The lower edge of the sleeve is backed by loose hair on this same mesh.
            // Let fingers follow fully, then anchor the hair below the moving cuff.
            float hair=fade((x-105)/21)*fade((y-cuffY-5)/19);
            float w=(1-fade((x-127)/28))*fade((y-217)/25)*(1-fade((y-324)/16))*(1-hair);
            points[i]+=w*dx/(sx*.703125f);
            points[i+1]+=w*dy/(sy*.703125f);
        }
    }

    void bindHand(CArtMeshSource mesh,List<BuildNagi.Key> axes,ArrayList<BuildNagi.Form> forms,
                  int id,boolean local){
        if(id!=104){
            BuildNagi.setKeys(mesh,axes,forms);
            return;
        }
        // This held drawing is shared by F42..56. Give just F42..45 their own keys.
        var keys=new ArrayList<>(axes);
        keys.add(handSettle);
        var keyed=new ArrayList<BuildNagi.Form>();
        float[][] offsets={{0,0},{1.35f,.35f},{-1.15f,-.65f},{-1.55f,-.7f},{-.65f,-.3f}};
        for(int i=0;i<offsets.length;i++)for(var form:forms){
            var index=new ArrayList<>(form.keys());
            index.add(i);
            var xy=form.xy().clone();
            moveHand(xy,local,offsets[i][0],offsets[i][1],263);
            keyed.add(new BuildNagi.Form(xy,form.order(),form.opacity(),form.coord(),index));
        }
        BuildNagi.setKeys(mesh,keys,keyed);
    }

'''+anchor)
edit('int drawOrder,float rightShoulderRest){','int drawOrder,float rightShoulderRest,int handId){')
edit('BuildNagi.setKeys(mesh,List.of(pose,jaw),forms);','bindHand(mesh,List.of(pose,jaw),forms,handId,true);')
edit('explainRightShoulderRest(entry.name,entry.ids.first()));','explainRightShoulderRest(entry.name,entry.ids.first()),handId);')
anchor='            boolean root=parent.equals(BuildNagi.ROOT);'
edit(anchor,'''            int handId=(entry.name.startsWith("ExplainJoined47_") ||
                        entry.name.startsWith("ExplainFingerExtension157_"))?entry.ids.first():-1;
            // Each of these single-exposure meshes already has identical opaque
            // forms on both sides of its integer key. Keep both transition edges.
            if(handId>=84 && handId<=110 && entry.ids.size()==1 &&
               values.get(handId-.49f)==1f && values.get(handId+.49f)==1f)
                values.remove((float)handId);
            switch(handId){
                case 86 -> moveHand(points,false,-2f,.7f,292);
                case 87 -> moveHand(points,false,-3.8f,1.8f,285);
                case 88 -> moveHand(points,false,-5.4f,2.7f,279);
                case 89 -> moveHand(points,false,-5.5f,2.5f,270);
                case 90 -> moveHand(points,false,-4.9f,1.65f,261);
                case 91 -> moveHand(points,false,-3.6f,1.05f,255);
                case 92 -> moveHand(points,false,-2.35f,.45f,252);
                case 102 -> moveHand(points,false,.8f,.5f,253);
                case 103 -> moveHand(points,false,2f,1.35f,256);
            }
'''+anchor)
edit('BuildNagi.setKeys(mesh,List.of(new BuildNagi.Key(selector.parameter(),List.copyOf(values.keySet()),null)),forms);',
     'bindHand(mesh,List.of(new BuildNagi.Key(selector.parameter(),List.copyOf(values.keySet()),null)),forms,handId,!root);')
anchor='        body(poses,head,withValues(x,-16,-8,0,8,10,12,14,16));'
edit(anchor,'''        handSettle=withValues(BuildNagi.parameter(model,"ParamNagiExplainSettle","説明・手を差し出す位置",0,4,0),0,1,2,3,4);
'''+anchor)
p.write_text(s,encoding='utf8',newline='\n')
