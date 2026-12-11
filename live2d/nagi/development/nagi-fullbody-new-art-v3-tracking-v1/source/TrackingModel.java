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
    static final String NAME="nagi-fullbody-new-art-v3-tracking-v1";
    static final float CX=320,CY=150;
    static final int PAGE=2048;
    final CModelSource model=new CModelSource("瀬尾凪 原画v3 表情・追従 v1",false);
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
    static void headX(float[] xy,int i,float angle){
        float x=xy[i]-320,y=xy[i+1];
        float mask=(1-fade((y-223)/116))*(1-fade((Math.abs(x)-62)/127));
        float v=angle/30;
        float profile=(float)Math.exp(-x*x/4100);
        xy[i]+=mask*(19*profile*v-x*.14f*Math.abs(v)+7*x/65f*profile*v);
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
            int nx=Math.max(1,(int)Math.ceil(entry.w/23.0)),ny=Math.max(1,(int)Math.ceil(entry.h/24.0));
            var mesh=mesh(entry.name,entry.name,entry.x,entry.y,entry.w,entry.h,ny,nx,head);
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
            float[] points=BuildNagi.local(BuildNagi.points(entry.x,entry.y,entry.w,entry.h,ny,nx));
            var forms=new ArrayList<BuildNagi.Form>();
            for(float opacity:values.values()){
                forms.add(new BuildNagi.Form(points.clone(),entry.order,opacity,BuildNagi.LOCAL,List.of(forms.size())));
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
             BuildNagi.Key gx,BuildNagi.Key gy,BuildNagi.Key angle) throws Exception {
        var sclera=face("Sclera"+side,"Sclera",30,15,4,8,place);
        var lash=face("Lash"+side,"Lash",30,15,4,8,place);
        var eyelid=face("Blink"+side,"Blink",30,15,3,8,place);
        var iris=face("Iris"+side,"Iris",12,12,2,2,place);
        iris.getClipGuidList().add(sclera.getGuid());
        FeatureShape aperture=(xy,v)->{
            float openness=v.get(0),happy=v.get(1),turn=v.get(2)/30f;
            float far=Math.max(0,side.equals("R")?turn:-turn);
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/15f;
                float y=xy[i+1]-CY;
                float curved=Math.max(0,1-x*x);
                xy[i]=CX+(xy[i]-CX)*(1-.28f*far);
                float heightScale=openness*(1-.20f*happy);
                xy[i+1]=CY+y*heightScale+1.65f*(1-openness)*curved-happy*.67f*curved;
            }
            return openness==0 ? 0 : 1;
        };
        var shape=List.of(open,smile,angle);
        featureForms(sclera,shape,150,30,15,4,8,aperture);
        featureForms(lash,shape,153,30,15,4,8,aperture);
        featureForms(eyelid,shape,154,30,15,3,8,(xy,v)->{
            float far=Math.max(0,side.equals("R")?v.get(2)/30:-v.get(2)/30);
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/15;
                xy[i]=CX+(xy[i]-CX)*(1-.28f*far);
                xy[i+1]-=3.8f*v.get(1)*Math.max(0,1-x*x);
            }
            return Math.max(0,1-v.get(0)*6);
        });
        featureForms(iris,List.of(gx,gy,open),151,12,12,2,2,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){xy[i]+=v.get(0)*4;xy[i+1]+=v.get(1)*2.4f;}
            return v.get(2)==0?0:1;
        });
    }

    void brow(String side,CDeformerGuid place,BuildNagi.Key value) throws Exception {
        var brow=face("Brow"+side,"Brow",24,7,3,6,place);
        featureForms(brow,List.of(value),155,24,7,3,6,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/12;
                xy[i+1]+=-3.9f*v.get(0)+.7f*v.get(0)*x*(side.equals("R")?1:-1);
            }
            return .95f;
        });
    }

    void mouth(CDeformerGuid place,BuildNagi.Key open,BuildNagi.Key width,BuildNagi.Key smile)
            throws Exception {
        var closed=face("Lip","Lip",20,6,4,10,place);
        var cavity=face("Mouth","Mouth",22,14,6,10,place);
        var keys=List.of(open,width,smile);
        featureForms(closed,keys,156,20,6,4,10,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/10;
                xy[i]=CX+(xy[i]-CX)*(1+.20f*v.get(1)+.06f*v.get(2));
                xy[i+1]-=v.get(2)*(1.9f*x*x-.50f);
            }
            return 1-fade(v.get(0)/.20f);
        });
        featureForms(cavity,keys,157,22,14,6,10,(xy,v)->{
            for(int i=0;i<xy.length;i+=2){
                float x=(xy[i]-CX)/11;
                float y=xy[i+1]-CY+1f;
                xy[i]=CX+(xy[i]-CX)*(1+.19f*v.get(1)+.06f*v.get(2));
                // Drive the lower opening more than the upper lip. Keep
                // the upper edge on the nose-derived placement through speech.
                xy[i+1]=CY+y*(y<0?.20f+.51f*v.get(0):.08f+.92f*v.get(0))
                       -v.get(2)*(1.75f*x*x-.32f)-.28f;
            }
            return fade(v.get(0)/.18f);
        });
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
        var head=warp("HeadTurnX",BuildNagi.ROOT,x,12,13,TrackingModel::headX);
        head=warp("HeadTurnY",head,y,12,10,TrackingModel::headY);
        head=warp("HeadTilt",head,z,12,10,TrackingModel::headZ);
        body(poses,head);
        String[] features={"EyeR","EyeL","BrowR","BrowL","Mouth"};
        CDeformerGuid[] places=new CDeformerGuid[features.length];
        for(int i=0;i<features.length;i++){
            int col=i*2;
            places[i]=warp("Place"+features[i],head,poses,1,1,(xy,j,k)->{
                float[] p=coords.get((int)k);
                xy[j]+=p[col]-CX;
                xy[j+1]+=p[col+1]-CY;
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
        eye("R",places[0],eyeR,eyeSmileR,gazeX,gazeY,x);
        eye("L",places[1],eyeL,eyeSmileL,gazeX,gazeY,x);
        brow("R",places[2],browR);
        brow("L",places[3],browL);
        mouth(places[4],open,width,smile);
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
