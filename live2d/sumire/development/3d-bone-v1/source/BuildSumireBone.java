package sumire.bone;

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

public final class BuildSumireBone {
    static final String NAME = "sumire-3d-bone-v1";
    static final CoordType CANVAS = new CoordType("Canvas");
    static final CoordType LOCAL = new CoordType("DeformerLocal");
    final CModelSource model = new CModelSource(NAME, false);
    final Map<String,Joint> joints = new HashMap<>();
    final Map<Float,Bone> trajectory = new LinkedHashMap<>();
    final Map<String,Visibility> visibility = new HashMap<>();
    final List<String> tree = new ArrayList<>(List.of("type,id,parent,input"));
    CParameterSource present;
    CTextureAtlas atlas;
    static Path artDirectory;
    int atlasX=4,atlasY=4,atlasRow=0;

    record Joint(CDeformerGuid guid, float x, float y, float w, float h) {}
    record Bone(float shoulder,float elbow,float scale,float twist) {}
    record Visibility(float enter,float exit) {}
    record Sprite(String name,float x,float y,float scale,int w,int h) {}
    record Transform(float x,float y,float angle) {}
    interface Motion { Transform at(float value); }
    interface Shape { float[] at(float x,float y,float value); }

    CParameterSource parameter(String id,String label,float min,float max) {
        var set=model.getParameterSourceSet();
        var p=set.get(new CParameterId(id));
        if(p==null){
            p=new CParameterSource(new CParameterId(id),label,min,max,0,"",
                new CParameterGuid(UUID.randomUUID()), CParameterSource.Type.NORMAL);
            set.add(p,set.getGuidMap().size());
        } else {
            p.setMinValue(min);p.setMaxValue(max);p.setDefaultValue(0);
        }
        return p;
    }
    float[] local(String id,float x,float y) {
        var parent=joints.get(id);
        if(parent==null)return new float[]{x,y};
        return new float[]{(x-parent.x)/parent.w,(y-parent.y)/parent.h};
    }
    float value(KeyformOnGrid cell) { return cell.a().a().get(0).getValue(); }
    void rotate(String name,String parent,float x,float y,CParameterSource p,List<Float> keys,Motion motion) {
        var d=new CRotationDeformerSource(model);
        d.setId(new CDeformerId(name));d.setLocalName(name);d.setVisible(true);
        d.setHandleLengthOnCanvas(42);d.setCircleRadiusOnCanvas(8);
        if(joints.containsKey(parent))d.setTargetDeformerGuid(joints.get(parent).guid);
        var form=new CRotationDeformerForm(d,null,d.getCoordType());
        var xy=local(parent,x,y);
        form.setOriginX(xy[0]);form.setOriginY(xy[1]);form.setAngle(0);form.setScale(1);
        d.getKeyforms().add(form);
        var grid=d.getKeyformGridSource();grid.setInitialKeyform(form.getGuid());
        model.getRootPart().addChild(d,model.getRootPart().getChildren().size());
        for(float v:keys)grid.addKey(v,p.getGuid());
        for(var cell:grid.getKeyformsOnGrid()){
            var k=motion.at(value(cell));
            var f=d.getKeyForm(cell.b());xy=local(parent,x+k.x,y+k.y);
            f.setOriginX(xy[0]);f.setOriginY(xy[1]);f.setAngle(k.angle);f.setScale(1);f.setUpdated();
        }
        d.setUpdatedFlag();
        joints.put(name,new Joint(d.getGuid(),x,y,1,1));
        tree.add("rotation,"+name+","+parent+","+p.getId());
    }
    static float[] points(float l,float t,float w,float h,int rows,int cols) {
        float[] result=new float[2*(rows+1)*(cols+1)];
        for(int row=0;row<=rows;row++)for(int col=0;col<=cols;col++){
            int i=2*(row*(cols+1)+col);
            result[i]=l+w*col/cols;result[i+1]=t+h*row/rows;
        }
        return result;
    }
    void warp(String name,String parent,float x,float y,float w,float h,
              CParameterSource p,List<Float> keys,Shape shape) {
        int rows=8,cols=8;
        var d=new CWarpDeformerSource(model);
        d.setId(new CDeformerId(name));d.setLocalName(name);d.setRow(rows);d.setCol(cols);
        if(joints.containsKey(parent))d.setTargetDeformerGuid(joints.get(parent).guid);
        model.getDeformerSourceSet().add(d,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(d,model.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        var binding=new KeyformBindingSource(grid);
        binding.setParameterGuid(p.getGuid());binding.setKeys(new ArrayList<>(keys));
        binding.setInterpolationType(InterpolationType.LINEAR);grid.getKeyformBindings().add(binding);
        for(int index=0;index<keys.size();index++){
            var form=new CWarpDeformerForm(d,null,parent.equals("root")?CANVAS:LOCAL);
            var xy=points(x,y,w,h,rows,cols);
            for(int i=0;i<xy.length;i+=2){
                var at=shape.at(xy[i],xy[i+1],keys.get(index));var coord=local(parent,at[0],at[1]);
                xy[i]=coord[0];xy[i+1]=coord[1];
            }
            form.setPositions(xy);form.setOpacity(1);d.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(new KeyformGridAccessKey(
                List.of(new KeyOnParameter(binding,index))),form.getGuid()));
        }
        d.setUpdatedFlag();
        joints.put(name,new Joint(d.getGuid(),x,y,w,h));
        tree.add("warp,"+name+","+parent+","+p.getId());
    }
    float clamp(float n){return Math.max(0,Math.min(1,n));}

    float[] bendSleeve(float x,float y,float ex,float ey,float vx,float vy,Bone bone) {
        if(bone.elbow==0)return new float[]{x,y};
        double length=Math.hypot(vx,vy);
        double ux=vx/length,uy=vy/length,nx=-uy,ny=ux;
        double along=(x-ex)*ux+(y-ey)*uy,cross=(x-ex)*nx+(y-ey)*ny;
        double theta=Math.toRadians(bone.elbow),cos=Math.cos(theta),sin=Math.sin(theta);
        double radius=42;
        double trim=radius*Math.tan(theta/2);
        if(along<=-trim)return new float[]{x,y};
        double slope=bone.scale;
        if(along>=trim/slope){
            // Cuff remains on ForearmVolumeR. Match that transform in the overlap.
            double projected=along/length;
            double width=Math.sin(Math.toRadians(bone.twist))*.11;
            double taper=clamp((float)projected*2)*clamp((float)((1.2-projected)*3));
            double flex=cross*(1+width*taper);
            double px=slope*along*ux+flex*nx,py=slope*along*uy+flex*ny;
            return new float[]{ex+(float)(px*cos-py*sin),ey+(float)(px*sin+py*cos)};
        }
        // Fillet the sleeve through the elbow. The inner and outer edges are
        // offsets of the same circular centerline, with no pivot at the cut.
        double t=(along+trim)/(trim+trim/slope);
        double a=t*theta,sa=Math.sin(a),ca=Math.cos(a);
        double du=-trim+(radius-cross)*sa,dn=radius-(radius-cross)*ca;
        return new float[]{ex+(float)(du*ux+dn*nx),ey+(float)(du*uy+dn*ny)};
    }

    void rig(Path work)throws Exception {
        var jointsCsv=Files.readAllLines(work.resolve("verification/joints.csv"));
        Map<String,float[]> landmarks=new HashMap<>();
        for(String line:jointsCsv){
            var a=line.split(",");
            if(a[0].equals("front"))landmarks.put(a[1],new float[]{Float.parseFloat(a[2]),Float.parseFloat(a[3])});
        }
        float[] s=landmarks.get("shoulder_R"),e=landmarks.get("elbow_R"),
                w=landmarks.get("wrist_R"),n=landmarks.get("neck");
        for(String line:Files.readAllLines(work.resolve("verification/palm-bone-keys.csv")).stream().skip(1).toList()){
            var a=line.split(",");
            trajectory.put(Float.parseFloat(a[0]),new Bone(Float.parseFloat(a[8]),Float.parseFloat(a[9]),
                Float.parseFloat(a[10]),Float.parseFloat(a[11])));
        }
        var keys=new ArrayList<>(trajectory.keySet());
        var breathe=parameter("ParamBreath","呼吸",0,1);
        var pitch=parameter("ParamAngleY","顔の上下",-10,10);
        var roll=parameter("ParamAngleZ","顔の傾き",-8,8);
        present=parameter("ParamGesturePresent","右手の掌返し",0,1);
        var pitchKeys=List.of(-10f,0f,10f);
        warp("Chest","root",52,144,408,408,breathe,List.of(0f,1f),(x,y,v)->{
            float influence=clamp((414-y)/160);
            return new float[]{x+(x-256)*v*influence*.007f,y-v*2.6f*influence};
        });
        rotate("HeadRoll","Chest",n[0],n[1],roll,List.of(-8f,0f,8f),v->new Transform(0,0,v));
        warp("FaceXY","HeadRoll",138,6,240,207,pitch,pitchKeys,(x,y,v)->{
            float blend=clamp((183-y)/82);
            return new float[]{x+(x-256)*Math.abs(v)*.0015f*blend,y-v*.53f*blend};
        });
        warp("Throat","Chest",220,143,76,81,pitch,pitchKeys,(x,y,v)->
            new float[]{x,y-v*.24f*clamp((208-y)/35)});
        rotate("ArmR","Chest",s[0],s[1],present,keys,v->new Transform(0,0,trajectory.get(v).shoulder));
        rotate("ElbowR","ArmR",e[0],e[1],present,keys,v->new Transform(0,0,trajectory.get(v).elbow));
        float vx=w[0]-e[0],vy=w[1]-e[1],length2=vx*vx+vy*vy;
        warp("SleeveJoinR","ArmR",90,201,130,245,present,keys,(x,y,v)->
            bendSleeve(x,y,e[0],e[1],vx,vy,trajectory.get(v)));
        warp("ForearmVolumeR","ElbowR",84,316,104,151,present,keys,(x,y,v)->{
            var bone=trajectory.get(v);
            float projected=((x-e[0])*vx+(y-e[1])*vy)/length2;
            float axial=(bone.scale-1)*projected;
            float cross=((x-e[0])*vy-(y-e[1])*vx)/(float)Math.sqrt(length2);
            float width=(float)Math.sin(Math.toRadians(bone.twist))*.11f;
            float taper=clamp(projected*2)*clamp((1.2f-projected)*3);
            return new float[]{x+axial*vx+cross*width*taper*vy/(float)Math.sqrt(length2),
                y+axial*vy-cross*width*taper*vx/(float)Math.sqrt(length2)};
        });
        rotate("WristR","ElbowR",w[0],w[1],present,keys,v->{
            var b=trajectory.get(v);
            return new Transform(vx*(b.scale-1),vy*(b.scale-1),-9*v);
        });
        warp("PalmPlaneR","WristR",24,400,117,141,present,keys,(x,y,v)->{
            float a=clamp(((x-w[0])*vx+(y-w[1])*vy)/length2*2);
            float narrow=(v>0?(float)Math.sin(Math.PI*v):0)*.12f;
            return new float[]{x+(w[0]-x)*a*narrow,y-a*3*v};
        });
    }

    void setHandVisibility(CArtMeshSource mesh,KeyformGridSource grid,Visibility pose) {
        // Delay the outgoing fade until the entering drawing reaches full opacity.
        final float edge=.004f;
        var points=new TreeMap<Float,Float>();
        points.put(0f,pose.enter==0?1f:0f);
        points.put(1f,pose.exit==1?1f:0f);
        if(pose.enter>0){
            points.put(pose.enter-edge,0f);
            points.put(pose.enter,1f);
        }
        if(pose.exit<1){
            points.put(pose.exit,1f);
            points.put(pose.exit+edge,0f);
        }
        for(float key:points.keySet())grid.addKey(key,present.getGuid());
        for(var cell:grid.getKeyformsOnGrid())mesh.getKeyForm(cell.b()).setOpacity(points.get(value(cell)));
    }
    void layer(String[] row) throws Exception {
        String id=row[0],target=row[1];
        int order=Integer.parseInt(row[2]),x=Integer.parseInt(row[3]),y=Integer.parseInt(row[4]);
        int w=Integer.parseInt(row[5])-x,h=Integer.parseInt(row[6])-y;
        int rows=Math.max(2,h/12),cols=Math.max(2,w/12);
        if(atlasX+w>2044){atlasX=4;atlasY+=atlasRow+8;atlasRow=0;}
        if(atlasY+h>2044)throw new IllegalStateException("Atlas capacity");
        var coords=points(x,y,w,h,rows,cols);
        var mesh=sprite(model,atlas,new Sprite(id,x,y,1,w,h),atlasX,atlasY,rows,cols,coords);
        atlasX+=w+8;atlasRow=Math.max(atlasRow,h);
        if(joints.containsKey(target))mesh.setTargetDeformerGuid(joints.get(target).guid);
        var formPoints=coords.clone();
        for(int i=0;i<formPoints.length;i+=2){
            var q=local(target,coords[i],coords[i+1]);formPoints[i]=q[0];formPoints[i+1]=q[1];
        }
        var grid=new KeyformGridSource(mesh);mesh.setKeyformGridSource(grid);
        var coord=target.equals("root")?CANVAS:LOCAL;
        var base=new CArtMeshForm(mesh,order,1,formPoints,coord);
        mesh.getKeyforms().clear();mesh.getKeyforms().add(base);grid.setInitialKeyform(base.getGuid());
        if(id.startsWith("Hand"))setHandVisibility(mesh,grid,Objects.requireNonNull(visibility.get(id),id));
        mesh.setMeshUpdatedFlag__testImpl();
        tree.add("mesh,"+id+","+target+","+(id.startsWith("Hand")?present.getId():""));
    }

    void run(Path work) throws Exception {
        artDirectory=work.resolve("source/parts");
        model.getCanvas().setPixelSize(512,1024);
        atlas=new CTextureAtlas(model,"Sumire original prototype",2048,2048);
        model.getTextureManager().addTextureAtlas(atlas,0);
        rig(work);
        for(String line:Files.readAllLines(work.resolve("source/parts/hand-visibility.csv")).stream().skip(1).toList()){
            String[] item=line.split(",");
            visibility.put(item[0],new Visibility(Float.parseFloat(item[2]),Float.parseFloat(item[3])));
        }
        for(String line:Files.readAllLines(work.resolve("source/parts/layers.csv")))layer(line.split(","));
        Files.writeString(work.resolve("verification/deformer-tree.csv"),String.join("\n",tree)+"\n");
        var progress=Class.forName("com.live2d.util.a.a");
        var neutral=progress.getMethod("e").invoke(null);
        atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(atlas,true,true,neutral);
        model.updateModelInstances();
        File file=work.resolve("source/"+NAME+".cmo3").toFile();
        if(!model.saveModel(file,false))throw new IllegalStateException("CMO3 save failed");
        var reopened=CModelSource.Companion.a(file,false);
        var options=new CModelExportSettingDialogData();options.setup(reopened);
        var settings=options.toMocSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(256);settings.setOriginY(512);settings.setPixelsPerUnit(512);
        settings.setExportInvisibleArtMesh(true);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();
        exporter.a(settings);
        var data=exporter.a(reopened,null);
        byte[] bytes=new byte[data.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(work.resolve("runtime/"+NAME+".moc3"),bytes);
        if(data.b().size()!=1)throw new IllegalStateException("Expected one texture");
        try(var stream=Files.newOutputStream(work.resolve("runtime/texture_0.png"))){
            data.b().get(0).getImage().writeImageAsPng(stream);
        }
        System.out.println("Reopened CMO3: "+reopened.getAllDeformers().size()+" deformers; "+reopened.getAllDrawables().size()+" ArtMeshes");
    }

    public static void main(String[] args) {
        try{new BuildSumireBone().run(Path.of(args[0]));System.exit(0);}
        catch(Throwable error){error.printStackTrace();System.exit(1);}
    }
    static CArtMeshSource sprite(CModelSource model,CTextureAtlas atlas,Sprite art,int tx,int ty,int rows,int cols,float[] artPoints) throws Exception {
        var loaded=ImageIO.read(artDirectory.resolve(art.name+".png").toFile());
        var buffered=new java.awt.image.BufferedImage(loaded.getWidth(),loaded.getHeight(),java.awt.image.BufferedImage.TYPE_INT_ARGB);
        var graphics=buffered.createGraphics();
        graphics.setComposite(java.awt.AlphaComposite.Src);
        graphics.drawImage(loaded,0,0,null);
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
