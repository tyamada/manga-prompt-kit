"""Apply the v13 plate rig to the existing editable tracking build."""
import argparse
from pathlib import Path

PLATES = r"""
    static BuildNagi.Key hold(BuildNagi.Key parameter,List<Float> values){
        return new BuildNagi.Key(parameter.parameter(),values,null);
    }

    static int owner(float angle){
        return Math.max(0,Math.min(8,Math.round((angle+16)/4)));
    }

    static int tone(float angle,int owner){
        float rel=angle-(owner*4-16);
        return rel<=-1.5f && owner>0?-1:rel>=1.5f && owner<8?1:0;
    }

    static void platePoint(float[] xy,int i,double[] map){
        double x=(xy[i]*.9375+20)/200., y=xy[i+1]*.9375/200.;
        int tail=map.length-6;
        double dx=map[tail]+map[tail+2]*x+map[tail+4]*y;
        double dy=map[tail+1]+map[tail+3]*x+map[tail+5]*y;
        for(int p=2, c=tail-(tail-2)/2;p<c;p+=2){
            double ox=x-map[p],oy=y-map[p+1], rr=ox*ox+oy*oy;
            double radial=rr*Math.log(Math.max(rr,1e-10));
            int coefficient=c+p-2;
            dx+=map[coefficient]*radial;
            dy+=map[coefficient+1]*radial;
        }
        xy[i]+=dx/.9375; xy[i+1]+=dy/.9375;
    }

    void turnPlates(BuildNagi.Key yaw,BuildNagi.Key pose,CDeformerGuid parent) throws Exception {
        var maps=csv("turn-warps.csv");
        var warps=new ArrayList<CDeformerGuid>();
        for(int i=0;i<9;i++){
            final int index=i;
            var keys=new TreeMap<Float,double[]>();
            for(var map:maps)if((int)map[0]==index)keys.put((float)map[1],map);
            var geometry=new BuildNagi.Key(yaw.parameter(),List.copyOf(keys.keySet()),null);
            warps.add(warp("TurnGeometry"+index,parent,geometry,34,32,
                           (xy,j,k)->platePoint(xy,j,keys.get(k))));
        }
        var cuts=new TreeMap<Float,Float>();
        cuts.put(-30f,-16f);
        int previousOwner=owner(-16f),previousTone=tone(-16f,previousOwner);
        for(int half=-31;half<=32;half++){
            float state=half/2f;
            int nextOwner=owner(state),nextTone=tone(state,nextOwner);
            if(nextOwner!=previousOwner||nextTone!=previousTone){
                float cut=state-.25f;
                cuts.put(Math.nextDown(cut),(half-1)/2f);
                cuts.put(cut,state);
            }
            previousOwner=nextOwner;
            previousTone=nextTone;
        }
        cuts.put(30f,16f);
        float x=(207-20)/.9375f,y=39/.9375f,w=231/.9375f,h=202/.9375f;
        int rows=13,cols=14;
        for(String row:Files.readAllLines(Path.of("turn-plates.csv"))){
            var cells=row.split(",");
            String source=cells[0];
            int index=Integer.parseInt(cells[1]),side=Integer.parseInt(cells[2]);
            var meshCuts=new TreeMap<Float,Boolean>();
            boolean previous=false;
            boolean initial=true;
            for(var entry:cuts.entrySet()){
                float k=entry.getValue();
                int owner=owner(k);
                boolean visible=owner==index&&tone(k,owner)==side;
                if(initial||visible!=previous||entry.getKey()==30f){
                    var before=cuts.lowerKey(entry.getKey());
                    if(before!=null)meshCuts.put(before,previous);
                    meshCuts.put(entry.getKey(),visible);
                }
                previous=visible;
                initial=false;
            }
            var visibility=List.copyOf(meshCuts.values());
            for(String layer:List.of("Head","Fringe")){
                var mesh=mesh("Turn"+layer+source,"Turn"+layer+source,x,y,w,h,rows,cols,warps.get(index));
                var forms=new ArrayList<BuildNagi.Form>();
                var xy=BuildNagi.local(BuildNagi.points(x,y,w,h,rows,cols));
                for(int i=0;i<visibility.size();i++){
                    for(int id=0;id<4;id++){
                        float opacity=id<2&&visibility.get(i)?1:0;
                        forms.add(new BuildNagi.Form(xy.clone(),layer.equals("Fringe")?197:119,
                             opacity,BuildNagi.LOCAL,List.of(i,id)));
                    }
                }
                BuildNagi.setKeys(mesh,List.of(hold(yaw,List.copyOf(meshCuts.keySet())),hold(pose,List.of(0f,.49f,.51f,1f))),forms);
            }
        }
    }

    final Map<Float,double[]> turnFeatures=new HashMap<>();

    CDeformerGuid turnFeature(String name,CDeformerGuid parent,BuildNagi.Key yaw,BuildNagi.Key pose,int col) {
        // The idle placement has its own yaw grid; the pose-dependent companion
        // in the original branch retains the positions used by the motion cels.
        var layer=new CWarpDeformerSource(model);
        layer.setId(new CDeformerId(name));layer.setLocalName(name);layer.setTargetDeformerGuid(parent);
        layer.setRow(1);layer.setCol(1);
        model.getDeformerSourceSet().add(layer,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(layer,model.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(layer);
        layer.setKeyformGridSource(grid);
        layer.getKeyforms().clear();
        var angle=new KeyformBindingSource(grid);
        angle.setParameterGuid(yaw.parameter().getGuid());
        angle.setInterpolationType(InterpolationType.LINEAR);
        angle.setKeys(new ArrayList<>(yaw.values()));
        grid.getKeyformBindings().add(angle);
        var frame=new KeyformBindingSource(grid);
        frame.setParameterGuid(pose.parameter().getGuid());
        frame.setInterpolationType(InterpolationType.LINEAR);
        frame.setKeys(new ArrayList<>(List.of(0f,.49f,.51f,1f)));
        grid.getKeyformBindings().add(frame);
        for(int j=0;j<4;j++)for(int i=0;i<yaw.values().size();i++){
            float amount=yaw.values().get(i);
            var adopted=artKeys.get(amount);
            var fresh=turnFeatures.get(amount);
            var front=artKeys.get(0f);
            float[] xy=BuildNagi.points(BuildNagi.X0,BuildNagi.Y0,BuildNagi.WIDTH,BuildNagi.HEIGHT,1,1);
            for(int point=0;point<xy.length;point+=2){
                xy[point]+=j<2?fresh[col+1]+front[col+1]:adopted[col+1];
                xy[point+1]+=j<2?fresh[col+2]+front[col+2]:adopted[col+2];
            }
            var form=new CWarpDeformerForm(layer,null,BuildNagi.LOCAL);
            form.setPositions(BuildNagi.local(xy));
            form.setOpacity(1);
            layer.getKeyforms().add(form);
            var access=new KeyformGridAccessKey(List.of(new KeyOnParameter(angle,i),new KeyOnParameter(frame,j)));
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(access,form.getGuid()));
        }
        return layer.getGuid();
    }
"""


