package nagi;

import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.drawable.artMesh.CArtMeshSource;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.interpolator.*;
import com.live2d.cubism.doc.model.texture.modelImage.CModelImage;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.type.CDeformerGuid;
import javax.imageio.ImageIO;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;

public final class TrackingModel {
    static final String NAME="nagi-fullbody-new-art-v3-tracking-v3";
    static final float CX=320,CY=150;
    static final int PAGE=2048;
    final CModelSource model=new CModelSource("瀬尾凪 原画v3 表情・追従 v3",false);
    final List<CTextureAtlas> atlases=new ArrayList<>();
    CTextureAtlas atlas;
    int tx=8,ty=8,rowHeight=0;

    CArtMeshSource mesh(String name,String texture,float x,float y,float logicalWidth,float logicalHeight,
                        int rows,int cols,CDeformerGuid parent) throws Exception {
        var file=ImageIO.read(new File(texture+".png"));
        int w=file.getWidth(),h=file.getHeight();
        if(tx+w+8>PAGE){tx=8;ty+=rowHeight+8;rowHeight=0;}
        if(atlas==null||ty+h+8>PAGE){
            atlas=new CTextureAtlas(model,"原画 "+(atlases.size()+1),PAGE,PAGE);
            model.getTextureManager().addTextureAtlas(atlas,atlases.size());
            atlases.add(atlas);
            tx=8;ty=8;rowHeight=0;
        }
        float[] vertices=BuildNagi.points(x,y,logicalWidth,logicalHeight,rows,cols);
        var sprite=new BuildNagi.Sprite(texture,x,y,logicalWidth/w,w,h);
        var mesh=BuildNagi.sprite(model,atlas,sprite,tx,ty,rows,cols,vertices);
        mesh.setId(new CDrawableId(name));
        mesh.setLocalName(name);
        mesh.setTargetDeformerGuid(parent);
        tx+=w+8;rowHeight=Math.max(rowHeight,h);
        return mesh;
    }

