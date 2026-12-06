import java.awt.AlphaComposite;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.rotation.*;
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

class BuildFresh {
    record Axis(CDeformerGuid guid, float x, float y) {}
    record Key(CParameterSource parameter,float[] values) {}
    record Tile(CTextureAtlas atlas,int x,int y) {}
    private final Map<String,Axis> axes=new LinkedHashMap<>();
    private final Map<String,CParameterSource> params=new LinkedHashMap<>();
    private final List<CTextureAtlas> atlases=new ArrayList<>();
    private final CModelSource model;
    private int packX=8,packY=8,packHeight=0;

    BuildFresh() {
        model=CModelSource.Companion.a("Koyomi Full Body Original Art v8",1024,1536);
        axes.put("Root",new Axis(CDeformerGuid.Companion.a(),0,0));
        for(var p:model.getParameterSourceSet().getSources())params.put(p.getId().toString(),p);
    }
    CParameterSource parameter(String id,String name,float min,float max,float regular) {
        var known=params.get(id);
        if(known!=null)return known;
        var p=new CParameterSource(new CParameterId(id),name,min,max,regular,"",new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
        p.setup(model);
        var set=model.getParameterSourceSet();
        set.add(p,set.getSources().size());
        var group=model.getRootParameterGroup();
        group.add(p,group.getChildren().size());
        params.put(id,p);
        return p;
    }
    static void bind(KeyformGridSource grid,Key key){
        var binding=new KeyformBindingSource(grid);
        binding.setParameterGuid(key.parameter.getGuid());
        binding.setInterpolationType(InterpolationType.LINEAR);

        var values=new ArrayList<Float>();
        for(float v:key.values)values.add(v);
        binding.setKeys(values);
        grid.getKeyformBindings().add(binding);
    }
    static KeyformGridAccessKey gridKey(KeyformGridSource grid,int... indices){
        var list=new ArrayList<KeyOnParameter>();
        for(int i=0;i<indices.length;i++)list.add(new KeyOnParameter(grid.getKeyformBindings().get(i),indices[i]));
        return new KeyformGridAccessKey(list);
    }
    void rotation(String id,String title,String parent,float x,float y,Key key,float[] angles,float... scales) {
        keyedTransform(id,title,parent,x,y,key,angles,scales,
            new float[angles.length],new float[angles.length]);
    }
    void keyedTransform(String id,String title,String parent,float x,float y,Key key,
        float[] angles,float[] scales,float[] dx,float[] dy) {
        var anchor=axes.get(parent);
        var d=new CRotationDeformerSource(model);
        d.setId(new CDeformerId("Rotate"+id));d.setLocalName(title);d.setTargetDeformerGuid(anchor.guid);
        model.getDeformerSourceSet().add(d,model.getDeformerSourceSet().getSources().size());
        var root=model.getRootPart(); root.addChild(d,root.getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        bind(grid,key);
        for(int i=0;i<angles.length;i++) {
            var f=new CRotationDeformerForm(d,null,parent.equals("Root")?new CoordType("Canvas"):new CoordType("DeformerLocal"));
            f.setOriginX(x-anchor.x+dx[i]);f.setOriginY(y-anchor.y+dy[i]);f.setAngle(angles[i]);f.setScale(scales.length==0?1:scales[i]);f.setOpacity(1);
            d.getKeyforms().add(f);grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,i),f.getGuid()));
        }
        d.setHandleLengthOnCanvas(68);
        axes.put(id,new Axis(d.getGuid(),x,y));
    }
    Tile tile(int width,int height){
        if(atlases.isEmpty()||packY+height>2040){
            var a=new CTextureAtlas(model,"こよみ全身 "+(atlases.size()+1),2048,2048);
            model.getTextureManager().addTextureAtlas(a,atlases.size());
            atlases.add(a);packX=8;packY=8;packHeight=0;
        }
        if(packX+width>2040){packX=8;packY+=packHeight;packHeight=0;return tile(width,height);}
        var location=new Tile(atlases.getLast(),packX,packY);
        packX+=width+10;
        packHeight=Math.max(packHeight,height+10);
        return location;
    }
    void mesh(String[] row,int order) throws Exception {
        String id=row[0], parent=row[5],mode=row[6];
        int x=Integer.parseInt(row[1]),y=Integer.parseInt(row[2]),w=Integer.parseInt(row[3]),h=Integer.parseInt(row[4]);
        var image=ImageIO.read(new File("layers/"+id+".png"));
        var buffer=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);
        var graphics=buffer.createGraphics();graphics.setComposite(AlphaComposite.Src);
        graphics.drawImage(image,0,0,null);graphics.dispose();
        var texture=CModelImage.Companion.a(model,id,new CImageResource(buffer,false),"原画から分割",new CModelImageGuid(UUID.randomUUID()));
        var tile=tile(w,h);
        var entry=new CTextureAtlas.ModelImageEntry(tile.atlas,texture.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tile.x,tile.y)));
        tile.atlas.getModelImages().add(entry);
        var anchor=axes.get(parent);
        var m=new CArtMeshSource(model);
        m.setId(new CDrawableId(id)); m.setLocalName(id); m.setTargetDeformerGuid(anchor.guid);
        model.addParameterControllableSource(m);
        var root=model.getRootPart();root.addChild(m,root.getChildren().size());
        var input=new CTextureInputExtension(m);
        m.addExtension(input,m.getExtensions().size());
        input.addTextureInput(new CTextureInput_ModelImage(input,texture));
        var region=new CTextureInput_TextureAtlasRegion(input,tile.atlas);
        region.setAtlasLocalToCanvasTransform(new CAffine(AffineTransform.getTranslateInstance(x-tile.x,y-tile.y)));
        input.addTextureInput(region);input.setCurrentTextureInputData(region);m.setVisible(true);
        m.setTextureState(com.live2d.cubism.doc.model.drawable.TextureState.TEXTURE_ATLAS);
        var coord=parent.equals("Root")?new CoordType("Canvas"):new CoordType("DeformerLocal");
        boolean legs=id.equals("Legs");
        int[] rowY=legs?new int[]{y,920,986,1040,1144,1274,1389,y+h}:new int[]{y,y+h};
        int[] colX=legs?new int[]{x,450,510,570,x+w}:new int[]{x,x+w};
        float[] uv=new float[rowY.length*colX.length*2];
        var mesh=new GEditableMesh2();mesh.setCoordType(new CoordType("Canvas"));mesh.setUseDelaunayTriangulation(false);
        int vertex=0;
        for(int cy:rowY) for(int cx:colX) {
            uv[2*vertex]=cx;uv[2*vertex+1]=cy;
            mesh.addPoint(cx,cy,MPoint2.PointType.NORMAL,++vertex);
        }
        var edges=new LinkedHashSet<List<Integer>>();
        var triangulation=new ArrayList<Integer>();
        for(int iy=0;iy<rowY.length-1;iy++)for(int ix=0;ix<colX.length-1;ix++){
            int tl=iy*colX.length+ix,tr=tl+1,bl=tl+colX.length,br=bl+1;
            for(var pair:List.of(List.of(tl,tr),List.of(tl,bl),List.of(tr,br),List.of(bl,br),List.of(tl,br)))edges.add(pair);
            triangulation.addAll(List.of(tl,br,bl,tl,tr,br));
        }
        for(var edge:edges) mesh.addEdge(edge.get(0),edge.get(1),MEdge.EdgeType.USER_TRIANGULATION,false,false);
        mesh.setNextPointUid(vertex+1);
        m.setEditableMesh(mesh);m.setUvs(uv);m.setPositions(uv.clone());m.setIndices(triangulation.stream().mapToInt(Integer::intValue).toArray());
        float[] xy=uv.clone();
        for(int i=0;i<xy.length;i+=2){xy[i]-=anchor.x;xy[i+1]-=anchor.y;}
        var grid=new KeyformGridSource(m);m.setKeyformGridSource(grid);m.getKeyforms().clear();
        if(legs){
            buildLegForms(m,grid,xy,coord,order);
            return;
        }
        if(mode.startsWith("eye_open") || mode.startsWith("eye_down")){
            buildEyeForms(m,grid,xy,coord,order,mode);
            return;
        }
        if(mode.equals("bow_front")){
            bind(grid,new Key(params.get("ParamRigBowTorso"),new float[]{0,.12f,.35f,1}));
            for(int i=0;i<4;i++){
                addMeshForm(m,grid,coord,i<2?order:order+180,1,xy,i);
            }
            return;
        }
        float[] alpha={1};
        if(mode.startsWith("eye_")){
            String side=mode.endsWith("_R")?"R":"L";
            bind(grid,new Key(params.get("ParamEye"+side+"Open"),new float[]{0,.15f,.55f,1}));
            alpha=mode.startsWith("eye_open")?new float[]{0,0,1,1}:new float[]{1,1,0,0};
        }else if(mode.startsWith("mouth_")){
            bind(grid,new Key(params.get("ParamMouthOpenY"),new float[]{0,.12f,.30f,1}));
            alpha=mode.equals("mouth_open")?new float[]{0,0,1,1}:new float[]{1,1,0,0};
        }
        if(mode.equals("hand_0") || mode.startsWith("palm_cel_")){
            int cel=mode.equals("hand_0")?0:Integer.parseInt(mode.substring("palm_cel_".length()));
            buildPalmForms(m,grid,xy,coord,order,cel);
            return;
        }
        if(mode.equals("hand_3") || mode.startsWith("wave_cel_")){
            int cel=mode.equals("hand_3")?4:Integer.parseInt(mode.substring("wave_cel_".length()));
            buildWaveForms(m,grid,xy,coord,order,cel);
            return;
        }
        if(mode.startsWith("hand_")){
            bind(grid,new Key(params.get("ParamHandShapeR"),new float[]{0,1,2,3}));
            alpha=new float[4];alpha[Integer.parseInt(mode.substring(5))]=1;
        }
        if(mode.equals("cheek")){
            bind(grid,new Key(params.get("ParamCheek"),new float[]{0,1}));alpha=new float[]{0,1};
        }
        if(mode.equals("bow_torso")){
            bind(grid,new Key(params.get("ParamRigBowTorso"),new float[]{0,1}));
            alpha=new float[]{1,1};
        }
        float[] shift={0,0,0};
        if(mode.startsWith("brow_")){
            bind(grid,new Key(params.get("ParamBrow"+mode.substring(5)+"Y"),new float[]{-1,0,1}));
            alpha=new float[]{1,1,1};shift=new float[]{3,0,-4};
        }
        for(int i=0;i<alpha.length;i++){
            var geometry=xy.clone();
            if(mode.equals("bow_torso") && i==1){
                for(int n=1;n<geometry.length;n+=2){
                    float canvasY=geometry[n]+anchor.y;
                    geometry[n]-=22*(canvasY-293)/431;
                }
            }
            if(mode.startsWith("brow_"))for(int n=1;n<geometry.length;n+=2)geometry[n]+=shift[i];
            if(mode.equals("mouth_open")){
                float center=246-anchor.y;
                float opening=i==3?1:i==2?.55f:.2f;
                for(int n=1;n<geometry.length;n+=2)geometry[n]=center+(geometry[n]-center)*opening;
            }
            var f=new CArtMeshForm(m,order,alpha[i],geometry,coord);m.getKeyforms().add(f);
            var key=alpha.length==1?gridKey(grid):gridKey(grid,i);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(key,f.getGuid()));
        }
    }
    private static final float[] WAVE_KEYS={0,.25f,.5f,.75f,1};
    private static final float[] HAND_SHAPE_KEYS={0,1,2,3};

    // The wave motion selects a single opaque cel at each stepped key.
    // Shape 3 continues to address the normalized, fully opened hand.
    void buildWaveForms(CArtMeshSource mesh,KeyformGridSource grid,float[] points,
        CoordType coord,int order,int cel){
        bind(grid,new Key(params.get("ParamHandShapeR"),HAND_SHAPE_KEYS));
        bind(grid,new Key(params.get("ParamRigWaveOpen"),WAVE_KEYS));
        var geometry=points.clone();
        if(cel==4){
            for(int i=0;i<geometry.length;i+=2){
                geometry[i]*=.84f;
                geometry[i+1]*=.95f;
            }
        }
        for(int wave=0;wave<WAVE_KEYS.length;wave++)for(int shape=0;shape<4;shape++){
            boolean visible=shape==0&&wave==cel || cel==4&&shape==3;
            addMeshForm(mesh,grid,coord,cel==4?order:180,visible?1:0,geometry,shape,wave);
        }
    }
    private static final float[] PALM_KEYS={0,.08f,.16f,.23f,.32f,.47f,.66f,1};
    private static final float[] SIDE_WIDTH={1,.975f,.95f,.8975f};
    private static final float[] SIDE_LENGTH={1,.995f,.99f,.9633f};
    private static final int[] PALM_CELS={0,0,0,0,1,2,3,3};

    void buildPalmForms(CArtMeshSource mesh,KeyformGridSource grid,float[] points,
        CoordType coord,int order,int cel){
        bind(grid,new Key(params.get("ParamHandShapeR"),HAND_SHAPE_KEYS));
        bind(grid,new Key(params.get("ParamRigPalmTurnR"),PALM_KEYS));
        if(cel==0) bind(grid,new Key(params.get("ParamRigBowTorso"),new float[]{0,.12f,.35f,1}));
        bind(grid,new Key(params.get("ParamRigWaveOpen"),WAVE_KEYS));
        for(int wave=0;wave<WAVE_KEYS.length;wave++)
        for(int bow=0;bow<(cel==0?4:1);bow++)
        for(int turn=0;turn<PALM_KEYS.length;turn++)
        for(int shape=0;shape<4;shape++){
            var geometry=points.clone();
            if(cel==0){
                int side=Math.min(turn,SIDE_WIDTH.length-1);
                for(int i=0;i<geometry.length;i+=2){
                    geometry[i]*=SIDE_WIDTH[side];
                    geometry[i+1]*=SIDE_LENGTH[side];
                }
            }
            float opacity=shape==0&&wave==0&&PALM_CELS[turn]==cel?1:0;
            if(cel==0){
                addMeshForm(mesh,grid,coord,bow>=2?order+180:order,opacity,geometry,shape,turn,bow,wave);
            }else{
                // Match the base hand's stacking order under the cuff.
                addMeshForm(mesh,grid,coord,150,opacity,geometry,shape,turn,wave);
            }
        }
    }
    void addMeshForm(CArtMeshSource mesh,KeyformGridSource grid,CoordType coord,
        int order,float alpha,float[] geometry,int... keys) {
        var form=new CArtMeshForm(mesh,order,alpha,geometry.clone(),coord);
        mesh.getKeyforms().add(form);
        grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,keys),form.getGuid()));
    }
    void buildEyeForms(CArtMeshSource mesh,KeyformGridSource grid,float[] positions,
        CoordType coord,int order,String mode){
        String side=mode.endsWith("_R")?"R":"L";
        bind(grid,new Key(params.get("ParamEye"+side+"Open"),new float[]{0,.15f,.55f,1}));
        bind(grid,new Key(params.get("ParamRigBowGaze"),new float[]{0,1}));
        boolean down=mode.startsWith("eye_down");
        for(int gaze=0;gaze<2;gaze++) for(int open=0;open<4;open++){
            float opacity=(open>=2 && ((gaze==1)==down))?1:0;
            addMeshForm(mesh,grid,coord,order,opacity,positions,open,gaze);
        }
    }
    void buildLegForms(CArtMeshSource mesh,KeyformGridSource grid,float[] rest,
        CoordType coord,int order){
        bind(grid,new Key(params.get("ParamRigWeightShift"),new float[]{-1,0,1}));
        for(int form=0;form<3;form++){
            int weight=form-1;
            var positions=rest.clone();
            for(int i=0;i<rest.length;i+=2){
                float x=rest[i],y=rest[i+1];
                float leg=Math.max(-1,Math.min(1,(x-510)/50));
                float hips=Math.max(0,1-Math.max(0,y-920)/466);
                float knee=Math.max(0,1-Math.abs(y-1040)/162);
                positions[i]+=weight*(16*hips+4*knee+3*knee*leg*weight);
                positions[i+1]+=Math.abs(weight)*knee*(4+3*leg*weight);
            }
            addMeshForm(mesh,grid,coord,order,1,positions,form);
        }
    }
    void rig() {
        var body=parameter("ParamBodyAngleZ","上体の傾き",-8,8,0);
        var head=parameter("ParamAngleZ","顔の傾き",-30,30,0);
        var weight=parameter("ParamRigWeightShift","重心移動",-1,1,0);
        keyedTransform("Balance","腰の重心","Root",512,724,new Key(weight,new float[]{-1,0,1}),
            new float[]{-1.5f,0,1.5f},new float[]{},new float[]{-16,0,16},new float[]{4,0,4});
        var bow=parameter("ParamRigBowTorso","上体のおじぎ",0,1,0);
        keyedTransform("Bow","上体のおじぎ","Balance",512,724,new Key(bow,new float[]{0,1}),
            new float[]{0,1},new float[]{},new float[]{0,0},new float[]{0,22});
        rotation("Body","胴体","Bow",512,724,new Key(body,new float[]{-8,0,8}),new float[]{-8,0,8});
        var breath=parameter("ParamBreath","呼吸",0,1,0);
        rotation("Breath","呼吸","Body",512,724,new Key(breath,new float[]{0,1}),new float[]{0,0},1,1.01f);
        var nod=parameter("ParamRigBowHead","おじぎの頭",0,1,0);
        keyedTransform("Nod","おじぎの頭","Breath",514,283,new Key(nod,new float[]{0,1}),
            new float[]{0,1.5f},new float[]{},new float[]{0,0},new float[]{0,10});
        rotation("Head","首・頭","Nod",514,283,new Key(head,new float[]{-30,0,30}),new float[]{-22,0,22});
        for(String side:List.of("R","L")){
            boolean right=side.equals("R");
            for(String key:List.of("Shoulder","Elbow","Wrist")){
                float min=key.equals("Elbow")?0:-30, max=key.equals("Elbow")?(right?150:108):key.equals("Shoulder")?82:30;
                var joint=parameter("ParamRig"+key+side,key+" "+side,min,max,0);
                String parent=key.equals("Shoulder")?"Breath":key.equals("Elbow")?"Shoulder"+side:"Elbow"+side;
                float x=key.equals("Shoulder")?(right?404:620):key.equals("Elbow")?(right?361:664):(right?297:729);
                float y=key.equals("Shoulder")?357:key.equals("Elbow")?530:748;
                float direction=right?1:-1;
                float[] values=key.equals("Elbow")?new float[]{0,max}:new float[]{min,0,max};
                float[] angles=key.equals("Elbow")?new float[]{0,direction*max}:new float[]{direction*min,0,direction*max};
                rotation(key+side,key+" "+side,parent,x,y,new Key(joint,values),angles);
            }
            parameter("ParamEye"+side+"Open","目 "+side,0,1,1);
        }
        parameter("ParamMouthOpenY","口の開閉",0,1,0);
        parameter("ParamHandShapeR","右手の形",0,3,0);
        parameter("ParamRigPalmTurnR","右手のひら返し",0,1,0);
        parameter("ParamRigWaveOpen","手振りで指を開く",0,1,0);
        parameter("ParamRigBowGaze","おじぎの視線",0,1,0);
    }
    void save() throws Exception {
        var progress=Class.forName("com.live2d.util.a.a");var silent=progress.getMethod("e").invoke(null);
        for(var atlas:atlases)
            atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(atlas,true,true,silent);
        model.updateModelInstances();
        if(!model.saveModel(new File("koyomi-illustration-v9.cmo3"),false))throw new IllegalStateException("CMO3 save failed");
        var option=new CMocExportSetting();option.setExportFormat(CMocExportFormat.V5_00_00);
        option.setExportInvisiblePart(true);option.setExportInvisibleArtMesh(true);option.setExportInvisibleAlias(true);
        option.setOriginX(512);option.setOriginY(768);option.setPixelsPerUnit(512);
        var e=new com.live2d.cubism.doc.model.exporter.x();e.a(option);
        var data=(dE)e.getClass().getMethod("a",CModelSource.class,progress).invoke(e,model,silent);
        var bytes=new byte[data.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(Path.of("koyomi-illustration-v9.moc3"),bytes);
        Files.writeString(Path.of("koyomi-illustration-v9.cdi3.json"),new CDisplayInfoJsonParser().a(model,true,true));
        for(int i=0;i<data.b().size();i++)data.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
    }
    public static void main(String[] args) {
        try{
            com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
            var model=new BuildFresh();model.rig();int order=100;
            for(String row:Files.readAllLines(Path.of("parts.tsv")))model.mesh(row.split("\\t"),order+=10);
            model.save(); System.exit(0);
        }catch(Throwable failure){failure.printStackTrace();System.exit(1);}
    }
}
