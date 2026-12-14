package nagi;

import com.live2d.cubism.CETargetVersion;
import com.live2d.cubism.doc.animation.CAnimation;
import com.live2d.cubism.doc.animation.io.s;
import com.live2d.cubism.doc.animation.movie.track.ICMvTrack_Source;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.drawable.artMesh.CArtMeshSource;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.extension.textureInput.CTextureInput_TextureAtlasRegion;
import com.live2d.cubism.doc.model.param.CParameterSource;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.cubism.doc.resources.CLayeredImage;
import com.live2d.cubism.process.psd.CEPsdImport_Import;
import com.live2d.cubism.process.psd.CEPsdImport_Import.a;
import com.live2d.graphics.psd.CPsdDocument;
import com.live2d.graphics3d.editableMesh.*;
import com.live2d.type.*;
import com.live2d.undo.GroupUndo;

import java.awt.geom.AffineTransform;
import java.io.File;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

public final class NagiV3GreetingRig {
    static final String NAME = "nagi-fullbody-new-art-v3-greeting-rig-v8";
    static final float[] ELBOW_KEYS={0,20,40,60,80,100,115,130,145};
    static final double FOREARM_REDUCTION=59.3;
    static final double RAISED_ELBOW_ANGLE_OFFSET=4.2;
    static final double WAVE_SHOULDER_ANGLE=13.5;
    static final double WAVE_FOREARM_ANGLE=WAVE_SHOULDER_ANGLE+141+RAISED_ELBOW_ANGLE_OFFSET;
    static final Pt WAVE_SHOULDER=new Pt(256,258);
    static final Pt WAVE_ELBOW=new Pt(220.4,346.2);
    record Pt(double x,double y) {
        Pt plus(Pt p){return new Pt(x+p.x,y+p.y);}
        Pt minus(Pt p){return new Pt(x-p.x,y-p.y);}
        Pt times(double n){return new Pt(x*n,y*n);}
        double dot(Pt p){return x*p.x+y*p.y;}
        double length(){return Math.hypot(x,y);}
        Pt unit(){return times(1/length());}
        Pt rotate(double degrees){
            double a=Math.toRadians(degrees), c=Math.cos(a),s=Math.sin(a);
            return new Pt(x*c-y*s,x*s+y*c);
        }
    }
    record Joint(CRotationDeformerSource d,Pt canvas,CParameterSource parameter) {}
    static CParameterSource parameter(CModelSource m,String id,String label,float min,float max) {
        var p=new CParameterSource(new CParameterId(id),label,min,max,0,"",null,CParameterSource.Type.NORMAL);
        m.getParameterSourceSet().add(p,m.getAllParameters().size());
        m.getRootParameterGroup().add(p,m.getRootParameterGroup().getChildGuids().size());
        m.getParameterSourceSet().updateMap();
        return p;
    }
    static float key(List<com.live2d.cubism.doc.model.interpolator.KeyOnParameter> keys,CParameterSource p){
        return keys.stream().filter(x->x.getParameterGuid().equals(p.getGuid()))
            .findFirst().orElseThrow().getValue();
    }
    static Joint joint(CModelSource model,Joint parent,Pt canvas,String id,String label,
                       float[] keys,float sign) {
        var rotation=new CRotationDeformerSource(model);
        rotation.setId(new CDeformerId("NagiV3"+id));
        rotation.setLocalName(label);
        rotation.setVisible(true);
        rotation.setHandleLengthOnCanvas(34);
        rotation.setCircleRadiusOnCanvas(10);
        var xy=parent==null?canvas:canvas.minus(parent.canvas);
        if(parent!=null)rotation.setTargetDeformerGuid(parent.d.getGuid());
        var shape=new CRotationDeformerForm(rotation,null,rotation.getCoordType());
        shape.setOriginX((float)xy.x);
        shape.setOriginY((float)xy.y);
        shape.setScale(1);
        shape.setAngle(0);
        rotation.getKeyforms().add(shape);
        var grid=rotation.getKeyformGridSource();
        grid.setInitialKeyform(shape.getGuid());
        model.getRootPart().addChild(rotation,model.getRootPart().getChildren().size());
        var p=parameter(model,"ParamNagiV3"+id,label,keys[0],keys[keys.length-1]);
        for(float k:keys) grid.addKey(k,p.getGuid());
        for(var cell:grid.getKeyformsOnGrid()){
            var form=rotation.getKeyForm(cell.b());
            form.setOriginX((float)xy.x);
            form.setOriginY((float)xy.y);
            form.setScale(1);
            form.setAngle(sign*key(cell.a().a(),p));
            form.setUpdated();
        }
        rotation.setUpdatedFlag();
        return new Joint(rotation,canvas,p);
    }

