package sumire.v2;

import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.interpolator.*;
import com.live2d.cubism.doc.model.param.CParameterSource;
import com.live2d.cubism.doc.model.texture.modelImage.CModelImage;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.doc.CoordType;
import com.live2d.graphics.CImageResource;
import com.live2d.graphics3d.editableMesh.*;
import com.live2d.type.*;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

public final class BuildFullBody {
    static final String NAME="sumire-3d-bone-v2";
    static final CoordType CANVAS=new CoordType("Canvas"), LOCAL=new CoordType("DeformerLocal");
    static Path artDirectory;
    static final List<Float> WEIGHT=List.of(-1f,-.5f,0f,.5f,1f);
    static final List<Float> BOW=List.of(0f,.2f,.4f,.6f,.8f,1f);
    static final List<Float> PRESENT=List.of(0f,.2f,.4f,.53f,.62f,.74f,.86f,1f);
    final CModelSource model=new CModelSource(NAME,false);
    final Map<String,Warp> warps=new LinkedHashMap<>();
    final List<CTextureAtlas> pages=new ArrayList<>();
    final ArrayList<String> tree=new ArrayList<>(List.of("id,type,parent,channels"));
    final Map<String,float[]> headVisibility=new HashMap<>();
    final Map<String,float[]> palmVisibility=new HashMap<>();
    final Map<String,int[]> recutSampling=new HashMap<>();
    final Map<String,JointControl> jointControls=new LinkedHashMap<>();
    final Map<String,FingerShape> fingers=new HashMap<>();
    CParameterSource weight,bow,rise,present;
    int tx=2048,ty=2048,row=0;
    record Sprite(String name,float x,float y,float scale,int w,int h,int imageX,int imageY) {}
    record Warp(CDeformerGuid guid,float x,float y,float w,float h) {}
    record Pose(int weight,int bow,int present,float x,float y,float angle,float[] xy) {}
    record Group(String id,float x,float y,float w,float h,boolean pivot,int n,List<Pose> poses) {}
    record KeyIndex(int weight,int bow,int present) {}
    record Anchor(KeyIndex key,float x,float y,float localX,float localY) {}
    record JointControl(CDeformerGuid guid,Map<KeyIndex,Anchor> anchors) {}
    record FingerShape(CParameterSource parameter,float degrees,float rootX,float rootY,float tipX,float tipY) {}

