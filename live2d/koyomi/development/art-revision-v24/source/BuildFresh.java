import java.awt.AlphaComposite;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.*;
import java.nio.ByteBuffer;
import java.util.*;
import javax.imageio.ImageIO;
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

class BuildFresh {
    record Axis(CDeformerGuid guid, float x, float y) {}
    record Key(CParameterSource parameter,float[] values) {}
    record Tile(CTextureAtlas atlas,int x,int y) {}
    private final Map<String,Axis> axes=new LinkedHashMap<>();
    private final Map<String,CParameterSource> params=new LinkedHashMap<>();
    private final List<CTextureAtlas> atlases=new ArrayList<>();
    private final CModelSource model;
    private static float shiftLeft,shiftRight;
    private final Map<String,Float> edgeFit=new HashMap<>();
    private int packX=8,packY=8,packHeight=0;

    BuildFresh() {
        model=CModelSource.Companion.a("Koyomi Original Art Revision v24",1024,1536);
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
    CRotationDeformerSource keyedTransform(String id,String title,String parent,float x,float y,Key key,
        float[] angles,float[] scales,float[] dx,float[] dy) {
        var anchor=axes.get(parent);
        var d=new CRotationDeformerSource(model);
        d.setId(new CDeformerId("Rotate"+id));d.setLocalName(title);d.setTargetDeformerGuid(anchor.guid);
        model.getDeformerSourceSet().add(d,model.getDeformerSourceSet().getSources().size());
        var root=model.getRootPart(); root.addChild(d,root.getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        bind(grid,key);
        for(int i=0;i<angles.length;i++) {
            var f=new CRotationDeformerForm(d,null,new CoordType("DeformerLocal"));
            f.setOriginX(x-anchor.x+dx[i]);f.setOriginY(y-anchor.y+dy[i]);f.setAngle(angles[i]);f.setScale(scales.length==0?1:scales[i]);f.setOpacity(1);
            d.getKeyforms().add(f);grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,i),f.getGuid()));
        }
        d.setHandleLengthOnCanvas(68);
        axes.put(id,new Axis(d.getGuid(),x,y));
        return d;
    }
    private static final int BOW_FACE_TOP = 0, BOW_FACE_HEIGHT = 320;
    private static final int BOW_FACE_LEFT = 330, BOW_FACE_WIDTH = 350;
    void bowFace(CParameterSource parameter){
        var parent=axes.get("HeadXY");
        var warp=new CWarpDeformerSource(model);
        warp.setId(new CDeformerId("WarpBowFace"));
        warp.setLocalName("おじぎの顔の俯き");
        warp.setTargetDeformerGuid(parent.guid);
        warp.setRow(8);
        warp.setCol(1);
        model.getDeformerSourceSet().add(warp,model.getDeformerSourceSet().getSources().size());
        var root=model.getRootPart();root.addChild(warp,root.getChildren().size());
        var grid=new KeyformGridSource(warp);
        warp.setKeyformGridSource(grid);
        warp.getKeyforms().clear();
        bind(grid,new Key(parameter,BOW_DEPTH_KEYS));
        // The brow and eyes move down relative to the hair and jaw, while
        // the top of the hair and the join to the neck keep their locations.
        float[] tuck={0,0,3,10,18,16,9,1,0};
        for(int level=0;level<BOW_DEPTH_KEYS.length;level++){
            var form=new CWarpDeformerForm(warp,null,new CoordType("DeformerLocal"));
            var points=new float[tuck.length*4];
            float strength=level==2?1:0;
            for(int row=0;row<tuck.length;row++){
                float y=BOW_FACE_TOP+BOW_FACE_HEIGHT*row/8f-parent.y+tuck[row]*strength;
                points[4*row]=BOW_FACE_LEFT-parent.x;
                points[4*row+1]=y;
                points[4*row+2]=BOW_FACE_LEFT+BOW_FACE_WIDTH-parent.x;
                points[4*row+3]=y;
            }
            form.setPositions(points);
            form.setOpacity(1);
            warp.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,level),form.getGuid()));
        }
        axes.put("BowFace",new Axis(warp.getGuid(),BOW_FACE_LEFT,BOW_FACE_TOP));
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
    CArtMeshSource mesh(String[] row,int order) throws Exception {
        String id=row[0], parent=row[5],mode=row[6];
        String imageName=row.length>7?row[7]:id;
        boolean frontHand=id.startsWith("HandRWaveFront");
        if(mode.equals("hand_3")||mode.startsWith("wave_cel_"))parent=frontHand?"WaveFrontHandR":"WaveBackHandR";
        if(id.equals("ForeSleeveR")||id.equals("CuffR"))parent="WaveBackSleeveR";
        if(id.equals("ElbowUnderR"))parent="WaveElbowReachR";
        int x=Integer.parseInt(row[1]),y=Integer.parseInt(row[2]),w=Integer.parseInt(row[3]),h=Integer.parseInt(row[4]);
        var image=ImageIO.read(new File("layers/"+imageName+".png"));
        var buffer=new BufferedImage(image.getWidth(),image.getHeight(),BufferedImage.TYPE_INT_ARGB);
        var graphics=buffer.createGraphics();graphics.setComposite(AlphaComposite.Src);
        graphics.drawImage(image,0,0,null);graphics.dispose();
        var texture=CModelImage.Companion.a(model,id,new CImageResource(buffer,false),"原画から分割",new CModelImageGuid(UUID.randomUUID()));
        var tile=tile(image.getWidth(),image.getHeight());
        var entry=new CTextureAtlas.ModelImageEntry(tile.atlas,texture.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tile.x,tile.y)));
        tile.atlas.getModelImages().add(entry);
        boolean face=parent.equals("HeadXY");
        var anchor=axes.get(face?"BowFace":parent);
        var m=new CArtMeshSource(model);
        m.setId(new CDrawableId(id)); m.setLocalName(id); m.setTargetDeformerGuid(anchor.guid);
        model.addParameterControllableSource(m);
        var root=model.getRootPart();root.addChild(m,root.getChildren().size());
        var input=new CTextureInputExtension(m);
        m.addExtension(input,m.getExtensions().size());
        input.addTextureInput(new CTextureInput_ModelImage(input,texture));
        var region=new CTextureInput_TextureAtlasRegion(input,tile.atlas);
        var atlasTransform=new AffineTransform();
        atlasTransform.translate(x,y);
        atlasTransform.scale((double)w/image.getWidth(),(double)h/image.getHeight());
        atlasTransform.translate(-tile.x,-tile.y);
        region.setAtlasLocalToCanvasTransform(new CAffine(atlasTransform));
        input.addTextureInput(region);input.setCurrentTextureInputData(region);m.setVisible(true);
        m.setTextureState(com.live2d.cubism.doc.model.drawable.TextureState.TEXTURE_ATLAS);
        var coord=new CoordType("DeformerLocal");
        boolean legs=id.equals("Legs");
        boolean eye=mode.startsWith("eye_open_") || mode.startsWith("mouth_") || mode.startsWith("brow_");
        int[] rowY=id.equals("FaceAndHair")?new int[]{y,40,80,120,160,200,240,280,y+h}:mode.startsWith("art_")?divisions(y,h,40):eye?new int[]{y,y+h/4,y+h/2,y+3*h/4,y+h}:legs?new int[]{y,920,986,1040,1144,1274,1389,y+h}:new int[]{y,y+h};
        int[] colX=mode.startsWith("art_")?divisions(x,w,40):eye?new int[]{x,x+w/4,x+w/2,x+3*w/4,x+w}:legs?new int[]{x,450,510,570,x+w}:new int[]{x,x+w};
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
        if(mode.startsWith("art_")){
            buildArtForms(m,grid,xy,coord,order,id,Integer.parseInt(mode.substring(4)),colX.length);
            return m;
        }
        if(legs){
            buildLegForms(m,grid,xy,coord,order);
            return m;
        }
        if(mode.startsWith("eye_open") || mode.startsWith("eye_down")){
            buildEyeForms(m,grid,xy,coord,order,mode);
            return m;
        }
        if(mode.startsWith("mouth_")){
            buildMouthForms(m,grid,xy,coord,order,anchor,mode);
            return m;
        }
        if(id.equals("UpperSleeveR")){
            buildWaveUpperSleeve(m,grid,xy,coord,order);
            return m;
        }
        if(id.endsWith("ForeSleeveR") || id.endsWith("CuffR")){
            buildWaveDepthMesh(m,grid,xy,coord,order,id.endsWith("CuffR"));
            return m;
        }
        if(mode.equals("bow_front")){
            bind(grid,new Key(params.get("ParamRigBowTorso"),BOW_ARM_ORDER_KEYS));
            for(int i=0;i<BOW_ARM_ORDER_KEYS.length;i++){
                addMeshForm(m,grid,coord,i<2?order:order+180,1,xy,i);
            }
            return m;
        }
        float[] alpha={1};
        if(mode.startsWith("eye_")){
            String side=mode.endsWith("_R")?"R":"L";
            bind(grid,new Key(params.get("ParamEye"+side+"Open"),new float[]{0,.075f,.076f,.35f,.65f,1}));
            alpha=mode.startsWith("eye_open")?new float[]{0,0,1,1,1,1}:new float[]{1,1,0,0,0,0};
        }
        if(mode.equals("hand_0") || mode.startsWith("palm_cel_")){
            int cel=mode.equals("hand_0")?0:Integer.parseInt(mode.substring("palm_cel_".length()));
            buildPalmForms(m,grid,xy,coord,order,cel);
            return m;
        }
        if(mode.equals("hand_3") || mode.startsWith("wave_cel_")){
            int cel=mode.equals("hand_3")?4:Integer.parseInt(mode.substring("wave_cel_".length()));
            buildWaveForms(m,grid,xy,coord,frontHand?302:cel==4?order:180,cel);
            return m;
        }
        if(mode.startsWith("hand_")){
            bind(grid,new Key(params.get("ParamHandShapeR"),new float[]{0,1,2,3}));
            alpha=new float[4];alpha[Integer.parseInt(mode.substring(5))]=1;
        }
        if(mode.equals("cheek")){
            bind(grid,new Key(params.get("ParamCheek"),new float[]{0,1}));alpha=new float[]{0,1};
        }
        if(mode.equals("bow_torso")){
            bind(grid,new Key(params.get("ParamRigBowTorso"),BOW_DEPTH_KEYS));
            alpha=new float[]{1,1,1};
        }
        if(mode.startsWith("brow_")){
            buildBrowForms(m,grid,xy,coord,order,mode.substring(5));
            return m;
        }
        for(int i=0;i<alpha.length;i++){
            var geometry=xy.clone();
            if(mode.equals("bow_torso") && i>0){
                for(int n=1;n<geometry.length;n+=2){
                    float canvasY=geometry[n]+anchor.y;
                    geometry[n]-=BOW_TORSO_DROPS[i]*(canvasY-293)/431;
                }
            }
            var f=new CArtMeshForm(m,order,alpha[i],geometry,coord);m.getKeyforms().add(f);
            var key=alpha.length==1?gridKey(grid):gridKey(grid,i);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(key,f.getGuid()));
        }
        return m;
    }
    private static final float[] WAVE_KEYS={0,.25f,.5f,.75f,1};
    private static final float[] HAND_SHAPE_KEYS={0,1,2,3};

    // The wave motion selects a single opaque cel at each stepped key.
    // Shape 3 continues to address the normalized, fully opened hand.
    private static final float WAVE_ELBOW_REACH = .26f;
    private static final float UPPER_ARM_X = -43;
    private static final float UPPER_ARM_Y = 173;

    void buildWaveUpperSleeve(CArtMeshSource mesh,KeyformGridSource grid,float[] rest,
                              CoordType coord,int order){
        bind(grid,new Key(params.get("ParamRigWaveElbowReachR"),new float[]{0,1}));
        var extended=rest.clone();
        float squared=UPPER_ARM_X*UPPER_ARM_X+UPPER_ARM_Y*UPPER_ARM_Y;
        for(int i=0;i<rest.length;i+=2){
            float along=(rest[i]*UPPER_ARM_X+rest[i+1]*UPPER_ARM_Y)/squared;
            float reach=Math.max(0,Math.min(1,(along-.14f)/.86f))*WAVE_ELBOW_REACH;
            extended[i]+=reach*UPPER_ARM_X;
            extended[i+1]+=reach*UPPER_ARM_Y;
        }
        addMeshForm(mesh,grid,coord,order,1,rest,0);
        addMeshForm(mesh,grid,coord,order,1,extended,1);
    }
    private static final float WAVE_DEPTH = .40f;
    private static final float FIST_MAX_DEPTH = .85f;
    private static final float[] FOREARM_DEPTH_KEYS={0,.5f,1,2};
    private static final float[] FOREARM_DEPTH_AMOUNTS={0,.5f*WAVE_DEPTH,WAVE_DEPTH,FIST_MAX_DEPTH};
    private static final float WAVE_FOREARM_X = -64;
    private static final float WAVE_FOREARM_Y = 218;
    void buildWaveDepthMesh(CArtMeshSource mesh,KeyformGridSource grid,float[] rest,
                            CoordType coord,int order,boolean cuff){
        bind(grid,new Key(params.get("ParamRigBowTorso"),BOW_ARM_ORDER_KEYS));
        bind(grid,new Key(params.get("ParamRigWaveDepth"),FOREARM_DEPTH_KEYS));
        float lengthSquared=WAVE_FOREARM_X*WAVE_FOREARM_X+WAVE_FOREARM_Y*WAVE_FOREARM_Y;
        for(int depth=0;depth<FOREARM_DEPTH_KEYS.length;depth++){
            float amount=FOREARM_DEPTH_AMOUNTS[depth];
            var vertices=rest.clone();
            for(int i=0;i<rest.length;i+=2){
                float projection=cuff?1:Math.max(0,(rest[i]*WAVE_FOREARM_X+rest[i+1]*WAVE_FOREARM_Y)/lengthSquared);
                vertices[i]-=amount*projection*WAVE_FOREARM_X;
                vertices[i+1]-=amount*projection*WAVE_FOREARM_Y;
            }
            for(int bow=0;bow<BOW_ARM_ORDER_KEYS.length;bow++)
                addMeshForm(mesh,grid,coord,bow<2?order:order+180,1,vertices,bow,depth);
        }
    }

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
            addMeshForm(mesh,grid,coord,order,visible?1:0,geometry,shape,wave);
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
        if(cel==0) bind(grid,new Key(params.get("ParamRigBowTorso"),BOW_ARM_ORDER_KEYS));
        bind(grid,new Key(params.get("ParamRigWaveOpen"),WAVE_KEYS));
        for(int wave=0;wave<WAVE_KEYS.length;wave++)
        for(int bow=0;bow<(cel==0?BOW_ARM_ORDER_KEYS.length:1);bow++)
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
    void buildBrowForms(CArtMeshSource mesh,KeyformGridSource grid,float[] xy,
                        CoordType coord,int order,String side){
        float[] travel={-1,-.5f,0,.5f,1};
        bind(grid,new Key(params.get("ParamBrow"+side+"Y"),travel));
        bind(grid,new Key(params.get("ParamExprBrow"+side),travel));
        for(int style=0;style<travel.length;style++)for(int natural=0;natural<travel.length;natural++){
            float value=Math.max(-1,Math.min(1,travel[style]+travel[natural]));
            var form=xy.clone();
            for(int i=1;i<form.length;i+=2){
                float u=(form[i-1]-xy[0])/(xy[xy.length-2]-xy[0]);
                form[i]+=-3.8f*value-1.8f*value*4*u*(1-u);
            }
            addMeshForm(mesh,grid,coord,order,1,form,natural,style);
        }
    }
    static float interpolate(float value,float[] keys,float[] result){
        if(value<=keys[0])return result[0];
        for(int i=1;i<keys.length;i++){
            if(value<=keys[i]){
                float t=(value-keys[i-1])/(keys[i]-keys[i-1]);
                return result[i-1]+t*(result[i]-result[i-1]);
            }
        }
        return result[result.length-1];
    }
    void buildMouthForms(CArtMeshSource mesh,KeyformGridSource grid,float[] rest,
        CoordType coord,int order,Axis anchor,String mode){
        // Use one lip shape for the entire range. The same center is shared
        // by closed, transitional, and open forms, so lines cannot overlap.
        float[] amounts={0,.07f,.15f,.30f,.52f,.75f,1};
        float[] heights={.15f,.18f,.26f,.40f,.62f,.83f,1};
        float[] styles={0,.05f,.10f,.15f,.20f,.25f};
        bind(grid,new Key(params.get("ParamMouthOpenY"),amounts));
        bind(grid,new Key(params.get("ParamMouthForm"),new float[]{-1,-.5f,0,.5f,1}));
        bind(grid,new Key(params.get("ParamExprMouthOpen"),styles));
        boolean openLayer=mode.equals("mouth_open");
        float centerX=515.5f-anchor.x,centerY=248-anchor.y;
        for(int style=0;style<styles.length;style++)for(int form=0;form<5;form++)for(int key=0;key<amounts.length;key++){
            float height=interpolate(Math.min(1,amounts[key]+styles[style]),amounts,heights);
            var points=rest.clone();
            float expression=(form-2)*.5f;
            for(int i=0;i<points.length;i+=2){
                float u=(points[i]-centerX)/17f;
                points[i]=centerX+(points[i]-centerX)*(1+.17f*expression);
                points[i+1]=centerY+(points[i+1]-centerY)*height
                    -(1.9f+2.6f*expression)*u*u;
            }
            addMeshForm(mesh,grid,coord,order,openLayer?1:0,points,key,form,style);
        }
    }
    void buildEyeForms(CArtMeshSource mesh,KeyformGridSource grid,float[] positions,
        CoordType coord,int order,String mode){
        String side=mode.endsWith("_R")?"R":"L";
        float[] opening={0,.075f,.076f,.35f,.65f,1};
        float[] narrowing={0,.2f,.35f};
        bind(grid,new Key(params.get("ParamEye"+side+"Open"),opening));
        bind(grid,new Key(params.get("ParamRigBowGaze"),new float[]{0,1}));
        bind(grid,new Key(params.get("ParamExprEyeNarrow"+side),narrowing));
        boolean down=mode.startsWith("eye_down");
        if(!down){
            bind(grid,new Key(params.get("ParamEyeBallX"),new float[]{-1,0,1}));
            bind(grid,new Key(params.get("ParamEyeBallY"),new float[]{-1,0,1}));
        }
        float x0=positions[0],y0=positions[1],x1=positions[positions.length-2],y1=positions[positions.length-1];
        float[] eyeHeight={.11f,.11f,.15f,.48f,.77f,1};
        for(int style=0;style<narrowing.length;style++)for(int y=0;y<(down?1:3);y++)for(int x=0;x<(down?1:3);x++)
        for(int gaze=0;gaze<2;gaze++)for(int open=0;open<6;open++){
            float opacity=(open>=2 && ((gaze==1)==down))?1:0;
            var shape=positions.clone();
            for(int i=0;i<shape.length;i+=2){
                if(!down){
                    float u=(shape[i]-x0)/(x1-x0),v=(shape[i+1]-y0)/(y1-y0);
                    float strength=16*u*(1-u)*v*(1-v);
                    shape[i]+=strength*4*(x-1);
                    shape[i+1]-=strength*3*(y-1);
                }
                float cy=(y0+y1)/2;
                shape[i+1]=cy+(shape[i+1]-cy)*interpolate(opening[open]*(1-narrowing[style]),opening,eyeHeight);
            }
            if(down)addMeshForm(mesh,grid,coord,order,opacity,shape,open,gaze,style);
            else addMeshForm(mesh,grid,coord,order,opacity,shape,open,gaze,style,x,y);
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
                float hipOffset=weight<0?shiftLeft:weight>0?shiftRight:0;
                positions[i]+=hipOffset*hips+weight*(4*knee+3*knee*leg*weight);
                positions[i+1]+=Math.abs(weight)*knee*(4+3*leg*weight);
            }
            addMeshForm(mesh,grid,coord,order,1,positions,form);
        }
    }
    static int[] divisions(int origin,int length,int maxStep){
        int count=(length+maxStep-1)/maxStep;
        int[] result=new int[count+1];
        for(int i=0;i<=count;i++)result[i]=origin+Math.round((float)i*length/count);
        return result;
    }
    record Flow(int width,int height,float[] data) {
        static Flow load(Path path) throws Exception {
            if(!Files.exists(path))return null;
            var buf=ByteBuffer.wrap(Files.readAllBytes(path));
            int w=buf.getInt(),h=buf.getInt();
            var points=new float[2*w*h];
            buf.asFloatBuffer().get(points);
            return new Flow(w,h,points);
        }
        void apply(float[] coords,float weight) {
            for(int i=0;i<coords.length;i+=2) {
                if(coords[i+1]>=1400)continue;
                float x=Math.max(0,Math.min(width-1.001f,coords[i]*width/1024));
                float y=Math.max(0,Math.min(height-1.001f,coords[i+1]*height/1536));
                int ix=(int)x,iy=(int)y;float f=x-ix,g=y-iy;
                int pos=2*(iy*width+ix);
                for(int n=0;n<2;n++){
                    int p=pos+n,q=p+2*width;
                    coords[i+n]+=weight*((1-g)*((1-f)*data[p]+f*data[p+2])+
                                                g*((1-f)*data[q]+f*data[q+2]));
                }
            }
        }
    }
    static double area(float[] source,float[] end,int a,int b,int c,double t) {
        double px=(source[2*b]-source[2*a])*(1-t)+(end[2*b]-end[2*a])*t;
        double py=(source[2*b+1]-source[2*a+1])*(1-t)+(end[2*b+1]-end[2*a+1])*t;
        double qx=(source[2*c]-source[2*a])*(1-t)+(end[2*c]-end[2*a])*t;
        double qy=(source[2*c+1]-source[2*a+1])*(1-t)+(end[2*c+1]-end[2*a+1])*t;
        return px*qy-py*qx;
    }
    static void markDistorted(float[] source,float[] end,boolean[] reduce,int a,int b,int c) {
        double base=area(source,end,a,b,c,0);
        for(double t=.25;t<=1;t+=.25){
            double ratio=area(source,end,a,b,c,t)/base;
            if(ratio<.30 || ratio>3){
                reduce[a]=true;
                reduce[b]=true;
                reduce[c]=true;
                return;
            }
        }
    }
    static void keepOrientation(float[] source,float[] end,int cols) {
        int count=source.length/2;
        for(int pass=0;pass<30;pass++){
            var reduce=new boolean[count];
            for(int row=0;row<count/cols-1;row++)for(int col=0;col<cols-1;col++){
                int tl=row*cols+col,tr=tl+1,bl=tl+cols,br=bl+1;
                markDistorted(source,end,reduce,tl,br,bl);
                markDistorted(source,end,reduce,tl,tr,br);
            }
            boolean adjusted=false;
            for(int i=0;i<count;i++){
                if(!reduce[i])continue;
                adjusted=true;
                for(int j=2*i;j<2*i+2;j++)end[j]=source[j]+.62f*(end[j]-source[j]);
            }
            if(!adjusted)return;
        }
        throw new IllegalStateException("Art grid did not converge");
    }
    void buildArtForms(CArtMeshSource mesh,KeyformGridSource grid,float[] source,CoordType coord,
        int order,String id,int cel,int columns) throws Exception {
        bind(grid,new Key(params.get("ParamRigArtPose"),new float[]{cel-.5f,cel,cel+.5f}));
        bind(grid,new Key(params.get("ParamRigArtCel"),new float[]{cel-1,cel,cel+1}));
        var previous=Flow.load(Path.of(id+"L.bin"));
        var following=Flow.load(Path.of(id+"R.bin"));
        float[][] shape={source.clone(),source,source.clone()};
        if(previous!=null)previous.apply(shape[0],.47f);
        if(following!=null)following.apply(shape[2],.47f);
        keepOrientation(source,shape[0],columns);
        keepOrientation(source,shape[2],columns);
        scaleEdge(source,shape[0],edgeFit.getOrDefault(id+"L",.47f)/.47f);
        scaleEdge(source,shape[2],edgeFit.getOrDefault(id+"R",.47f)/.47f);
        for(int select=0;select<3;select++)for(int pose=0;pose<3;pose++){
            addMeshForm(mesh,grid,coord,order,select==1?1:0,shape[pose],pose,select);
        }
    }
    static void scaleEdge(float[] rest,float[] target,float amount){
        for(int i=0;i<rest.length;i++){
            target[i]=rest[i]+amount*(target[i]-rest[i]);
        }
    }
    void gate(String id,String title,CParameterSource param,boolean artwork){
        var d=new CRotationDeformerSource(model);
        d.setId(new CDeformerId("Rotate"+id));d.setLocalName(title);
        d.setTargetDeformerGuid(CDeformerGuid.Companion.a());
        model.getDeformerSourceSet().add(d,model.getDeformerSourceSet().getSources().size());
        var root=model.getRootPart();root.addChild(d,root.getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        bind(grid,new Key(param,new float[]{0,1}));
        for(int i=0;i<2;i++){
            var form=new CRotationDeformerForm(d,null,new CoordType("Canvas"));
            form.setOriginX(0);form.setOriginY(0);form.setAngle(0);form.setScale(1);
            form.setOpacity(artwork==(i==1)?1:0);
            d.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,i),form.getGuid()));
        }
        d.setHandleLengthOnCanvas(80);
        axes.put(id,new Axis(d.getGuid(),0,0));
    }
    // The bow extends to 1.5. The front draw-order form must also exist
    // at that endpoint for the sleeves, cuffs and default hands.
    private static final float[] BOW_ARM_ORDER_KEYS = {0,.12f,.35f,1,1.5f};
    private static final float[] BOW_DEPTH_KEYS = {0,1,1.5f};
    private static final float[] BOW_TORSO_DROPS = {0,30,54};
    private static final float[] BOW_HEAD_DROPS = {0,33,43};

    void rig() {
        var visibility=parameter("ParamRigArtVisible","全身原画の表示",0,1,0);
        parameter("ParamRigArtPose","全身原画の補間姿勢",0,57,0);
        parameter("ParamRigArtCel","表示する原画",0,57,0);
        gate("Root","待機・追従側の表示",visibility,false);
        gate("ArtRoot","全身原画側の表示",visibility,true);
        var body=parameter("ParamBodyAngleZ","上体の傾き",-8,8,0);
        var head=parameter("ParamAngleZ","顔の傾き",-30,30,0);
        var weight=parameter("ParamRigWeightShift","重心移動",-1,1,0);
        keyedTransform("Balance","腰の重心","Root",512,724,new Key(weight,new float[]{-1,0,1}),
            new float[]{-1.5f,0,1.5f},new float[]{},new float[]{shiftLeft,0,shiftRight},new float[]{4,0,4});
        var bow=parameter("ParamRigBowTorso","上体のおじぎ",0,1.5f,0);
        keyedTransform("Bow","上体のおじぎ","Balance",512,724,new Key(bow,BOW_DEPTH_KEYS),
            new float[3],new float[]{},new float[3],BOW_TORSO_DROPS);
        rotation("Body","胴体","Bow",512,724,new Key(body,new float[]{-8,0,8}),new float[]{-8,0,8});
        var breath=parameter("ParamBreath","呼吸",0,1,0);
        rotation("Breath","呼吸","Body",512,724,new Key(breath,new float[]{0,1}),new float[]{0,0},1,1.01f);
        var nod=parameter("ParamRigBowHead","おじぎの頭",0,1.5f,0);
        keyedTransform("Nod","おじぎの頭","Breath",514,283,new Key(nod,BOW_DEPTH_KEYS),
            new float[3],new float[]{},new float[3],BOW_HEAD_DROPS);
        rotation("Head","首・頭","Nod",514,283,new Key(head,new float[]{-30,0,30}),new float[]{-22,0,22});
        var pitch=parameter("ParamAngleY","顔の上下（小）",-30,30,0);
        keyedTransform("HeadY","顔の上下","Head",514,283,new Key(pitch,new float[]{-30,0,30}),
            new float[]{0,0,0},new float[]{},new float[]{0,0,0},new float[]{5,0,-5});
        var yaw=parameter("ParamAngleX","顔の左右（小）",-30,30,0);
        keyedTransform("HeadXY","顔の左右","HeadY",514,283,new Key(yaw,new float[]{-30,0,30}),
            new float[]{-1.5f,0,1.5f},new float[]{},new float[]{-6,0,6},new float[]{0,0,0});
        bowFace(nod);
        parameter("ParamEyeBallX","視線左右",-1,1,0);
        parameter("ParamEyeBallY","視線上下",-1,1,0);
        var waveDepth=parameter("ParamRigWaveDepth","右前腕の奥行き",0,2,0);
        var waveElbowReach=parameter("ParamRigWaveElbowReachR","手振りのひじ位置補正",0,1,0);
        var pointFold=parameter("ParamRigPointFoldR","右ひじの曲げ補助",0,1,0);
        for(String side:List.of("R","L")){
            boolean right=side.equals("R");
            for(String key:List.of("Shoulder","Elbow","Wrist")){
                float min=key.equals("Elbow")?0:-30, max=key.equals("Elbow")?(right?150:108):key.equals("Shoulder")?82:30;
                var joint=parameter("ParamRig"+key+side,key+" "+side,min,max,0);
                String parent=key.equals("Shoulder")?"Breath":key.equals("Elbow")?"Shoulder"+side:"Elbow"+side;
                float x=key.equals("Shoulder")?(right?404:620):key.equals("Elbow")?(right?361:664):(right?297:729);
                float y=key.equals("Shoulder")?357:key.equals("Elbow")?530:748;
                if(right && key.equals("Wrist")){
                    float[] dx=new float[FOREARM_DEPTH_KEYS.length];
                    float[] dy=new float[FOREARM_DEPTH_KEYS.length];
                    for(int i=0;i<FOREARM_DEPTH_KEYS.length;i++){
                        dx[i]=-FOREARM_DEPTH_AMOUNTS[i]*WAVE_FOREARM_X;
                        dy[i]=-FOREARM_DEPTH_AMOUNTS[i]*WAVE_FOREARM_Y;
                    }
                    keyedTransform("WaveWristAnchorR","右袖口と手首の取り付け","ElbowR",x,y,
                        new Key(waveDepth,FOREARM_DEPTH_KEYS),new float[FOREARM_DEPTH_KEYS.length],new float[]{},dx,dy);
                    parent="WaveWristAnchorR";
                }
                float direction=right?1:-1;
                float[] values=key.equals("Elbow")?new float[]{0,max}:new float[]{min,0,max};
                float[] angles=key.equals("Elbow")?new float[]{0,direction*max}:new float[]{direction*min,0,direction*max};
                if(right && key.equals("Elbow")){
                    keyedTransform("WaveElbowReachR","手振りのひじ位置補正",parent,x,y,
                        new Key(waveElbowReach,new float[]{0,1}),new float[]{0,0},new float[]{},
                        new float[]{0,UPPER_ARM_X*WAVE_ELBOW_REACH},
                        new float[]{0,UPPER_ARM_Y*WAVE_ELBOW_REACH});
                    parent="WaveElbowReachR";
                    rotation("ElbowBaseR","右ひじ",parent,x,y,new Key(joint,values),angles);
                    rotation("ElbowR","右ひじの曲げ補助","ElbowBaseR",x,y,
                        new Key(pointFold,new float[]{0,1}),new float[]{0,18});
                }else{
                    rotation(key+side,key+" "+side,parent,x,y,new Key(joint,values),angles);
                }
            }
            parameter("ParamEye"+side+"Open","目 "+side,0,1,1);
            parameter("ParamExprEyeNarrow"+side,"表情で目を細める量 "+side,0,.35f,0);
            parameter("ParamExprBrow"+side,"表情の眉 "+side,-1,1,0);
        }
        parameter("ParamMouthOpenY","口の開閉",0,1,0);
        parameter("ParamMouthForm","口角",-1,1,0);
        parameter("ParamExprMouthOpen","表情の開口加算",0,.25f,0);
        parameter("ParamHandShapeR","右手の形",0,3,0);
        parameter("ParamRigPalmTurnR","右手のひら返し",0,1,0);
        parameter("ParamRigWaveOpen","手振りで指を開く",0,1,0);
        var waveFront=parameter("ParamRigWaveFrontR","手振りの腕を胸の前に表示",0,1,0);
        var waveSize=parameter("ParamRigWaveHandSizeR","手振りの手の大きさ",0,1,0);
        rotation("WaveHandSizeR","手振りの手の大きさ","WristR",297,748,
            new Key(waveSize,new float[]{0,1}),new float[]{0,0},1,1.26f);
        // The duplicate meshes have identical geometry and switch only the drawing layer.
        // Keep the visibility on separate deformers so projection is still bound to two axes.
        waveLayer("WaveBackSleeveR","ElbowR",361,530,waveFront,false);
        waveLayer("WaveFrontSleeveR","ElbowR",361,530,waveFront,true);
        waveLayer("WaveBackHandR","WaveHandSizeR",297,748,waveFront,false);
        waveLayer("WaveFrontHandR","WaveHandSizeR",297,748,waveFront,true);
        parameter("ParamRigBowGaze","おじぎの視線",0,1,0);
    }
    void waveLayer(String name,String parent,int x,int y,CParameterSource control,boolean foreground){
        var layer=keyedTransform(name,name,parent,x,y,new Key(control,new float[]{0,1}),
            new float[]{0,0},new float[]{},new float[]{0,0},new float[]{0,0});
        layer.getKeyforms().get(0).setOpacity(foreground?0:1);
        layer.getKeyforms().get(1).setOpacity(foreground?1:0);
    }
    void waveForeground(List<String> parts) throws Exception {
        for(String row:parts){
            var original=row.split("\\t");
            String id=original[0];
            boolean hand=original[6].equals("hand_3")||original[6].startsWith("wave_cel_");
            if(!hand&&!id.equals("ForeSleeveR")&&!id.equals("CuffR"))continue;
            var copy=Arrays.copyOf(original,8);
            copy[7]=original.length>7?original[7]:id;
            if(hand){
                copy[0]=id.replaceFirst("HandRWave","HandRWaveFront");
                mesh(copy,302);
            }else{
                copy[0]="Front"+id;
                copy[5]="WaveFrontSleeveR";
                mesh(copy,id.equals("CuffR")?304:303);
            }
        }
    }
    void actionFace() throws Exception {
        var rows=Files.readAllLines(Path.of("face.tsv"));
        int n=rows.size();
        float[][] pose=new float[n][];
        float[] steps=new float[n];
        for(int i=0;i<n;i++){
            String[] row=rows.get(i).split("\t");
            pose[i]=new float[row.length];
            for(int j=0;j<row.length;j++)pose[i][j]=Float.parseFloat(row[j]);
            steps[i]=pose[i][0];
        }
        var featureRows=Files.readAllLines(Path.of("parts.tsv"));
        for(String id:List.of("BrowR","BrowL","EyeR","EyeL","BlinkR","BlinkL","MouthOpen")){
            boolean brow=id.startsWith("Brow"),mouth=id.startsWith("Mouth"),blink=id.startsWith("Blink");
            boolean left=id.endsWith("L");
            float x=mouth?515.5f:left?562:467;
            float y=mouth?248:brow?149:191;
            float[] angle=new float[n],size=new float[n],dx=new float[n],dy=new float[n];
            for(int i=0;i<n;i++){
                int col=mouth?5:left?3:1;
                float[] p=pose[i];
                angle[i]=p[8];size[i]=p[7];
                dx[i]=p[col]-x;
                dy[i]=p[col+1]-y-(brow?40*p[7]:0);
            }
            String place="Action"+id;
            if(blink)place="ActionEye"+(left?"L":"R");
            else if(!mouth)keyedTransform(place,place,"ArtRoot",x,y,new Key(params.get("ParamRigArtPose"),steps),angle,size,dx,dy);
            if(mouth){
                actionMouthGate(place,x,y,steps,pose,angle,size,dx,dy);
            }
            for(String line:featureRows){
                String[] row=line.split("\t");
                if(!row[0].equals(id))continue;
                String texture=brow?"BrowInk"+(left?"L":"R"):
                    (!blink && !mouth)?"EyeClean"+(left?"L":"R"):id;
                mesh(new String[]{"Face"+id,row[1],row[2],row[3],row[4],place,row[6],texture},950);
                break;
            }
        }
    }
    void actionMouthGate(String name,float x,float y,float[] keys,float[][] poses,
                          float[] angle,float[] scale,float[] dx,float[] dy){
        var d=new CRotationDeformerSource(model);
        d.setId(new CDeformerId("Rotate"+name));d.setLocalName(name);
        d.setTargetDeformerGuid(axes.get("ArtRoot").guid);
        model.getDeformerSourceSet().add(d,model.getDeformerSourceSet().getSources().size());
        var root=model.getRootPart();root.addChild(d,root.getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        bind(grid,new Key(params.get("ParamRigArtPose"),keys));
        for(int i=0;i<keys.length;i++){
            var f=new CRotationDeformerForm(d,null,new CoordType("DeformerLocal"));
            f.setOriginX(x+dx[i]);f.setOriginY(y+dy[i]);
            f.setAngle(angle[i]);f.setScale(scale[i]*(poses[i][9]==1?.70f:1));f.setOpacity(1);
            d.getKeyforms().add(f);grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,i),f.getGuid()));
        }
        d.setHandleLengthOnCanvas(30);axes.put(name,new Axis(d.getGuid(),x,y));
    }
    void save() throws Exception {
        var progress=Class.forName("com.live2d.util.a.a");var silent=progress.getMethod("e").invoke(null);
        for(var atlas:atlases)
            atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(atlas,true,true,silent);
        model.updateModelInstances();
        if(!model.saveModel(new File("koyomi-art-revision-v24.cmo3"),false))throw new IllegalStateException("CMO3 save failed");
        var option=new CMocExportSetting();option.setExportFormat(CMocExportFormat.V5_00_00);
        option.setExportInvisiblePart(true);option.setExportInvisibleArtMesh(true);option.setExportInvisibleAlias(true);
        option.setOriginX(512);option.setOriginY(768);option.setPixelsPerUnit(512);
        var e=new com.live2d.cubism.doc.model.exporter.x();e.a(option);
        var data=(dE)e.getClass().getMethod("a",CModelSource.class,progress).invoke(e,model,silent);
        var bytes=new byte[data.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(Path.of("koyomi-art-revision-v24.moc3"),bytes);
        Files.writeString(Path.of("koyomi-art-revision-v24.cdi3.json"),new CDisplayInfoJsonParser().a(model,true,true));
        for(int i=0;i<data.b().size();i++)data.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
    }
    public static void main(String[] args) {
        try{
            com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
            shiftLeft=Float.parseFloat(args[0]);
            shiftRight=Float.parseFloat(args[1]);
            var model=new BuildFresh();
            for(String row:Files.readAllLines(Path.of("edge-fit.tsv"))){
                String[] entry=row.split("\\t");
                model.edgeFit.put(entry[0],Float.parseFloat(entry[1]));
            }
            model.rig();
            int order=100;
            var parts=Files.readAllLines(Path.of("parts.tsv"));
            for(String row:parts){
                String[] part=row.split("\\t");
                // These cels are mutually exclusive. Their shared layer stays
                // below every movable face feature and inside Cubism's range.
                var mesh=model.mesh(part,part[6].startsWith("art_")?690:(order+=10));
                if(part[5].equals("HeadXY")){
                    for(var form:mesh.getKeyforms()){
                        var positions=form.getPositions();
                        for(int i=0;i<positions.length;i+=2){
                            positions[i]/=BOW_FACE_WIDTH;
                            positions[i+1]/=BOW_FACE_HEIGHT;
                        }
                        form.setPositions(positions);
                    }
                }
            }
            model.actionFace();
            model.waveForeground(parts);
            model.save(); System.exit(0);
        }catch(Throwable failure){failure.printStackTrace();System.exit(1);}
    }
}