    static void attach(CArtMeshSource mesh,Joint joint) {
        for(var form:mesh.getKeyforms()){
            var xy=form.getPositions().clone();
            for(int i=0;i<xy.length;i+=2){
                xy[i]-=(float)joint.canvas.x; xy[i+1]-=(float)joint.canvas.y;
            }
            form.setPositions(xy);
            form.setUpdated();
        }
        mesh.setTargetDeformerGuid(joint.d.getGuid());
        mesh.setMeshUpdatedFlag__testImpl();
    }

    static float[] rectangle(float[] quad,int cols,int rows) {
        if(quad.length!=8)throw new IllegalArgumentException("Imported ArtMesh must be a quad");
        float[] out=new float[(cols+1)*(rows+1)*2];
        int i=0;
        for(int row=0;row<=rows;row++) for(int col=0;col<=cols;col++){
            float u=(float)col/cols,v=(float)row/rows;
            for(int j=0;j<2;j++)out[i++]=(1-v)*(quad[2+j]*(1-u)+quad[j]*u)
                    +v*(quad[6+j]*(1-u)+quad[4+j]*u);
        }
        return out;
    }

    static void subdivide(CArtMeshSource mesh) {
        int cols=12, rows=26;
        var editable=new GEditableMesh2(new GEditableMeshGuid(UUID.randomUUID()));
        editable.setCoordType(mesh.getCoordType());
        editable.setUseDelaunayTriangulation(false);
        var xy=rectangle(mesh.getPositions(),cols,rows);
        var uv=rectangle(mesh.getUvs(),cols,rows);
        for(int i=0;i<xy.length;i+=2)
            editable.addPoint(xy[i],xy[i+1],MPoint2.PointType.NORMAL,i/2L+1);
        int[] ix=new int[cols*rows*6];
        int i=0;
        for(int row=0;row<rows;row++) for(int col=0;col<cols;col++){
            int a=row*(cols+1)+col,b=a+1,c=a+cols+1,d=c+1;
            for(int index:new int[]{a,b,d,d,c,a})ix[i++]=index;
            for(int[] pair:new int[][]{{a,b},{a,c},{a,d},{b,d},{c,d}})
                editable.addEdgeIfNotExists(pair[0],pair[1],MEdge.EdgeType.NORMAL,false);
        }
        editable.setNextPointUid(xy.length/2L+1);
        editable.setUpdated();
        for(var form:mesh.getKeyforms()){
            form.setPositions(rectangle(form.getPositions(),cols,rows));
            form.setUpdated();
        }
        mesh.setEditableMesh(editable);
        if(mesh.getEditableMeshExtension()!=null)mesh.getEditableMeshExtension().setEditableMesh(editable);
        mesh.setPositions(xy);
        mesh.setUvs(uv);
        mesh.setIndices(ix);
        mesh.setMeshUpdatedFlag__testImpl();
    }

    static double smooth(double t){
        t=Math.max(0,Math.min(1,t));
        return t*t*(3-2*t);
    }

    static Pt deepElbow(double value){
        return new Pt(7,-17).times(smooth((value-63)/78));
    }

    static Pt elbowPositionOffset(double bend,double perspective){
        return deepElbow(bend).plus(new Pt(2.2,-11.6).times(perspective));
    }

