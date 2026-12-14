"""Build the v14 angle plates into the editable tracking model."""
import argparse
from pathlib import Path

RIG = r"""
    static void anchorLowerHead(float[] xy,int j,float angle,VertexForm deformation){
        float x=xy[j],y=xy[j+1];
        float amount=1-fade((y-183f/.9375f)/(29f/.9375f));
        deformation.set(xy,j,angle);
        xy[j]=x+(xy[j]-x)*amount;
        xy[j+1]=y+(xy[j+1]-y)*amount;
    }

    void turnPlates(BuildNagi.Key yaw,BuildNagi.Key pose,CDeformerGuid parent) throws Exception {
        var samples=Files.readAllLines(Path.of("turn-plates.csv"));
        float x=(207-20)/.9375f,y=39/.9375f,w=231/.9375f,h=202/.9375f;
        int rows=8,cols=9;
        float[] points=BuildNagi.local(BuildNagi.points(x,y,w,h,rows,cols));
        var frameKeys=hold(pose,List.of(0f,.49f,.51f,1f));
        for(int i=0;i<samples.size();i++){
            var row=samples.get(i).split(",");
            String source=row[0];
            float angle=Float.parseFloat(row[1]);
            // Adjacent float values share the boundary. Cubism Core can always
            // resolve it to exactly one fully opaque drawing.
            var gate=new TreeMap<Float,Boolean>();
            if(i==0){
                gate.put(-30f,true);
            }else{
                float first=angle-.125f;
                gate.put(-30f,false);
                gate.put(Math.nextDown(first),false);
                gate.put(first,true);
            }
            if(i==samples.size()-1){
                gate.put(30f,true);
            }else{
                float last=angle+.125f;
                gate.put(Math.nextDown(last),true);
                gate.put(last,false);
                gate.put(30f,false);
            }
            var keys=hold(yaw,List.copyOf(gate.keySet()));
            for(String layer:List.of("Head","Fringe")){
                String name="Turn"+layer+source;
                var art=mesh(name,name,x,y,w,h,rows,cols,parent);
                var forms=new ArrayList<BuildNagi.Form>();
                int k=0;
                for(boolean visible:gate.values()){
                    for(int frame=0;frame<4;frame++){
                        forms.add(new BuildNagi.Form(points.clone(),layer.equals("Fringe")?197:119,
                            visible&&frame<2?1:0,BuildNagi.LOCAL,List.of(k,frame)));
                    }
                    k++;
                }
                BuildNagi.setKeys(art,List.of(keys,frameKeys),forms);
            }
        }
    }

"""


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("v13_java",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    code=args.v13_java.read_text(encoding="utf8").replace("tracking-v13","tracking-v14").replace("追従 v13","追従 v14")
    first=code.index("    static int owner(")
    last=code.index("    final Map<Float,double[]> turnFeatures",first)
    code=code[:first]+RIG+code[last:]
    code=code.replace('y,12,10,TrackingModel::headY);\n        var featuresTilt',
         'y,24,18,(xy,j,k)->anchorLowerHead(xy,j,k,TrackingModel::headY));\n        var featuresTilt')
    code=code.replace('z,12,10,TrackingModel::headZ);\n        turnPlates',
         'z,24,18,(xy,j,k)->anchorLowerHead(xy,j,k,TrackingModel::headZ));\n        turnPlates')
    args.output.write_text(code,encoding="utf8")


if __name__=="__main__":
    main()
