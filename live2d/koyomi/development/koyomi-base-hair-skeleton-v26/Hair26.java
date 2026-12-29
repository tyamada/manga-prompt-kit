package koyomi;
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
import java.io.*;
class Hair26 {
    record Key(CParameterSource parameter,float[] values) {}
    final Map<String,CParameterSource> params=new LinkedHashMap<>();
    final CModelSource model=CModelSource.Companion.a("Koyomi Hair v26",1024,1024);
    final CTextureAtlas atlas=new CTextureAtlas(model,"Hair v26",2048,2048);
    final List<CTextureAtlas> atlases=List.of(atlas);
    record Tile(CTextureAtlas atlas,int x,int y) {}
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
    void make(int step) throws Exception {
        model.getTextureManager().addTextureAtlas(atlas,0);
        var stream=new DataInputStream[3];
        for(int s=0;s<3;s++)stream[s]=new DataInputStream(new BufferedInputStream(new FileInputStream("mesh"+s+".bin")));
        float[] keys=new float[720/step+1];
        for(int i=0;i<keys.length;i++)keys[i]=i*step*.5f;
        var turn=new Key(parameter("ParamHairTurn","回転角",0,360,0),keys);
        var mode=new Key(parameter("ParamHairMode","通常・肩往復・肩上げ",0,2,0),new float[]{0,1,2});
        int index=0;
        for(String line:Files.readAllLines(Path.of("spec.tsv"))){
            String[] spec=line.split("\t");
            String id=spec[0];
            int x=0,y=0,w=96,h=128;
            int[] rowY=new int[Integer.parseInt(spec[2])],colX={10,48,86};
            for(int i=0;i<rowY.length;i++)rowY[i]=10+108*i/(rowY.length-1);
            var image=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);
            var brush=image.createGraphics();
            brush.setColor(java.awt.Color.decode(spec[1]));brush.fillRect(0,0,w,h);brush.dispose();
            var tile=new Tile(atlas,8+120*(index%16),8+144*(index/16));index++;
        var buffer=new BufferedImage(image.getWidth(),image.getHeight(),BufferedImage.TYPE_INT_ARGB);
        var graphics=buffer.createGraphics();graphics.setComposite(AlphaComposite.Src);
        graphics.drawImage(image,0,0,null);graphics.dispose();
        var texture=CModelImage.Companion.a(model,id,new CImageResource(buffer,false),"毛束の識別色",new CModelImageGuid(UUID.randomUUID()));
        var entry=new CTextureAtlas.ModelImageEntry(tile.atlas,texture.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tile.x,tile.y)));
        tile.atlas.getModelImages().add(entry);
        var m=new CArtMeshSource(model);
        m.setId(new CDrawableId(id)); m.setLocalName(id); m.setTargetDeformerGuid(CDeformerGuid.Companion.a());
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
            for(var pair:List.of(List.of(tl,tr),List.of(tl,bl),List.of(tr,br),List.of(bl,br),List.of(tr,bl)))edges.add(pair);
            triangulation.addAll(List.of(tl,tr,bl,bl,tr,br));
        }
        for(var edge:edges) mesh.addEdge(edge.get(0),edge.get(1),MEdge.EdgeType.USER_TRIANGULATION,false,false);
        mesh.setNextPointUid(vertex+1);
        m.setEditableMesh(mesh);m.setUvs(uv);m.setPositions(uv.clone());m.setIndices(triangulation.stream().mapToInt(Integer::intValue).toArray());
            var grid=new KeyformGridSource(m);m.setKeyformGridSource(grid);m.getKeyforms().clear();
            // Full resolution on both copies of every primary ribbon.
            var localKeys=new ArrayList<Float>();
            int[] at=new int[721];
            Arrays.fill(at,-1);
            for(int i=0;i<=720;i++){
                int t=i%30;
                if(id.contains("Fan")){
                    int fan=Integer.parseInt(id.split("Fan")[1].replace("Alt",""));
                    int center=new int[]{1,2,3,3,4,4,4,4,4,5,5,6,7}[fan]*90;
                    if(Math.abs(i-center)>92 && i!=0 && i!=720)continue;
                }
                if(id.contains("Strip") || (id.contains("Fan") && i%2==0) ||
                   t==0 || t==2 || t==4 || t==8 || t==12 || t==15 ||
                   t==18 || t==22 || t==26 || t==28){
                    at[i]=localKeys.size();
                    localKeys.add(i*.5f);
                }
            }
            float[] times=new float[localKeys.size()];
            for(int i=0;i<times.length;i++)times[i]=localKeys.get(i);
            bind(grid,new Key(turn.parameter,times));bind(grid,mode);
            for(int s=0;s<3;s++)for(int i=0;i<=720;i++){
                int order=(int)stream[s].readFloat();
                float opacity=stream[s].readFloat();
                var points=new float[uv.length];
                for(int j=0;j<points.length;j++)points[j]=stream[s].readFloat();
                if(at[i]<0)continue;
                var form=new CArtMeshForm(m,order,opacity,points,coord);
                m.getKeyforms().add(form);
                grid.getKeyformsOnGrid().add(new KeyformOnGrid(gridKey(grid,at[i],s),form.getGuid()));
            }
        }
        save();
    }
    void save() throws Exception {
        var progress=Class.forName("com.live2d.util.a.a");var silent=progress.getMethod("e").invoke(null);
        for(var atlas:atlases)
            atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(atlas,true,true,silent);
        model.updateModelInstances();
        if(!model.saveModel(new File("Hair26.cmo3"),false))throw new IllegalStateException("CMO3 save failed");
        var option=new CMocExportSetting();option.setExportFormat(CMocExportFormat.V5_00_00);
        option.setExportInvisiblePart(true);option.setExportInvisibleArtMesh(true);option.setExportInvisibleAlias(true);
        option.setOriginX(512);option.setOriginY(512);option.setPixelsPerUnit(512);
        var e=new com.live2d.cubism.doc.model.exporter.x();e.a(option);
        var data=(dE)e.getClass().getMethod("a",CModelSource.class,progress).invoke(e,model,silent);
        var bytes=new byte[data.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(Path.of("Hair26.moc3"),bytes);
        Files.writeString(Path.of("Hair26.cdi3.json"),new CDisplayInfoJsonParser().a(model,true,true));
        for(int i=0;i<data.b().size();i++)data.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
    }
    public static void main(String[] args) {
        try{
            com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
            new Hair26().make(Integer.parseInt(args[0]));System.exit(0);
        }catch(Throwable t){t.printStackTrace();System.exit(1);}
    }
}