    static void fitRaisedElbow(Joint shoulder,Joint elbow,CParameterSource perspective){
        var shoulderGrid=shoulder.d().getKeyformGridSource();
        for(float k:ELBOW_KEYS)shoulderGrid.addKey(k,elbow.parameter().getGuid());
        var rest=shoulder.d().getDefaultKeyForm();
        float x=rest.getOriginX(),y=rest.getOriginY();
        for(var cell:shoulderGrid.getKeyformsOnGrid()){
            var form=shoulder.d().getKeyForm(cell.b());
            double amount=smooth((key(cell.a().a(),elbow.parameter())-63)/78);
            form.setOriginX(x+(float)(3*amount));
            form.setOriginY(y-(float)(7*amount));
            form.setUpdated();
        }
        var elbowGrid=elbow.d().getKeyformGridSource();
        elbowGrid.addKey(0,perspective.getGuid());
        elbowGrid.addKey(1,perspective.getGuid());
        rest=elbow.d().getDefaultKeyForm();
        x=rest.getOriginX();y=rest.getOriginY();
        for(var cell:elbowGrid.getKeyformsOnGrid()){
            var form=elbow.d().getKeyForm(cell.b());
            double bend=key(cell.a().a(),elbow.parameter());
            double amount=key(cell.a().a(),perspective);
            var shift=elbowPositionOffset(bend,amount);
            form.setOriginX(x+(float)shift.x);
            form.setOriginY(y+(float)shift.y);
            form.setAngle((float)(bend+RAISED_ELBOW_ANGLE_OFFSET*amount));
            form.setUpdated();
        }
        shoulder.d().setUpdatedFlag();
        elbow.d().setUpdatedFlag();
    }

    static Pt cuffTravel(Pt axis,double perspective){
        return axis.times(-FOREARM_REDUCTION*perspective);
    }

    static void fitRaisedWrist(Joint wrist,Pt axis,CParameterSource perspective){
        var grid=wrist.d().getKeyformGridSource();
        grid.addKey(0,perspective.getGuid());
        grid.addKey(1,perspective.getGuid());
        var rest=wrist.d().getDefaultKeyForm();
        float x=rest.getOriginX(),y=rest.getOriginY();
        for(var cell:grid.getKeyformsOnGrid()){
            var form=wrist.d().getKeyForm(cell.b());
            var travel=cuffTravel(axis,key(cell.a().a(),perspective));
            form.setOriginX(x+(float)travel.x);
            form.setOriginY(y+(float)travel.y);
            form.setUpdated();
        }
        wrist.d().setUpdatedFlag();
    }

    static void fitCuff(CArtMeshSource mesh,Joint elbow,Pt axis,CParameterSource perspective){
        attach(mesh,elbow);
        subdivide(mesh);
        var base=mesh.getDefaultKeyForm().getPositions().clone();
        var grid=mesh.getKeyformGridSource();
        grid.addKey(0,perspective.getGuid());
        grid.addKey(1,perspective.getGuid());
        for(var cell:grid.getKeyformsOnGrid()){
            double amount=key(cell.a().a(),perspective);
            var travel=cuffTravel(axis,amount);
            var form=mesh.getKeyForm(cell.b());
            var xy=base.clone();
            for(int i=0;i<xy.length;i+=2){
                var point=new Pt(xy[i],xy[i+1]).plus(travel);
                var fitted=point.plus(refineWaveCuff(point)).plus(roundCuffBase(point,false));
                fitted=fitted.plus(fitWaveCuffSides(fitted));
                point=point.plus(fitted.minus(point).times(amount));
                xy[i]=(float)point.x;
                xy[i+1]=(float)point.y;
            }
            form.setPositions(xy);
            form.setUpdated();
        }
        mesh.setMeshUpdatedFlag__testImpl();
    }

