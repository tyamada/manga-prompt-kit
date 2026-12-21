import java.io.*;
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

class Integrated {
    record Axis(CDeformerGuid guid, float x, float y) {}
    record Key(CParameterSource parameter,float[] values) {}
    record Tile(CTextureAtlas atlas,int x,int y) {}
    private final Map<String,Axis> axes=new LinkedHashMap<>();
    private final Map<String,CParameterSource> params=new LinkedHashMap<>();
    private final List<CTextureAtlas> atlases=new ArrayList<>();
    private final CModelSource model;
    private int packX=8,packY=8,packHeight=0;

    Integrated() {
        model=CModelSource.Companion.a("Koyomi 3D Bone v1 Integrated",1024,1536);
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
    void part(String id) throws Exception {
        var f=new DataInputStream(new BufferedInputStream(new FileInputStream(id+".bin")));
        int order=f.readInt(),x=f.readInt(),y=f.readInt(),w=f.readInt(),h=f.readInt();
        int[] colX=new int[f.readInt()],rowY=new int[f.readInt()];
        var image=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);
        for(int j=0;j<h;j++)for(int i=0;i<w;i++)image.setRGB(i,j,f.readInt());
        for(int i=0;i<colX.length;i++)colX[i]=f.readInt();
        for(int j=0;j<rowY.length;j++)rowY[j]=f.readInt();
        String parent=f.readUTF();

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
        int axesCount=f.readInt(),count=1;
        int[] dims=new int[axesCount];
        for(int i=0;i<axesCount;i++){
            String label=f.readUTF();
            float[] values=new float[f.readInt()];
            for(int j=0;j<values.length;j++)values[j]=f.readFloat();
            bind(grid,new Key(params.get(label),values));
            dims[i]=values.length;count*=values.length;
        }
        for(int k=0;k<count;k++){
            int[] indices=new int[axesCount];int total=k;
            for(int i=0;i<axesCount;i++){indices[i]=total%dims[i];total/=dims[i];}
            int layer=f.readInt();
            float opacity=f.readFloat();
            float[] formPoints=new float[xy.length];
            for(int j=0;j<xy.length;j+=2){
                formPoints[j]=f.readFloat()-anchor.x;
                formPoints[j+1]=f.readFloat()-anchor.y;
            }
            var form=new CArtMeshForm(m,layer,opacity,formPoints,coord);
            m.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,indices),form.getGuid()));
        }
        if(f.read()!=-1)throw new IOException(id);
        f.close();
    }
    void setupRig() throws Exception {
        for(String line:Files.readAllLines(Path.of("controls.tsv"))){
            var r=line.split("\t");
            parameter(r[0],r[1],Float.parseFloat(r[2]),Float.parseFloat(r[3]),Float.parseFloat(r[4]));
        }
        for(String line:Files.readAllLines(Path.of("anchors.tsv"))){
            var r=line.split("\t");
            int count=(r.length-3)/5;
            float[][] a=new float[5][count];
            for(int i=0;i<count;i++)for(int j=0;j<5;j++)a[j][i]=Float.parseFloat(r[3+5*i+j]);
            keyedTransform(r[0],r[0],r[1],514,274,new Key(params.get(r[2]),a[0]),a[1],a[2],a[3],a[4]);
        }
    }

    void save() throws Exception {
        var progress=Class.forName("com.live2d.util.a.a");var silent=progress.getMethod("e").invoke(null);
        for(var atlas:atlases)
            atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(atlas,true,true,silent);
        model.updateModelInstances();
        if(!model.saveModel(new File("koyomi-bone-v1-integrated.cmo3"),false))throw new IllegalStateException("CMO3 save failed");
        var option=new CMocExportSetting();option.setExportFormat(CMocExportFormat.V5_00_00);
        option.setExportInvisiblePart(true);option.setExportInvisibleArtMesh(true);option.setExportInvisibleAlias(true);
        option.setOriginX(512);option.setOriginY(768);option.setPixelsPerUnit(512);
        var e=new com.live2d.cubism.doc.model.exporter.x();e.a(option);
        var data=(dE)e.getClass().getMethod("a",CModelSource.class,progress).invoke(e,model,silent);
        var bytes=new byte[data.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(Path.of("koyomi-bone-v1-integrated.moc3"),bytes);
        Files.writeString(Path.of("koyomi-bone-v1-integrated.cdi3.json"),new CDisplayInfoJsonParser().a(model,true,true));
        for(int i=0;i<data.b().size();i++)data.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
    }
    public static void main(String[] args) {
        try{
            com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
            var model=new Integrated();
            model.setupRig();
            for(String id:Files.readAllLines(Path.of("list.txt")))model.part(id);
            model.save();System.exit(0);
        }catch(Throwable failure){failure.printStackTrace();System.exit(1);}
    }
}
