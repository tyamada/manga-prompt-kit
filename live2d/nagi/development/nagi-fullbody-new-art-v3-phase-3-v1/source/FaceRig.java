package nagi;

import java.util.*;
import java.nio.file.*;
import java.io.File;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.drawable.artMesh.CArtMeshSource;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.interpolator.*;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.doc.CoordType;

public class FaceRig {
    static final String NAME="nagi-fullbody-new-art-v3-phase-3-v1";
    static final float CX=320,CY=202, W=864,H=1248,LO=-112;
    static final List<Float> AXIS=List.of(-30f,-7f,0f,7f,30f);
    static CModelSource model;
    static Map<String,CWarpDeformerSource> nodes=new HashMap<>();
    static float roll(float z){return 0.68f*Math.max(-7,Math.min(7,z))+0.12f*(z-Math.max(-7,Math.min(7,z)));}
    static float up(float y){return 0.48f*Math.max(-7,Math.min(7,y))+0.13f*(y-Math.max(-7,Math.min(7,y)));}
    static float smooth(float t){t=Math.min(1,Math.max(0,t));return t*t*(3-2*t);}
    static CRotationDeformerSource neck(){
        var d=new CRotationDeformerSource(model);
        d.setId(new CDeformerId("P3NeckZ"));d.setLocalName("NeckRollZ");
        d.setVisible(true);d.setHandleLengthOnCanvas(68);d.setCircleRadiusOnCanvas(12);
        var f=new CRotationDeformerForm(d,null,d.getCoordType());
        f.setOriginX(CX);f.setOriginY(CY);f.setScale(1);f.setAngle(0);
        d.getKeyforms().add(f);
        var g=d.getKeyformGridSource();g.setInitialKeyform(f.getGuid());
        model.getRootPart().addChild(d,model.getRootPart().getChildren().size());
        var p=model.getParameterSourceSet().get(new CParameterId("ParamAngleZ"));
        for(float z:AXIS)g.addKey(z,p.getGuid());
        for(var cell:g.getKeyformsOnGrid()){
            var form=d.getKeyForm(cell.b());
            float z=cell.a().a().stream().filter(k->k.getParameterGuid().equals(p.getGuid())).findFirst().orElseThrow().getValue();
            form.setOriginX(CX);form.setOriginY(CY);form.setScale(1);form.setAngle(roll(z));form.setUpdated();
        }
        d.setUpdatedFlag();return d;
    }
    interface MapPoint {void apply(float[] a,int i,float x,float y,float t,float u);}
    static void keys(CWarpDeformerSource w,int cols,int rows,String param,List<Float> vals,
                     String second,List<Float> other,MapPoint map){
        w.setCol(cols);w.setRow(rows);
        var grid=new KeyformGridSource(w);w.setKeyformGridSource(grid);w.getKeyforms().clear();
        for(int i=0;i<(second==null?1:2);i++){
            var b=new KeyformBindingSource(grid);
            b.setParameterGuid(model.getParameterSourceSet().get(new CParameterId(i==0?param:second)).getGuid());
            b.setInterpolationType(InterpolationType.LINEAR);
            b.setKeys(new ArrayList<>(i==0?vals:other));grid.getKeyformBindings().add(b);
        }
        for(int j=0;j<other.size();j++)for(int k=0;k<vals.size();k++){
            var form=new CWarpDeformerForm(w,null,new CoordType("DeformerLocal"));
            float[] xy=new float[2*(rows+1)*(cols+1)];
            for(int r=0;r<=rows;r++)for(int c=0;c<=cols;c++)
                map.apply(xy,2*(r*(cols+1)+c),LO+W*c/cols,LO+H*r/rows,vals.get(k),other.get(j));
            form.setPositions(xy);form.setOpacity(1);w.getKeyforms().add(form);
            var access=new ArrayList<KeyOnParameter>();
            access.add(new KeyOnParameter(grid.getKeyformBindings().get(0),k));
            if(second!=null)access.add(new KeyOnParameter(grid.getKeyformBindings().get(1),j));
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(new KeyformGridAccessKey(access),form.getGuid()));
        }
        w.setUpdatedFlag();
    }
    static void rig(){
        var rotation=neck();
        var pitch=nodes.get("FaceFeaturePitch");
        pitch.setTargetDeformerGuid(rotation.getGuid());
        // Affine pitch is shared through the placement grids, including their corner samples.
        keys(pitch,8,12,"ParamAngleY",AXIS,null,List.of(0f),(a,i,x,y,t,u)->{
            a[i]=x-CX;a[i+1]=y-CY-up(t)*(1+(y-136)*.003f);
        });
        for(String side:List.of("R","L"))nodes.get("PlaceEar"+side).setTargetDeformerGuid(pitch.getGuid());
        // The action plates also include shoulders. Keep the X correction and use
        // the same neck transform in their face region, fading out over the torso.
        keys(nodes.get("HeadTurnY"),16,32,"ParamAngleZ",AXIS,null,List.of(0f),(a,i,x,y,z,u)->{
            double r=Math.toRadians(roll(z)),dx=x-CX,dy=y-CY;
            float f=(1-smooth((y-217)/83))*(1-smooth((Math.abs(x-CX)-108)/72));
            a[i]=(float)((x-LO+f*(dx*(Math.cos(r)-1)-dy*Math.sin(r)))/W);
            a[i+1]=(float)((y-LO+f*(dx*Math.sin(r)+dy*(Math.cos(r)-1)))/H);
        });
        nodes.get("HeadTurnY").setLocalName("ActionNeckZ");
        keys(nodes.get("HeadTilt"),16,32,"ParamAngleY",AXIS,null,List.of(0f),(a,i,x,y,t,u)->{
            float f=(1-smooth((y-217)/83))*(1-smooth((Math.abs(x-CX)-108)/72));
            a[i]=(x-LO)/W;a[i+1]=(y-LO-f*up(t)*(1+(y-136)*.003f))/H;
        });
        nodes.get("HeadTilt").setLocalName("ActionPitchY");
        var contour=nodes.get("FaceFeatureTilt");
        contour.setLocalName("TurnContour");
        keys(contour,26,44,"ParamNagiContour",List.of(-12f,0f,12f),null,List.of(0f),(a,i,x,y,t,u)->{
            int r=i/54,c=i/2%27;float side=Math.abs(c-13);
            float gain=switch(r){
                case 5->.04f;case 6->.18f;case 7->.32f;case 8->.45f;case 9->.67f;
                case 10->side==0?.12f:1f;case 11->1f;case 12->.12f;default->0f;
            };
            a[i]=(x-LO+t/1.875f*gain*smooth((4.25f-side)/2.2f))/W;a[i+1]=(y-LO)/H;
        });
        // Keep the painted lower neck and collar registered to the stationary body.
        var parent=nodes.get("TurnJawSlide");
        var seam=new CWarpDeformerSource(model);
        seam.setId(new CDeformerId("P3NeckBlend"));seam.setLocalName("NeckBlendYZ");
        seam.setTargetDeformerGuid(parent.getGuid());
        model.getDeformerSourceSet().add(seam,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(seam,model.getRootPart().getChildren().size());
        keys(seam,2,48,"ParamAngleY",AXIS,"ParamAngleZ",AXIS,(a,i,x,y,t,z)->{
            double rad=Math.toRadians(-roll(z)),dx=x-CX,dy=y-CY;
            double rx=CX+dx*Math.cos(rad)-dy*Math.sin(rad);
            double ry=(CY+dx*Math.sin(rad)+dy*Math.cos(rad)+up(t)*(1-136*.003))/(1-up(t)*.003);
            float f=smooth((y-181)/59);
            a[i]=(float)((x+f*(rx-x)-LO)/W);a[i+1]=(float)((y+f*(ry-y)-LO)/H);
        });
        nodes.get("TurnShape").setTargetDeformerGuid(seam.getGuid());
        // TurnArt contains a crown and a separate torso in one texture.
        // Lock the torso before the first shoulder row at canvas Y=200.
        var cap=new CWarpDeformerSource(model);
        cap.setId(new CDeformerId("P3CrownBlend"));cap.setLocalName("TurnCrownBlendYZ");
        cap.setTargetDeformerGuid(pitch.getGuid());
        model.getDeformerSourceSet().add(cap,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(cap,model.getRootPart().getChildren().size());
        keys(cap,1,32,"ParamAngleY",AXIS,"ParamAngleZ",AXIS,(a,i,x,y,t,z)->{
            double rad=Math.toRadians(-roll(z)),dx=x-CX,dy=y-CY;
            double rx=CX+dx*Math.cos(rad)-dy*Math.sin(rad);
            double ry=(CY+dx*Math.sin(rad)+dy*Math.cos(rad)+up(t)*(1-136*.003))/(1-up(t)*.003);
            float f=smooth((y-122)/78);
            a[i]=(float)((x+f*(rx-x)-LO)/W);a[i+1]=(float)((y+f*(ry-y)-LO)/H);
        });
        for(var item:model.getAllDrawables())if(item instanceof CArtMeshSource m){
            if(m.getTargetDeformerGuid().equals(parent.getGuid())){
                m.setTargetDeformerGuid(seam.getGuid());continue;
            }
            String id=m.getLocalName();
            if(!id.matches("(NoseProfile|NoseGround|RestEdge|Turn(Fine|CheekLock|Lock|Art).*|MouthArt.*|BlinkArt.*|Detail.*)"))continue;
            for(var f:m.getKeyforms()){
                var xy=f.getPositions().clone();
                for(int i=0;i<xy.length;i++)xy[i]=(xy[i]-LO)/(i%2==0?W:H);
                f.setPositions(xy);f.setUpdated();
            }
            m.setTargetDeformerGuid((id.startsWith("TurnArt")||id.startsWith("TurnLock"))?cap.getGuid():pitch.getGuid());
            m.setMeshUpdatedFlag__testImpl();
        }
        model.updateModelInstances();
    }
    static void build() throws Exception{
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        model=CModelSource.Companion.a(new File("v195.cmo3").getCanonicalFile(),false);
        for(var d:model.getDeformerSourceSet().getSources())if(d instanceof CWarpDeformerSource w)nodes.put(w.getLocalName(),w);
        rig();
        var file=new File(NAME+".cmo3").getCanonicalFile();
        if(!model.saveModel(file,false))throw new IllegalStateException("CMO3");
        nodes.clear();model=null;System.gc();
        model=CModelSource.Companion.a(file,false);
        System.out.println("Reloaded "+model.getDeformerSourceSet().getSources().size());

        var options=new CModelExportSettingDialogData();
        options.setup(model);
        var settings=options.toMocSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(320);settings.setOriginY(512);settings.setPixelsPerUnit(640);
        settings.setExportInvisibleArtMesh(true);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();exporter.a(settings);
        var data=exporter.a(model,null);
        byte[] raw=new byte[data.a().size()];
        for(int i=0;i<raw.length;i++)raw[i]=data.a().get(i);
        Files.write(Path.of(NAME+".moc3"),raw);

    }
    public static void main(String[] args){
        try{build();System.exit(0);}catch(Throwable ex){ex.printStackTrace();System.exit(1);}
    }
}