    static void innerCloth(CArtMeshSource mesh,Joint elbow){
        attach(mesh,elbow);
        var grid=mesh.getKeyformGridSource();
        for(float k:new float[]{0,105,118,130,145})grid.addKey(k,elbow.parameter().getGuid());
        for(var cell:grid.getKeyformsOnGrid()){
            double a=key(cell.a().a(),elbow.parameter());
            var form=mesh.getKeyForm(cell.b());
            form.setOpacity((float)smooth((a-105)/34));
            form.setUpdated();
        }
        mesh.setMeshUpdatedFlag__testImpl();
    }

    static void shoulderCloth(CArtMeshSource mesh,Joint shoulder,CParameterSource perspective){
        for(var form:mesh.getKeyforms()){
            var xy=form.getPositions().clone();
            for(int i=0;i<xy.length;i+=2){
                var local=new Pt(xy[i],xy[i+1]).minus(WAVE_SHOULDER).rotate(-WAVE_SHOULDER_ANGLE);
                xy[i]=(float)local.x;
                xy[i+1]=(float)local.y;
            }
            form.setPositions(xy);
            form.setUpdated();
        }
        mesh.setTargetDeformerGuid(shoulder.d().getGuid());
        var grid=mesh.getKeyformGridSource();
        for(float k:new float[]{0,.68f,.84f,1})grid.addKey(k,perspective.getGuid());
        for(var cell:grid.getKeyformsOnGrid()){
            double amount=key(cell.a().a(),perspective);
            var form=mesh.getKeyForm(cell.b());
            form.setOpacity((float)smooth((amount-.68)/.32));
            form.setUpdated();
        }
        mesh.setMeshUpdatedFlag__testImpl();
    }

    static Pt refineWaveSleeve(Pt local,boolean fore,double angle,double bend){
        double shoulderTravel=smooth((bend-63)/78);
        var origin=fore?WAVE_ELBOW:new Pt(253+3*shoulderTravel,265-7*shoulderTravel);
        double rotation=WAVE_SHOULDER_ANGLE+(fore?angle:0);
        var screen=local.rotate(rotation).plus(origin);
        double x=screen.x,y=screen.y;
        double inner=smooth((x-228)/13)*smooth((y-334)/10)*(1-smooth((y-355)/13));
        var lowerEdge=new Pt(-2.5*inner,0);
        if(fore){
            // Match the painted outer profile while fixing the cuff and inner seam.
            double upper=smooth((y-275)/13)*(1-smooth((y-295)/20));
            double lower=smooth((y-329)/34)*(1-smooth((y-362)/10));
            double outer=1-smooth((x-196)/24);
            double hem=smooth((y-357)/12)*(1-smooth((x-219)/12));
            var edge=new Pt((-5*upper+14*lower)*outer+9*hem,-2*lower*outer-1.8*hem)
                .plus(lowerEdge).rotate(-rotation);
            double cuffBlend=1-smooth((y-289)/17);
            var fitted=local.plus(edge).plus(refineWaveCuff(local).times(cuffBlend))
                .plus(roundCuffBase(local,true));
            return fitted.plus(fitWaveCuffSides(fitted)).minus(local);
        }
        double shoulder=smooth((y-222)/22)*(1-smooth((y-272)/52));
        double side=smooth((x-218)/14)*(1-smooth((x-238)/23));
        double lift=(1-smooth((y-231)/39))*smooth((x-240)/20);
        return new Pt(8*shoulder*side,-5*lift).plus(lowerEdge).rotate(-rotation);
    }

    static Pt refineWaveCuff(Pt local){
        var screen=local.rotate(WAVE_FOREARM_ANGLE).plus(WAVE_ELBOW);
        double x=screen.x,y=screen.y;
        double lowerRight=3.4*smooth((y-274)/11)*smooth((x-206.7)/12);
        return new Pt(.24*(x-206.7)+lowerRight,.19*(y-278)-1.5).rotate(-WAVE_FOREARM_ANGLE);
    }