    CParameterSource parameter(String id,String label,float lo,float hi) {
        var set=model.getParameterSourceSet();
        var p=new CParameterSource(new CParameterId(id),label,lo,hi,0,"",
            new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
        set.add(p,set.getGuidMap().size());
        return p;
    }
    KeyformBindingSource binding(KeyformGridSource grid,CParameterSource p,List<Float> keys) {
        var bind=new KeyformBindingSource(grid);
        bind.setParameterGuid(p.getGuid());
        bind.setKeys(new ArrayList<>(keys));
        bind.setInterpolationType(InterpolationType.LINEAR);
        grid.getKeyformBindings().add(bind);
        return bind;
    }
    KeyformGridAccessKey key(KeyformBindingSource w,KeyformBindingSource b,KeyformBindingSource p,Pose pose) {
        var coords=new ArrayList<>(List.of(new KeyOnParameter(w,pose.weight),new KeyOnParameter(b,pose.bow)));
        if(p!=null)coords.add(new KeyOnParameter(p,pose.present));
        return new KeyformGridAccessKey(coords);
    }
    void addJointControl(String side,String name,String parent,CParameterSource control,List<Anchor> anchors,float range) {
        String id=name+side+"Joint";
        var joint=new CRotationDeformerSource(model);
        joint.setId(new CDeformerId(id));joint.setLocalName(id);joint.setVisible(true);
        joint.setHandleLengthOnCanvas(32);joint.setCircleRadiusOnCanvas(6);
        if(parent!=null)joint.setTargetDeformerGuid(jointControls.get(parent).guid);
        var grid=new KeyformGridSource(joint);
        joint.setKeyformGridSource(grid);
        joint.getKeyforms().clear();
        var wb=binding(grid,weight,WEIGHT);
        var bb=binding(grid,bow,BOW);
        var pb=side.equals("R")?binding(grid,present,PRESENT):null;
        var rb=binding(grid,control,List.of(-1f,0f,1f));
        var lookup=new HashMap<KeyIndex,Anchor>();
        for(int i=0;i<3;i++)for(var a:anchors) {
            var key=a.key;
            var coords=new ArrayList<>(List.of(new KeyOnParameter(wb,key.weight),new KeyOnParameter(bb,key.bow)));
            if(pb!=null)coords.add(new KeyOnParameter(pb,key.present));
            coords.add(new KeyOnParameter(rb,i));
            var form=new CRotationDeformerForm(joint,null,parent==null?CANVAS:LOCAL);
            form.setOriginX(a.localX);form.setOriginY(a.localY);
            form.setAngle(range*(i-1));form.setScale(1);
            joint.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(new KeyformGridAccessKey(coords),form.getGuid()));
            lookup.put(key,a);
        }
        var root=model.getRootPart();
        root.addChild(joint,root.getChildren().size());
        joint.setUpdatedFlag();
        jointControls.put(id,new JointControl(joint.getGuid(),lookup));
        tree.add(id+",rotation,"+(parent==null?"root":parent)+","+control.getId());
    }
    void addArmControls(Path path)throws Exception {
        var anchors=new HashMap<String,List<Anchor>>();
        for(String row:Files.readAllLines(path)) {
            String[] s=row.split(",");
            var key=new KeyIndex(Integer.parseInt(s[1]),Integer.parseInt(s[2]),Integer.parseInt(s[3]));
            anchors.computeIfAbsent(s[0],k->new ArrayList<>()).add(new Anchor(key,
                Float.parseFloat(s[4]),Float.parseFloat(s[5]),Float.parseFloat(s[6]),Float.parseFloat(s[7])));
        }
        for(var list:anchors.values())list.sort(Comparator.comparingInt((Anchor a)->a.key.present)
            .thenComparingInt(a->a.key.bow).thenComparingInt(a->a.key.weight));
        for(String side:List.of("R","L")) {
            String label=side.equals("R")?"右":"左";
            addJointControl(side,"UpperArm",null,parameter("ParamUpperArm"+side,label+"上腕",-1,1),
                            anchors.get("UpperArm"+side),7);
            addJointControl(side,"Forearm","UpperArm"+side+"Joint",parameter("ParamForearm"+side,label+"前腕",-1,1),
                            anchors.get("Forearm"+side),8);
            addJointControl(side,"Wrist","Forearm"+side+"Joint",parameter("ParamWrist"+side,label+"手首",-1,1),
                            anchors.get("Wrist"+side),10);
            addJointControl(side,"Fingers","Wrist"+side+"Joint",parameter("ParamFingerCurl"+side,label+"指先",-1,1),
                            anchors.get("Fingers"+side),8);
        }
    }
    void addGroup(Group group,String parent) {
        var root=model.getRootPart();
        var joint=parent==null?null:jointControls.get(parent);
        boolean palms=group.poses.stream().anyMatch(p->p.present>0);
        String channels="WeightShift+GestureBow"+(palms?"+GesturePresent":"");
        CRotationDeformerSource pivot=null;
        if(group.pivot) {
            String id=group.id+"Pivot";
            pivot=new CRotationDeformerSource(model);
            pivot.setId(new CDeformerId(id));pivot.setLocalName(id);pivot.setVisible(true);
            if(joint!=null)pivot.setTargetDeformerGuid(joint.guid);
            pivot.setHandleLengthOnCanvas(36);pivot.setCircleRadiusOnCanvas(8);
            var grid=new KeyformGridSource(pivot);
            pivot.setKeyformGridSource(grid);pivot.getKeyforms().clear();
            var wb=binding(grid,weight,WEIGHT);
            var bb=binding(grid,bow,BOW);
            var pb=palms?binding(grid,present,PRESENT):null;
            for(var pose:group.poses) {
                var form=new CRotationDeformerForm(pivot,null,joint==null?CANVAS:LOCAL);
                var anchor=joint==null?null:joint.anchors.get(new KeyIndex(pose.weight,pose.bow,pose.present));
                form.setOriginX(pose.x-(anchor==null?0:anchor.x));
                form.setOriginY(pose.y-(anchor==null?0:anchor.y));
                form.setAngle(pose.angle);form.setScale(1);
                pivot.getKeyforms().add(form);
                grid.getKeyformsOnGrid().add(new KeyformOnGrid(key(wb,bb,pb,pose),form.getGuid()));
            }
            root.addChild(pivot,root.getChildren().size());
            pivot.setUpdatedFlag();
            tree.add(id+",rotation,"+(parent==null?"root":parent)+","+channels);
        }
        var d=new CWarpDeformerSource(model);
        d.setId(new CDeformerId(group.id));d.setLocalName(group.id);d.setRow(group.n);d.setCol(group.n);
        if(pivot!=null)d.setTargetDeformerGuid(pivot.getGuid());
        model.getDeformerSourceSet().add(d,model.getDeformerSourceSet().getSources().size());
        root.addChild(d,root.getChildren().size());
        var grid=new KeyformGridSource(d);
        d.setKeyformGridSource(grid);d.getKeyforms().clear();
        var wb=binding(grid,weight,WEIGHT);
        var bb=binding(grid,bow,BOW);
        var pb=palms?binding(grid,present,PRESENT):null;
        for(var pose:group.poses) {
            var form=new CWarpDeformerForm(d,null,pivot==null?CANVAS:LOCAL);
            float[] xy=pose.xy.clone();
            if(pivot!=null) {
                double a=Math.toRadians(pose.angle),c=Math.cos(a),s=Math.sin(a);
                for(int i=0;i<xy.length;i+=2) {
                    float x=xy[i]-pose.x,y=xy[i+1]-pose.y;
                    xy[i]=(float)(c*x+s*y);xy[i+1]=(float)(-s*x+c*y);
                }
            }
            form.setPositions(xy);form.setOpacity(1);
            d.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(key(wb,bb,pb,pose),form.getGuid()));
        }
        d.setUpdatedFlag();
        warps.put(group.id,new Warp(d.getGuid(),group.x,group.y,group.w,group.h));
        tree.add(group.id+",warp,"+(pivot==null?"root":group.id+"Pivot")+","+channels);
    }
    void addArmGroups(Group source) {
        String id=source.id;
        String side=id.substring(id.length()-1);
        if(id.startsWith("Arm")) {
            addGroup(source,"UpperArm"+side+"Joint");
            addGroup(new Group("Forearm"+side,source.x,source.y,source.w,source.h,
                source.pivot,source.n,source.poses),"Forearm"+side+"Joint");
        } else if(id.startsWith("Cuff")) {
            addGroup(source,"Forearm"+side+"Joint");
        } else {
            addGroup(source,"Wrist"+side+"Joint");
            addGroup(new Group("Fingertip"+side,source.x,source.y,source.w,source.h,
                source.pivot,source.n,source.poses),"Fingers"+side+"Joint");
        }
    }
    float[] points(float l,float t,float w,float h,int rows,int cols) {
        float[] result=new float[2*(rows+1)*(cols+1)];
        for(int y=0;y<=rows;y++)for(int x=0;x<=cols;x++){
            int i=2*(y*(cols+1)+x);
            result[i]=l+w*x/cols;result[i+1]=t+h*y/rows;
        }
        return result;
    }
    String visibilityOwner(String id) {
        if(id.startsWith("HairShell"))return id.substring("HairShell".length());
        if(id.startsWith("Digits"))return id.substring("Digits".length());
        if(id.startsWith("Finger")&&id.contains("Hand"))return id.substring(id.indexOf("Hand"));
        return id;
    }
    void fingerForms(CArtMeshSource mesh,KeyformGridSource grid,FingerShape digit,Warp warp,float[] neutral) {
        for(float key:new float[]{-1f,0f,1f})grid.addKey(key,digit.parameter.getGuid());
        double dx=digit.tipX-digit.rootX,dy=digit.tipY-digit.rootY,length=Math.hypot(dx,dy);
        for(var cell:grid.getKeyformsOnGrid()) {
            var coords=cell.a().a();
            float value=coords.get(coords.size()-1).getValue();
            if(value==0)continue;
            float[] result=neutral.clone();
            for(int i=0;i<result.length;i+=2) {
                double x=neutral[i]*warp.w+warp.x-digit.rootX;
                double y=neutral[i+1]*warp.h+warp.y-digit.rootY;
                double progress=Math.min(1,Math.max(0,(x*dx+y*dy)/length/13));
                double influence=progress*progress*(3-2*progress);
                double a=Math.toRadians(digit.degrees*value*influence);
                double c=Math.cos(a),s=Math.sin(a);
                result[i]=(float)((digit.rootX+c*x-s*y-warp.x)/warp.w);
                result[i+1]=(float)((digit.rootY+s*x+c*y-warp.y)/warp.h);
            }
            mesh.getKeyForm(cell.b()).setPositions(result);
        }
    }
    void opacity(CArtMeshSource mesh,KeyformGridSource grid,String mode) {
        String id=visibilityOwner(mesh.getId().toString());
        boolean hand=palmVisibility.containsKey(id);
        if(mode.equals("normal")&&!hand)return;
        if(mode.equals("shade")) {
            grid.addKey(0f,bow.getGuid());
            grid.addKey(.35f,bow.getGuid());
            grid.addKey(1f,bow.getGuid());
            for(var cell:grid.getKeyformsOnGrid())
                mesh.getKeyForm(cell.b()).setOpacity(cell.a().a().get(0).getValue()==1f?1f:0f);
            return;
        }
        float[] range=Objects.requireNonNull((hand?palmVisibility:headVisibility).get(id));
        float enter=range[0],exit=range[1],edge=.0011f;
        var keys=new TreeMap<Float,Float>();
        keys.put(0f,enter==0?1f:0f);
        keys.put(1f,exit==1?1f:0f);
        // Leave one full-opacity head at the handoff and keep the overlap subframe-short.
        if(enter>0){keys.put(enter-edge,0f);keys.put(enter,1f);}
        if(exit<1){keys.put(exit,1f);keys.put(exit+edge,0f);}
        for(float k:keys.keySet())grid.addKey(k,(hand?present:bow).getGuid());
        boolean direction=mode.equals("entry")||mode.equals("rise");
        if(direction) {
            grid.addKey(0f,rise.getGuid());
            grid.addKey(1f,rise.getGuid());
        }
        for(var cell:grid.getKeyformsOnGrid()) {
            var coords=cell.a().a();
            float alpha=keys.get(coords.get(0).getValue());
            if(direction && (coords.get(1).getValue()==1f)!=mode.equals("rise"))alpha=0f;
            mesh.getKeyForm(cell.b()).setOpacity(alpha);
        }
    }
    void layer(String[] a)throws Exception {
        String id=a[0], target=a[1],mode=a[3];
        int draw=Integer.parseInt(a[2]),imageX=Integer.parseInt(a[4]),imageY=Integer.parseInt(a[5]);
        int[] bounds=recutSampling.getOrDefault(id,new int[]{imageX,imageY,Integer.parseInt(a[6]),Integer.parseInt(a[7])});
        int x=bounds[0],y=bounds[1],w=bounds[2]-x,h=bounds[3]-y;
        if(tx+w>2040){tx=5;ty+=row+8;row=0;}
        if(ty+h>2040){
            var atlas=new CTextureAtlas(model,"Sumire v2 original / "+(pages.size()+1),2048,2048);
            model.getTextureManager().addTextureAtlas(atlas,pages.size());pages.add(atlas);
            tx=ty=5;row=0;
        }
        int rows=Math.max(2,h/9),cols=Math.max(2,w/9);
        var xy=points(x,y,w,h,rows,cols);
        // The two cutouts use the original mesh sampling and transparent
        // padding, so corresponding seam vertices deform together.
        var mesh=sprite(model,pages.get(pages.size()-1),
            new Sprite(id,x,y,1,w,h,imageX-x,imageY-y),tx,ty,rows,cols,xy);
        tx+=w+8;row=Math.max(row,h);
        Warp warp=warps.get(target);
        var coord=warp==null?CANVAS:LOCAL;
        if(warp!=null) {
            mesh.setTargetDeformerGuid(warp.guid);
            for(int i=0;i<xy.length;i+=2){xy[i]=(xy[i]-warp.x)/warp.w;xy[i+1]=(xy[i+1]-warp.y)/warp.h;}
        }
        var grid=new KeyformGridSource(mesh);
        mesh.setKeyformGridSource(grid);
        var form=new CArtMeshForm(mesh,draw,1,xy,coord);
        mesh.getKeyforms().clear();mesh.getKeyforms().add(form);grid.setInitialKeyform(form.getGuid());
        opacity(mesh,grid,mode);
        var finger=fingers.get(id);
        if(finger!=null)fingerForms(mesh,grid,finger,Objects.requireNonNull(warp),xy);
        mesh.setMeshUpdatedFlag__testImpl();
        boolean direction=mode.equals("entry")||mode.equals("rise");
        String channel=visibilityOwner(id).equals("HandR")||mode.equals("palm")?"GesturePresent":
            mode.equals("normal")?"":"GestureBow"+(direction?"+BowRise":"");
        if(finger!=null)channel=(channel.isEmpty()?"":channel+"+")+finger.parameter.getId();
        tree.add(id+",mesh,"+target+","+channel);
    }
    void readProjection(Path path,Map<String,List<Pose>> poses,boolean palms)throws Exception {
        for(String line:Files.readAllLines(path)) {
            String[] a=line.split(",");
            int first=palms?4:3;
            float[] xy=new float[a.length-first-3];
            for(int i=0;i<xy.length;i++)xy[i]=Float.parseFloat(a[i+first+3]);
            poses.computeIfAbsent(a[0],k->new ArrayList<>()).add(new Pose(
                Integer.parseInt(a[1]),Integer.parseInt(a[2]),palms?Integer.parseInt(a[3]):0,
                Float.parseFloat(a[first]),Float.parseFloat(a[first+1]),Float.parseFloat(a[first+2]),xy));
        }
    }
    void build(Path work)throws Exception {
        artDirectory=work.resolve("source/parts");
        model.getCanvas().setPixelSize(512,1024);
        weight=parameter("ParamWeightShift","左右重心",-1,1);
        bow=parameter("ParamGestureBow","腰からのおじぎ",0,1);
        rise=parameter("ParamBowRise","おじぎから起き上がる",0,1);
        present=parameter("ParamGesturePresent","右手で紹介",0,1);
        addArmControls(work.resolve("source/arm-joint-anchors.csv"));
        var fingerParams=new HashMap<String,CParameterSource>();
        for(String line:Files.readAllLines(artDirectory.resolve("individual-fingers.csv"))) {
            String[] a=line.split(",");
            var input=fingerParams.computeIfAbsent(a[1],k->parameter(k,k,-1,1));
            float degrees=Float.parseFloat(a[3])*(a[2].equals("R")?-1:1);
            fingers.put(a[0],new FingerShape(input,degrees,Float.parseFloat(a[4]),Float.parseFloat(a[5]),
                                            Float.parseFloat(a[6]),Float.parseFloat(a[7])));
        }
        var poses=new LinkedHashMap<String,List<Pose>>();
        readProjection(work.resolve("source/projection.csv"),poses,false);
        readProjection(work.resolve("source/palm-projection.csv"),poses,true);
        var keyOrder=Comparator.comparingInt(Pose::present).thenComparingInt(Pose::bow).thenComparingInt(Pose::weight);
        for(var keys:poses.values())keys.sort(keyOrder);
        for(String line:Files.readAllLines(work.resolve("source/groups.csv"))) {
            var a=line.split(",");
            var group=new Group(a[0],Float.parseFloat(a[1]),Float.parseFloat(a[2]),
                Float.parseFloat(a[3]),Float.parseFloat(a[4]),a[5].equals("1"),Integer.parseInt(a[6]),poses.get(a[0]));
            if(Set.of("ArmR","ArmL","CuffR","CuffL","HandR","HandL").contains(group.id))addArmGroups(group);
            else addGroup(group,null);
        }
        for(String line:Files.readAllLines(artDirectory.resolve("bow-head-visibility.csv"))){
            String[] a=line.split(",");headVisibility.put(a[0],new float[]{Float.parseFloat(a[1]),Float.parseFloat(a[2])});
        }
        for(String line:Files.readAllLines(artDirectory.resolve("palm-visibility.csv"))){
            String[] a=line.split(",");palmVisibility.put(a[0],new float[]{Float.parseFloat(a[1]),Float.parseFloat(a[2])});
        }
        for(String line:Files.readAllLines(artDirectory.resolve("bone-recut-sampling.csv"))) {
            String[] a=line.split(",");
            recutSampling.put(a[0],Arrays.stream(a,1,5).mapToInt(Integer::parseInt).toArray());
        }
        for(String line:Files.readAllLines(artDirectory.resolve("layers.csv")))layer(line.split(","));
        Files.writeString(work.resolve("verification/implemented-tree.csv"),String.join("\n",tree)+"\n");
        var progress=Class.forName("com.live2d.util.a.a");
        var neutral=progress.getMethod("e").invoke(null);
        for(var atlas:pages)atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress)
            .invoke(atlas,true,true,neutral);
        model.updateModelInstances();
        File file=work.resolve("source/"+NAME+".cmo3").toFile();
        if(!model.saveModel(file,false))throw new IllegalStateException("CMO3 save failed");
        var reopened=CModelSource.Companion.a(file,false);
        var options=new CModelExportSettingDialogData();options.setup(reopened);
        var settings=options.toMocSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(256);settings.setOriginY(512);settings.setPixelsPerUnit(512);
        settings.setExportInvisibleArtMesh(true);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();exporter.a(settings);
        var export=exporter.a(reopened,null);
        byte[] moc=new byte[export.a().size()];
        for(int i=0;i<moc.length;i++)moc[i]=export.a().get(i);
        Files.write(work.resolve("runtime/"+NAME+".moc3"),moc);
        for(int i=0;i<export.b().size();i++)try(var stream=Files.newOutputStream(work.resolve("runtime/texture_"+i+".png"))){
            export.b().get(i).getImage().writeImageAsPng(stream);
        }
        System.out.println("Reopened CMO3: "+reopened.getAllDeformers().size()+" deformers, "+reopened.getAllDrawables().size()+" meshes");
    }
    public static void main(String[] args) {
        try{new BuildFullBody().build(Path.of(args[0]));System.exit(0);}
        catch(Throwable error){error.printStackTrace();System.exit(1);}
    }
    static CArtMeshSource sprite(CModelSource model,CTextureAtlas atlas,Sprite art,int tx,int ty,int rows,int cols,float[] artPoints) throws Exception {
        var loaded=ImageIO.read(artDirectory.resolve(art.name+".png").toFile());
        var buffered=new java.awt.image.BufferedImage(art.w,art.h,java.awt.image.BufferedImage.TYPE_INT_ARGB);
        var graphics=buffered.createGraphics();
        graphics.setComposite(java.awt.AlphaComposite.Src);
        graphics.drawImage(loaded,art.imageX,art.imageY,null);
        graphics.dispose();
        var image=CModelImage.Companion.a(model,art.name,new CImageResource(buffered,false),"折原すみれ 新規全身原画",new CModelImageGuid(UUID.randomUUID()));
        var entry=new CTextureAtlas.ModelImageEntry(atlas,image.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tx,ty)));
        atlas.getModelImages().add(entry);

        var mesh=new CArtMeshSource(model);
        mesh.setId(new CDrawableId(art.name));
        mesh.setLocalName(art.name);

        model.addParameterControllableSource(mesh);
        model.getRootPart().addChild(mesh,model.getRootPart().getChildren().size());
        var extension=new CTextureInputExtension(mesh);
        mesh.addExtension(extension,mesh.getExtensions().size());
        var input=new CTextureInput_ModelImage(extension,image);
        extension.addTextureInput(input);
        var region=new CTextureInput_TextureAtlasRegion(extension,atlas);
        var transform=new AffineTransform();
        transform.translate(art.x-tx*art.scale,art.y-ty*art.scale);
        transform.scale(art.scale,art.scale);
        region.setAtlasLocalToCanvasTransform(new CAffine(transform));
        extension.addTextureInput(region);
        extension.setCurrentTextureInputData(region);
        mesh.setVisible(true);
        mesh.setTextureState(com.live2d.cubism.doc.model.drawable.TextureState.TEXTURE_ATLAS);

        var pos=new float[(rows+1)*(cols+1)*2];
        var uvs=pos.clone();
        var edges=new GEditableMesh2();
        edges.setCoordType(CANVAS);
        edges.setUseDelaunayTriangulation(false);
        var tris=new ArrayList<Integer>();
        for(int row=0;row<=rows;row++)for(int col=0;col<=cols;col++){
            int at=row*(cols+1)+col;
            uvs[at*2]=artPoints[at*2];
            uvs[at*2+1]=artPoints[at*2+1];
            edges.addPoint(uvs[at*2],uvs[at*2+1],MPoint2.PointType.NORMAL,at+1);
            if(col>0)edges.addEdge(at-1,at,MEdge.EdgeType.USER_TRIANGULATION,false,false);
            if(row>0)edges.addEdge(at-cols-1,at,MEdge.EdgeType.USER_TRIANGULATION,false,false);
            if(row>0 && col>0){
                int top=at-cols-1, diagonal=top-1;
                edges.addEdge(diagonal,at,MEdge.EdgeType.USER_TRIANGULATION,false,false);
                tris.addAll(List.of(diagonal,at,top,diagonal,at-1,at));
            }
        }
        edges.setNextPointUid(pos.length/2+1);
        mesh.setEditableMesh(edges);
        mesh.setPositions(uvs.clone());
        mesh.setUvs(uvs);
        mesh.setIndices(tris.stream().mapToInt(Integer::intValue).toArray());
        return mesh;
    }
}