def main(old, new):
    code = old.read_text(encoding="utf8").replace("tracking-v12","tracking-v13").replace("追従 v12","追従 v13")
    code=code.replace("    void run() throws Exception {",PLATES+"\n    void run() throws Exception {")
    code=code.replace('        for(var key:csv("art-face-keys.csv"))', '        for(var key:csv("turn-features.csv"))turnFeatures.put((float)key[0],key);\n        for(var key:csv("art-face-keys.csv"))')
    code=code.replace('        String[] features=', '        turnPlates(affectEye,poses,featuresTilt);\n        String[] features=')
    start=code.index('            places[i]=warp("FeatureYaw"')
    end=code.index('\n        }',start)
    code=code[:start]+'            places[i]=turnFeature("FeatureYaw"+features[i],position,affectEye,poses,col);'+code[end:]
    code=code.replace('void originalNoses(CDeformerGuid mouth,BuildNagi.Key yaw)', 'void originalNoses(CDeformerGuid mouth,BuildNagi.Key yaw,BuildNagi.Key pose)')
    code=code.replace('featureForms(nose,List.of(yaw),','featureForms(nose,List.of(yaw,hold(pose,List.of(0f,.49f,.51f,1f))),')
    code=code.replace('return Math.max(0,1-Math.abs(slot-index));','return v.get(1)<.5f?0:Math.max(0,1-Math.abs(slot-index));')
    code=code.replace('originalNoses(places[4],affectEye);','originalNoses(places[4],affectEye,poses);')
    code=code.replace('featureForms(ear,List.of(yaw),','featureForms(ear,List.of(yaw,hold(selector,List.of(0f,.49f,.51f,1f))),')
    code=code.replace('return (float)k[shapeCol+4];','return v.get(1)<.5f?0:(float)k[shapeCol+4];')
    code=code.replace('var parent=entry.y>=357?BuildNagi.ROOT:head;', 'var parent=entry.y>=357||entry.name.equals("Body0000")?BuildNagi.ROOT:head;')
    code=code.replace('if(entry.order==100&&entry.y<110){','if(!root && entry.order==100&&entry.y<110){')
    new.write_text(code,encoding="utf8")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("baseline",type=Path)
    ap.add_argument("output",type=Path)
    args=ap.parse_args()
    main(args.baseline,args.output)