    static Pt roundCuffBase(Pt local,boolean sleeve){
        var screen=local.rotate(WAVE_FOREARM_ANGLE).plus(WAVE_ELBOW);
        double x=screen.x,y=screen.y;
        double atSeam=smooth((y-276)/11);
        if(sleeve) atSeam*=1-smooth((y-290)/15);
        double middle=smooth((x-198)/8)*(1-smooth((x-210)/8));
        double left=1-smooth((x-192)/11);
        double right=smooth((x-211)/12);
        return new Pt(atSeam*(1.9*right-.8*left),
                      atSeam*(1.8*middle-4.8*left-2.6*right)).rotate(-WAVE_FOREARM_ANGLE);
    }

    static Pt fitWaveCuffSides(Pt local){
        var screen=local.rotate(WAVE_FOREARM_ANGLE).plus(WAVE_ELBOW);
        double x=screen.x,y=screen.y;
        double left=1-smooth((x-193)/8);
        double right=smooth((x-216)/10);
        double leftWall=1.7*smooth((y-269)/6)*(1-smooth((y-281)/4));
        double rightWall=-4.8*smooth((y-273)/6)*(1-smooth((y-280)/4));
        double flare=3.4*smooth((y-282)/3)*(1-smooth((y-287)/6));
        // The upper rim curves around the wrist. Fade the change out well
        // before the lower seam, where v7 already matches the artwork.
        double opening=smooth((x-193)/8)*(1-smooth((x-211)/8));
        double lip=5.7*opening*smooth((y-262)/5)*(1-smooth((y-269)/9));
        return new Pt(left*leftWall+right*(rightWall+flare),lip).rotate(-WAVE_FOREARM_ANGLE);
    }

    static Pt refineEarlyElbow(Pt local,Pt center,Pt axis,boolean fore,double angle,double bend){
        var point=fore?local:local.minus(center).rotate(-angle);
        var normal=new Pt(axis.y,-axis.x);
        double longitudinal=point.dot(axis);
        double width=point.dot(normal);
        double aroundElbow=smooth((longitudinal+31)/21)*(1-smooth((longitudinal-29)/28));
        double outer=smooth((-width-4)/11);
        // Continue the inner edge of the upper sleeve toward the bend, then
        // let the cloth taper into the forearm instead of leaving a notch.
        double upperInside=smooth((longitudinal+45)/15)*(1-smooth((longitudinal+23)/27));
        double foreInside=smooth((longitudinal-2)/9)*(1-smooth((longitudinal-17)/14));
        double inner=smooth((width-2)/13);
        double flex=smooth(bend/20)*1.25+.03;
        var travel=normal.times(-4*aroundElbow*outer+(7*upperInside-1.8*foreInside)*inner*flex);
        return fore?travel:travel.rotate(angle);
    }