    interface VertexForm { void set(float[] xy,int n,float value); }
    CDeformerGuid warp(String name,CDeformerGuid parent,BuildNagi.Key key,int rows,int cols,VertexForm shape) {
        var warp=new CWarpDeformerSource(model);
        warp.setId(new CDeformerId(name));
        warp.setLocalName(name);
        warp.setTargetDeformerGuid(parent);
        warp.setRow(rows);
        warp.setCol(cols);
        model.getDeformerSourceSet().add(warp,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(warp,model.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(warp);
        warp.setKeyformGridSource(grid);
        warp.getKeyforms().clear();
        var binding=new KeyformBindingSource(grid);
        binding.setParameterGuid(key.parameter().getGuid());
        binding.setInterpolationType(InterpolationType.LINEAR);
        binding.setKeys(new ArrayList<>(key.values()));
        grid.getKeyformBindings().add(binding);
        boolean root=parent.equals(BuildNagi.ROOT);
        for(int i=0;i<key.values().size();i++){
            float[] xy=BuildNagi.points(BuildNagi.X0,BuildNagi.Y0,BuildNagi.WIDTH,BuildNagi.HEIGHT,rows,cols);
            for(int j=0;j<xy.length;j+=2)shape.set(xy,j,key.values().get(i));
            var form=new CWarpDeformerForm(warp,null,root?BuildNagi.CANVAS:BuildNagi.LOCAL);
            form.setPositions(root?xy:BuildNagi.local(xy));
            form.setOpacity(1);
            warp.getKeyforms().add(form);
            var access=new KeyformGridAccessKey(List.of(new KeyOnParameter(binding,i)));
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(access,form.getGuid()));
        }
        return warp.getGuid();
    }

    static BuildNagi.Key withValues(BuildNagi.Key key,float... values){
        var keys=new ArrayList<Float>();
        for(float x:values)keys.add(x);
        return new BuildNagi.Key(key.parameter(),keys,null);
    }
    static float fade(float value){return BuildNagi.fade(value);}
    static double[][] csv(String path) throws Exception {
        return Files.readAllLines(Path.of(path)).stream()
            .map(row->Arrays.stream(row.split(",")).mapToDouble(Double::parseDouble).toArray())
            .toArray(double[][]::new);
    }
    static void headX(float[] xy,int i,double[][] landmarks,double[] weights){
        float x=xy[i],y=xy[i+1];
        double ux=x/200.,uy=y/200.;
        int tail=weights.length-6;
        double dx=weights[tail]+weights[tail+2]*ux+weights[tail+4]*uy;
        double dy=weights[tail+1]+weights[tail+3]*ux+weights[tail+5]*uy;
        for(int k=0;k<landmarks.length;k++){
            double ox=ux-landmarks[k][0],oy=uy-landmarks[k][1],d=ox*ox+oy*oy;
            double response=d*Math.log(Math.max(d,1e-10));
            dx+=weights[2*k+1]*response;
            dy+=weights[2*k+2]*response;
        }
        float shoulder=1-fade((y-211)/88);
        float exterior=1-fade((Math.abs(x-320)-124)/80);
        xy[i]+=shoulder*exterior*dx;
        xy[i+1]+=shoulder*exterior*dy;
    }
    static void headY(float[] xy,int i,float angle){
        float mask=(1-fade((xy[i+1]-225)/115))*(1-fade((Math.abs(xy[i]-320)-65)/125));
        xy[i+1]+=mask*(xy[i+1]-62)*.13f*angle/30;
    }
    static void headZ(float[] xy,int i,float angle){
        float x=xy[i]-320,y=xy[i+1]-204;
        float mask=(1-fade((xy[i+1]-220)/114))*(1-fade((Math.abs(x)-65)/130));
        double a=angle*Math.PI/180*.72;
        xy[i]+=mask*(float)(x*Math.cos(a)-y*Math.sin(a)-x);
        xy[i+1]+=mask*(float)(x*Math.sin(a)+y*Math.cos(a)-y);
    }

    void body(BuildNagi.Key selector,CDeformerGuid head) throws Exception {
        record Row(String name,int x,int y,int order,TreeSet<Integer> ids,int h,int w){}
        var entries=new ArrayList<Row>();
        for(String row:Files.readAllLines(Path.of("sprites.csv"))){
            String[] cells=row.split(",");
            var ids=new TreeSet<Integer>();
            for(int i=4;i<cells.length;i++)ids.add(Integer.parseInt(cells[i]));
            var file=ImageIO.read(new File(cells[0]+".png"));
            entries.add(new Row(cells[0],Integer.parseInt(cells[1]),Integer.parseInt(cells[2]),
                Integer.parseInt(cells[3]),ids,file.getHeight(),file.getWidth()));
            file.flush();
        }
        entries.sort(Comparator.comparingInt(Row::h).reversed());
        int end=selector.values().size()-1;
        for(var entry:entries){
            double step=entry.y<115?11.0:24.0;
            int nx=Math.max(1,(int)Math.ceil(entry.w/step)),ny=Math.max(1,(int)Math.ceil(entry.h/step));
            var parent=entry.y>=357?BuildNagi.ROOT:head;
            var mesh=mesh(entry.name,entry.name,entry.x,entry.y,entry.w,entry.h,ny,nx,parent);
            var values=new TreeMap<Float,Float>();
            // Keep holds dense only at exposure boundaries.
            for(int id:entry.ids){
                if(id==0||!entry.ids.contains(id-1)){
                    if(id>0){values.put(id-.51f,0f);values.put(id-.49f,1f);}
                    values.put((float)id,1f);
                }
                if(id==end||!entry.ids.contains(id+1)){
                    values.put((float)id,1f);
                    if(id<end){values.put(id+.49f,1f);values.put(id+.51f,0f);}
                }
            }
            float[] points=BuildNagi.points(entry.x,entry.y,entry.w,entry.h,ny,nx);
            boolean root=parent.equals(BuildNagi.ROOT);
            if(!root)points=BuildNagi.local(points);
            var forms=new ArrayList<BuildNagi.Form>();
            for(float opacity:values.values()){
                forms.add(new BuildNagi.Form(points.clone(),entry.order,opacity,root?BuildNagi.CANVAS:BuildNagi.LOCAL,List.of(forms.size())));
            }
            BuildNagi.setKeys(mesh,List.of(new BuildNagi.Key(selector.parameter(),List.copyOf(values.keySet()),null)),forms);
        }
    }

    void featureForms(CArtMeshSource mesh,List<BuildNagi.Key> keys,int order,float width,float height,int ny,int nx,
                      FeatureShape transform) {
        var forms=new ArrayList<BuildNagi.Form>();
        addForms(forms,keys,new ArrayList<>(),order,width,height,ny,nx,transform);
        BuildNagi.setKeys(mesh,keys,forms);
    }
    interface FeatureShape { float apply(float[] xy,List<Float> v); }
    void addForms(List<BuildNagi.Form> forms,List<BuildNagi.Key> keys,List<Integer> indices,int order,
                  float width,float height,int ny,int nx,FeatureShape transform) {
        if(indices.size()==keys.size()){
            var settings=new ArrayList<Float>();
            for(int i=0;i<indices.size();i++)settings.add(keys.get(i).values().get(indices.get(i)));
            var xy=BuildNagi.points(CX-width/2,CY-height/2,width,height,ny,nx);
            float opacity=transform.apply(xy,settings);
            forms.add(new BuildNagi.Form(BuildNagi.local(xy),order,opacity,BuildNagi.LOCAL,List.copyOf(indices)));
            return;
        }
        for(int i=0;i<keys.get(indices.size()).values().size();i++){
            indices.add(i);
            addForms(forms,keys,indices,order,width,height,ny,nx,transform);
            indices.remove(indices.size()-1);
        }
    }
    CArtMeshSource face(String name,String source,int width,int height,int ny,int nx,CDeformerGuid place)
            throws Exception {
        return mesh(name,source,CX-width/2f,CY-height/2f,width,height,ny,nx,place);
    }

    void eye(String side,CDeformerGuid place,BuildNagi.Key open,BuildNagi.Key smile,
             BuildNagi.Key gx,BuildNagi.Key gy,BuildNagi.Key angle,BuildNagi.Key surprise) throws Exception {
        var sclera=face("Sclera"+side,"Sclera"+side,30,15,4,8,place);
        var lash=face("Lash"+side,"Lash"+side,30,15,4,8,place);
        var eyelid=face("Blink"+side,"Blink"+side,30,15,3,8,place);
        var iris=face("Iris"+side,"Iris"+side,12,12,2,2,place);
        iris.getClipGuidList().add(sclera.getGuid());
        FeatureShape aperture=(xy,v)->{
            float openness=v.get(0),happy=v.get(1),turn=v.get(2)/16f;
            float far=Math.max(0,side.equals("R")?-turn:turn);
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/15f;
                float y=xy[i+1]-CY;
                float curved=Math.max(0,1-x*x);
                xy[i]=CX+(xy[i]-CX)*(1-.49f*far);
                float heightScale=openness*(1-.24f*happy+.21f*v.get(3));
                xy[i+1]=CY+y*heightScale+1.65f*(1-openness)*curved-happy*.67f*curved;
            }
            return openness==0 ? 0 : 1;
        };
        var shape=List.of(open,smile,angle,surprise);
        featureForms(sclera,shape,150,30,15,4,8,aperture);
        featureForms(lash,shape,153,30,15,4,8,aperture);
        featureForms(eyelid,shape,154,30,15,3,8,(xy,v)->{
            float far=Math.max(0,side.equals("R")?-v.get(2)/16:v.get(2)/16);
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/15;
                xy[i]=CX+(xy[i]-CX)*(1-.49f*far);
                xy[i+1]-=3.8f*v.get(1)*Math.max(0,1-x*x);
            }
            return Math.max(0,1-v.get(0)*6);
        });
        featureForms(iris,List.of(gx,gy,open),151,12,12,2,2,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){xy[i]+=v.get(0)*6.3f;xy[i+1]+=v.get(1)*3.4f;}
            return v.get(2)==0?0:1;
        });
    }

    void brow(String side,CDeformerGuid place,BuildNagi.Key value) throws Exception {
        var brow=face("Brow"+side,"Brow"+side,24,7,3,6,place);
        featureForms(brow,List.of(value),155,24,7,3,6,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/12;
                xy[i+1]+=-3.9f*v.get(0)+.7f*v.get(0)*x*(side.equals("R")?1:-1);
            }
            return 1f;
        });
    }

    void mouth(CDeformerGuid place,BuildNagi.Key open,BuildNagi.Key width,BuildNagi.Key smile,BuildNagi.Key thought)
            throws Exception {
        var closed=face("Lip","Lip",20,6,4,10,place);
        var cavity=face("Mouth","Mouth",22,14,6,10,place);
        var keys=List.of(open,width,smile,thought);
        featureForms(closed,keys,156,20,6,4,10,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/10;
                xy[i]=CX+(xy[i]-CX)*(1+.20f*v.get(1)+.06f*v.get(2));
                xy[i+1]-=v.get(2)*(1.45f*x*x-.34f);
                xy[i+1]+=v.get(3)*(1.15f*x*x-.35f);
            }
            return 1-fade(v.get(0)/.17f);
        });
        featureForms(cavity,keys,157,22,14,6,10,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/11;
                float y=xy[i+1]-CY+1.6f;
                float openness=v.get(0);
                float widthScale=.82f+.18f*openness;
                xy[i]=CX+(xy[i]-CX)*widthScale*(1+.22f*v.get(1)+.08f*v.get(2));
                // Drive the lower opening more than the upper lip. Keep
                // the upper edge on the nose-derived placement through speech.
                xy[i+1]=CY+y*(y<0?.36f+.41f*openness:.11f+.94f*openness)
                       -v.get(2)*(1.45f*x*x-.28f)+.15f;
            }
            return fade(v.get(0)/.17f);
        });
    }

    void ears(BuildNagi.Key selector,BuildNagi.Key yaw,BuildNagi.Key pitch,BuildNagi.Key roll,
              ArrayList<float[]> posePositions) throws Exception {
        var shapes=csv("ear-keys.csv");
        var lookup=new HashMap<Float,double[]>();
        for(var shape:shapes)lookup.put((float)shape[0],shape);
        var pitchWarp=warp("EarPitch",BuildNagi.ROOT,pitch,12,10,TrackingModel::headY);
        var tilt=warp("EarTilt",pitchWarp,roll,12,10,TrackingModel::headZ);
        for(int i=0;i<2;i++){
            int col=i*2,shapeCol=1+i*5;
            String side=i==0?"R":"L";
            CDeformerGuid base=warp("PlaceEar"+side,tilt,selector,1,1,(xy,j,k)->{
                float[] pose=posePositions.get((int)k), neutral=posePositions.get(0);
                xy[j]+=pose[col]-neutral[col];
                xy[j+1]+=pose[col+1]-neutral[col+1];
            });
            var ear=face("ReferenceEar"+side,"Ear"+side,24,29,4,8,base);
            var window=face("SideHairEarOpening"+side,"EarOpening",24,29,2,6,base);
            ear.getClipGuidList().add(window.getGuid());
            featureForms(ear,List.of(yaw),118,24,29,4,8,(xy,v)->{
                float angle=v.get(0);
                var k=lookup.get(angle);
                float cx=(float)k[shapeCol],cy=(float)k[shapeCol+1];
                float width=(float)Math.max(k[shapeCol+2],8.5) + .6f;
                float height=(float)k[shapeCol+3]*1.10f;
                boolean far=side.equals("R")?angle<0:angle>0;
                if(far)cx+=(side.equals("R")?1:-1)*(width-(float)k[shapeCol+2])*.34f;
                for(int j=0;j<xy.length;j+=2){
                    xy[j]=cx+(xy[j]-CX)*width/24;
                    xy[j+1]=cy+(xy[j+1]-CY)*height/29;
                }
                return (float)k[shapeCol+4];
            });
            featureForms(window,List.of(yaw),98,24,29,2,6,(xy,v)->{
                var k=lookup.get(v.get(0));
                float cx=(float)k[shapeCol],cy=(float)k[shapeCol+1];
                float width=(float)k[shapeCol+2];
                float height=(float)k[shapeCol+3];
                for(int j=0;j<xy.length;j+=2){
                    float h=(xy[j+1]-CY)/29;
                    float lean=(side.equals("R")?1:-1)*h*width*.24f;
                    xy[j]=cx+(xy[j]-CX)*(width+.5f)/24 + lean;
                    xy[j+1]=cy+h*(height+1f);
                }
                return 1;
            });
        }
    }

    void run() throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        model.getCanvas().setPixelSize(640,1024);
        var rows=Files.readAllLines(Path.of("placements.csv"));
        var coords=new ArrayList<float[]>();
        for(String row:rows){
            String[] values=row.split(",");
            float[] pose=new float[values.length];
            for(int i=0;i<pose.length;i++)pose[i]=Float.parseFloat(values[i]);
            coords.add(pose);
        }
        var cell=BuildNagi.parameter(model,"ParamNagiTrackingFrame","動作の作画",0,coords.size()-1,0);
        var keys=new ArrayList<Float>();
        for(int i=0;i<coords.size();i++)keys.add((float)i);
        var poses=new BuildNagi.Key(cell.parameter(),keys,null);
        var x=BuildNagi.parameter(model,"ParamAngleX","顔の向き X",-30,30,0);
        var y=BuildNagi.parameter(model,"ParamAngleY","顔の向き Y",-30,30,0);
        var z=BuildNagi.parameter(model,"ParamAngleZ","顔の傾き",-30,30,0);
        var landmarks=csv("head-landmarks.csv");
        var entries=csv("head-warp.csv");
        var angles=new ArrayList<Float>();
        var coefficients=new HashMap<Float,double[]>();
        for(double[] entry:entries){
            angles.add((float)entry[0]);
            coefficients.put((float)entry[0],entry);
        }
        var headKeys=new BuildNagi.Key(x.parameter(),angles,null);
        var affectEye=withValues(x,-30,-16,-8,0,8,16,30);
        var head=warp("PaintedHeadTurn",BuildNagi.ROOT,headKeys,64,55,
              (xy,j,k)->headX(xy,j,landmarks,coefficients.get(k)));
        head=warp("HeadTurnY",head,y,12,10,TrackingModel::headY);
        head=warp("HeadTilt",head,z,12,10,TrackingModel::headZ);
        body(poses,head);
        ears(poses,affectEye,y,z,coords);
        var featuresPitch=warp("FaceFeaturePitch",BuildNagi.ROOT,y,12,10,TrackingModel::headY);
        var featuresTilt=warp("FaceFeatureTilt",featuresPitch,z,12,10,TrackingModel::headZ);
        var turnControls=new HashMap<Float,double[]>();
        for(var entry:csv("feature-turn.csv"))turnControls.put((float)entry[0],entry);
        String[] features={"EyeR","EyeL","BrowR","BrowL","Mouth"};
        CDeformerGuid[] places=new CDeformerGuid[features.length];
        for(int i=0;i<features.length;i++){
            int col=i*2;
            var position=warp("Place"+features[i],featuresTilt,poses,1,1,(xy,j,k)->{
                float[] p=coords.get((int)k);
                xy[j]+=p[col]-CX;
                xy[j+1]+=p[col+1]-CY;
            });
            places[i]=warp("FeatureYaw"+features[i],position,affectEye,1,1,(xy,j,k)->{
                double[] difference=turnControls.get(k);
                xy[j]+=difference[col+1];
                xy[j+1]+=difference[col+2];
            });
        }
        var eyeL=withValues(BuildNagi.parameter(model,"ParamEyeLOpen","左目の開閉",0,1,1),0,.18f,.50f,1);
        var eyeR=withValues(BuildNagi.parameter(model,"ParamEyeROpen","右目の開閉",0,1,1),0,.18f,.50f,1);
        var eyeSmileL=withValues(BuildNagi.parameter(model,"ParamEyeLSmile","左の笑い目",0,1,0),0,.5f,1);
        var eyeSmileR=withValues(BuildNagi.parameter(model,"ParamEyeRSmile","右の笑い目",0,1,0),0,.5f,1);
        var gazeX=BuildNagi.parameter(model,"ParamEyeBallX","視線 左右",-1,1,0);
        var gazeY=BuildNagi.parameter(model,"ParamEyeBallY","視線 上下",-1,1,0);
        var browL=withValues(BuildNagi.parameter(model,"ParamBrowLY","左眉の上下",-1,1,0),-1,-.5f,0,.5f,1);
        var browR=withValues(BuildNagi.parameter(model,"ParamBrowRY","右眉の上下",-1,1,0),-1,-.5f,0,.5f,1);
        var open=withValues(BuildNagi.parameter(model,"ParamMouthOpenY","口の開閉",0,1,0),0,.18f,.42f,.70f,1);
        var width=BuildNagi.parameter(model,"ParamMouthForm","口幅",-1,1,0);
        var smile=withValues(BuildNagi.parameter(model,"ParamMouthSmile","口角の微笑み",0,1,0),0,.5f,1);
        var surprise=withValues(BuildNagi.parameter(model,"ParamNagiSurprise","驚きの目元",0,1,0),0,.5f,1);
        var thought=withValues(BuildNagi.parameter(model,"ParamNagiThoughtLip","考える口角",0,1,0),0,.5f,1);
        eye("R",places[0],eyeR,eyeSmileR,gazeX,gazeY,affectEye,surprise);
        eye("L",places[1],eyeL,eyeSmileL,gazeX,gazeY,affectEye,surprise);
        brow("R",places[2],browR);
        brow("L",places[3],browL);
        mouth(places[4],open,width,smile,thought);
        var progress=Class.forName("com.live2d.util.a.a");
        var neutral=progress.getMethod("e").invoke(null);
        for(var page:atlases){
            page.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(page,true,true,neutral);
        }
        model.updateModelInstances();
        var file=new File(NAME+".cmo3").getCanonicalFile();
        if(!model.saveModel(file,false))throw new IllegalStateException("Could not save CMO3");
        var reloaded=CModelSource.Companion.a(file,false);
        NagiV3GreetingRig.previewExport(reloaded,Path.of("."));
        Files.move(Path.of("greeting.moc3"),Path.of(NAME+".moc3"),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        System.out.println("Saved tracked body and face with "+atlases.size()+" texture atlases.");
    }

    public static void main(String[] args){
        try{ new TrackingModel().run(); System.exit(0); }
        catch(Throwable exception){ exception.printStackTrace(); System.exit(1); }
    }
}