    static void sleeve(CArtMeshSource mesh,Joint parent,Joint elbow,Joint wrist,boolean fore,float sign,
                       CParameterSource perspective,CParameterSource earlyElbow){
        subdivide(mesh);
        attach(mesh,parent);
        var base=mesh.getDefaultKeyForm().getPositions().clone();
        var grid=mesh.getKeyformGridSource();
        for(float k:ELBOW_KEYS)grid.addKey(k,elbow.parameter.getGuid());
        if(perspective!=null){
            grid.addKey(0,perspective.getGuid());
            grid.addKey(1,perspective.getGuid());
        }
        if(earlyElbow!=null){
            grid.addKey(0,earlyElbow.getGuid());
            grid.addKey(1,earlyElbow.getGuid());
        }
        Pt center=elbow.canvas.minus(parent.canvas);
        Pt axis=wrist.canvas.minus(elbow.canvas).unit();
        for(var cell:grid.getKeyformsOnGrid()){
            double value=key(cell.a().a(),elbow.parameter);
            double amount=perspective==null?0:key(cell.a().a(),perspective);
            double early=earlyElbow==null?0:key(cell.a().a(),earlyElbow);
            double angle=value*sign+RAISED_ELBOW_ANGLE_OFFSET*amount;
            var form=mesh.getKeyForm(cell.b());
            var xy=base.clone();
            for(int i=0;i<xy.length;i+=2){
                var point=new Pt(xy[i],xy[i+1]).minus(center);
                double axial=point.dot(axis);
                // Deep flexion needs a longer transition: a short angular
                // ramp reverses the inner edge as the sleeve folds over itself.
                double width=80-16*smooth((value-95)/48);
                double weight=sign>0?smooth(axial/width+.48):smooth((axial+20)/42);
                // Both meshes share the same bend at the split. The upper
                // and forearm regions return to their respective rigid bone.
                var adjusted=point.rotate(angle*(weight-(fore?1:0)));
                double strength=smooth((value-15)/115)*(1-smooth((point.length()-15)/34));
                var intoFold=axis.rotate(angle*.5).times((sign>0?-1.2:-2.3)*strength);
                if(fore)intoFold=intoFold.rotate(-angle);
                adjusted=adjusted.plus(intoFold);
                if(amount>0){
                    var forePoint=fore?adjusted:adjusted.rotate(-angle);
                    double compression=smooth((forePoint.dot(axis)+22)/132);
                    if(!fore)compression*=smooth((axial+32)/42);
                    var travel=cuffTravel(axis,amount*compression);
                    adjusted=adjusted.plus(fore?travel:travel.rotate(angle));
                }
                adjusted=adjusted.plus(center);
                if(sign>0&&!fore)
                    adjusted=adjusted.plus(elbowPositionOffset(value,amount).times(smooth((axial+97)/83)));
                if(amount>0)
                    adjusted=adjusted.plus(refineWaveSleeve(adjusted,fore,angle,value)
                        .times(amount*smooth((value-105)/32)));
                if(early>0)
                    adjusted=adjusted.plus(refineEarlyElbow(adjusted,center,axis,fore,angle,value)
                        .times(early));
                xy[i]=(float)adjusted.x;
                xy[i+1]=(float)adjusted.y;
            }
            form.setPositions(xy);
            form.setUpdated();
        }
        mesh.setMeshUpdatedFlag__testImpl();
    }

    static CModelSource readPsd(File file) throws Exception {
        var document=CPsdDocument.a.a(file,false,false);
        var image=new CLayeredImage(document,file,"瀬尾凪 原画v3 パーツ分け");
        return CEPsdImport_Import.a.a(image,file,a.values()[0],new GroupUndo("Import v3 PSD"));
    }

    static void atlas(CModelSource model,Collection<CArtMeshSource> list) {
        var sorted=list.stream().sorted(Comparator.comparingInt((CArtMeshSource m)->
            m.getTextureInputExtension().getModelImageInput().getModelImage().getHeight()).reversed()).toList();
        var manager=model.getTextureManager();
        var atlas=new CTextureAtlas(model,"瀬尾凪 2048",2048,2048);
        manager.addTextureAtlas(atlas,0);
        int x=5,y=5,row=0;
        for(var mesh:sorted){
            var extension=mesh.getTextureInputExtension();
            var image=extension.getModelImageInput().getModelImage();
            int w=image.getWidth()+10,h=image.getHeight()+10;
            if(x+w>2048){x=5;y+=row;row=0;}
            if(y+h>2048)throw new IllegalStateException("Atlas capacity at "+image.getName());
            var move=new CAffine(AffineTransform.getTranslateInstance(x,y));
            var entry=new CTextureAtlas.ModelImageEntry(atlas,image.getGuid(),move);
            atlas.getModelImages().add(entry);
            entry.setupWithModelImageLocalToAtlasTransform(move);
            var region=new CTextureInput_TextureAtlasRegion(extension,atlas);
            region.setAtlasLocalToCanvasTransform(entry.getAtlasLocalToCanvasTransform());
            extension.addTextureInput(region);
            extension.setCurrentTextureInputData(region);
            extension.updateArtMeshSourceUvs();
            x+=w;row=Math.max(row,h);
        }
        atlas.setDirty_cachedAtlasImage(true);
        atlas.updateTexture(true,false,null);
        manager.changeModelTextureInput_toAtlas();
    }

    static CArtMeshSource take(Map<String,CArtMeshSource> layers,String label){
        return Objects.requireNonNull(layers.remove(label),label);
    }

    static void setPalm(CArtMeshSource mesh,CParameterSource p,boolean open){
        var grid=mesh.getKeyformGridSource();
        for(float k:new float[]{0,.35f,.65f,1})grid.addKey(k,p.getGuid());
        for(var cell:grid.getKeyformsOnGrid()){
            boolean show=key(cell.a().a(),p)>=.5;
            var form=mesh.getKeyForm(cell.b());
            form.setOpacity(show==open?1:0);
            form.setUpdated();
        }
    }

    static CModelSource rig(File file) throws Exception {
        var model=readPsd(file);
        Map<String,CArtMeshSource> layers=new LinkedHashMap<>();
        for(var d:model.getAllDrawables())if(d instanceof CArtMeshSource m)layers.put(m.getLocalName(),m);
        if(layers.size()<40)throw new IllegalStateException("Layered PSD import was incomplete");
        atlas(model,layers.values());
        model.getRootParameterGroup().clear();
        model.getParameterSourceSet().clear();
        model.getParameterSourceSet().updateMap();
        var body=joint(model,null,new Pt(320,389),"Body","胴体の傾き",new float[]{-8,0,8},1);
        for(String side:List.of("R","L")){
            boolean right=side.equals("R");
            float sign=right?1:-1;
            String label=right?"右":"左";
            var shoulder=joint(model,body,right?new Pt(253,265):new Pt(386,264),
                               "Shoulder"+side,label+"肩",new float[]{-12,0,24,42},sign);
            var elbow=joint(model,shoulder,right?new Pt(229.91,387.32):new Pt(411,387),
                            "Elbow"+side,label+"ひじ",ELBOW_KEYS,sign);
            var wrist=joint(model,elbow,right?new Pt(202.44,523.64):new Pt(435,524),
                            "Wrist"+side,label+"手首",new float[]{-24,0,24},sign);
            CParameterSource perspective=null;
            CParameterSource earlyElbow=null;
            var cuff=take(layers,"Cuff_"+side);
            var cuffOverlap=take(layers,"ForeSleeve_CuffOverlap_"+side);
            if(right){
                perspective=parameter(model,"ParamNagiV4ForearmPerspective","右前腕の遠近",0,1);
                earlyElbow=parameter(model,"ParamNagiV6ElbowCloth","上げ始めの右ひじの布",0,1);
                var axis=wrist.canvas.minus(elbow.canvas).unit();
                fitRaisedElbow(shoulder,elbow,perspective);
                fitRaisedWrist(wrist,axis,perspective);
                fitCuff(cuff,elbow,axis,perspective);
                fitCuff(cuffOverlap,elbow,axis,perspective);
                innerCloth(take(layers,"ElbowInnerCloth_R"),elbow);
                shoulderCloth(take(layers,"Wave_ShoulderCloth_R"),shoulder,perspective);
            }else{
                attach(cuff,elbow);
                attach(cuffOverlap,elbow);
            }
            sleeve(take(layers,"UpperSleeve_"+side),shoulder,elbow,wrist,false,sign,perspective,earlyElbow);
            sleeve(take(layers,"ForeSleeve_"+side),elbow,elbow,wrist,true,sign,perspective,earlyElbow);
            sleeve(take(layers,"ForeSleeve_ElbowOverlap_"+side),elbow,elbow,wrist,true,sign,perspective,earlyElbow);
            attach(take(layers,"WristSkin_UnderCuff_"+side),wrist);
            for(var name:List.of("UpperArmSkin_UnderSleeve_","ForearmSkin_UnderSleeve_")){
                var mesh=take(layers,name+side);
                attach(mesh,name.startsWith("Upper")?shoulder:elbow);
                // Keep the editable skin ArtMesh available underneath the
                // cloth without drawing it through the inside elbow fold.
                for(var form:mesh.getKeyforms()){ form.setOpacity(0);form.setUpdated(); }
            }
            var hand=take(layers,"Hand_"+side);
            attach(hand,wrist);
            if(right && layers.containsKey("Wave_Hand_R")){
                var open=take(layers,"Wave_Hand_R");
                attach(open,wrist);
                var palm=parameter(model,"ParamNagiV3PalmR","右手のひら",0,1);
                setPalm(hand,palm,false);
                setPalm(open,palm,true);
            }
        }
        for(var e:layers.entrySet())if(!e.getKey().equals("LegsAndShoes"))attach(e.getValue(),body);
        model.setName(NAME);
        model.updateVisibleAndLockHierarchy();
        model.updateModelInstances();
        model.updateParamInstance(false);
        return model;
    }

    static void previewExport(CModelSource model,Path out) throws Exception {
        var options=new CModelExportSettingDialogData();
        options.setup(model);
        var settings=options.toMocSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(320);settings.setOriginY(512);settings.setPixelsPerUnit(640);
        settings.setExportInvisibleArtMesh(true);
        var exporter=new x();
        exporter.a(settings);
        var data=exporter.a(model,null);
        byte[] raw=new byte[data.a().size()];
        for(int i=0;i<raw.length;i++)raw[i]=data.a().get(i);
        Files.write(out.resolve("greeting.moc3"),raw);
        for(int i=0;i<data.b().size();i++){
            try(var stream=Files.newOutputStream(out.resolve("texture_"+i+".png"))){
                data.b().get(i).getImage().writeImageAsPng(stream);
            }
        }
    }

    static void project(CModelSource model,File modelFile,File output,File motion,int end) throws Exception {
        var animation=new CAnimation("瀬尾凪 あいさつ");
        animation.setFile(output);
        animation.setHideAbsolutePathIfLinkError(true);
        animation.setTargetVersion(CETargetVersion.Animation.FOR_MOVIE);
        var track=animation.createNewSceneWithModel(model,modelFile,end+1,60,"あいさつ").getSecond();
        var scene=animation.getCurrentScene();
        if(!animation.getScenes().contains(scene))animation.addScene(scene);
        scene.setTargetVersion(CETargetVersion.Animation.FOR_MOVIE);
        var callbackClass=Class.forName("com.live2d.cubism.doc.modeling.ui.viewerForOriginalWorkflow.b.a");
        var callback=Proxy.newProxyInstance(callbackClass.getClassLoader(),new Class<?>[]{callbackClass},(obj,m,arg)->{
            if(m.getReturnType()==boolean.class)return true;
            throw new IllegalArgumentException("Motion message: "+arg[0]);
        });
        if(s.class.getMethod("a",ICMvTrack_Source.class,File.class,boolean.class,callbackClass)
                .invoke(s.a,track,motion,false,callback)==null) throw new IllegalStateException("Motion import failed");
        var info=scene.getMovieInfo();
        info.setWidth(640);info.setHeight(1024);
        scene.getCanvas().setPixelSize(640,1024);
        info.setDuration(end);info.setWorkspaceStart(0);info.setWorkspaceEnd(end);info.setLoopMotion(false);
        track.setDuration(end+1);
        scene.setExportMotionFile(true);
        if(!animation.saveAnimation(output,false)) throw new IllegalStateException("CAN3 save failed");
    }

    public static void main(String[] args){
        try{
            com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
            var model=rig(new File(args[0]));
            var modelFile=new File(args[1]).getCanonicalFile();
            if(!model.saveModel(modelFile,false))throw new IllegalStateException("CMO3 save failed");
            var reloaded=CModelSource.Companion.a(modelFile,false);
            for(var d:reloaded.getAllDeformers()){
                var parent=d.getTargetDeformerSource();
                System.out.println(d.getId()+" <- "+(parent==null?"root":parent.getId()));
            }
            previewExport(reloaded,Path.of(args[4]));
            project(reloaded,modelFile,new File(args[2]).getCanonicalFile(),new File(args[3]),162);
            System.exit(0);
        }catch(Throwable error){
            error.printStackTrace();
            System.exit(1);
        }
    }
}
