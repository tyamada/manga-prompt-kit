package sumire;

import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.TextureState;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.interpolator.KeyformGridSource;
import com.live2d.cubism.doc.model.param.CParameterSource;
import com.live2d.cubism.doc.model.texture.modelImage.CModelImage;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.doc.CoordType;
import com.live2d.graphics.CImageResource;
import com.live2d.graphics3d.editableMesh.*;
import com.live2d.type.*;
import java.awt.geom.AffineTransform;
import java.awt.AlphaComposite;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

public final class BuildSumireIndependent {
    private static final String NAME = "sumire-independent-fullbody-v1";
    private static final CoordType CANVAS = new CoordType("Canvas");
    private static final int SIZE = 2048;
    private final CModelSource model = new CModelSource(NAME, false);
    private final Map<String,CParameterSource> parameters = new LinkedHashMap<>();
    private final List<CTextureAtlas> atlases = new ArrayList<>();
    private final Map<String,CArtMeshSource> drawables = new LinkedHashMap<>();
    private int x=SIZE, y=SIZE, rowHeight=0;

    private CParameterSource parameter(String id, String label, float min, float initial, float max) {
        var set = model.getParameterSourceSet();
        var existing = set.get(new CParameterId(id));
        if (existing != null) {
            existing.setMinValue(min);
            existing.setMaxValue(max);
            existing.setDefaultValue(initial);
            parameters.put(id, existing);
            return existing;
        }
        var p = new CParameterSource(new CParameterId(id),label,min,max,initial,"",
            new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
        set.add(p, set.getGuidMap().size());
        parameters.put(id, p);
        return p;
    }

    private void add(Path folder, String[] row) throws Exception {
        String id = row[0];
        int l = Integer.parseInt(row[1]), t = Integer.parseInt(row[2]);
        int r = Integer.parseInt(row[3]), b = Integer.parseInt(row[4]);
        int order = Integer.parseInt(row[5]);
        String specs = row[6];
        String[] rotation = row[7].isBlank() || row[7].equals("-") ? new String[0] : row[7].split(":");
        var file = ImageIO.read(folder.resolve(id+".png").toFile());
        if (file == null || file.getWidth()!=r-l || file.getHeight()!=b-t) throw new IllegalStateException(id);
        int width=r-l, height=b-t;
        if (x+width+5>SIZE) { x=4; y+=rowHeight+8; rowHeight=0; }
        if (y+height+5>SIZE) {
            var page = new CTextureAtlas(model,"新規原画 "+(atlases.size()+1),SIZE,SIZE);
            var tm=model.getTextureManager();
            tm.addTextureAtlas(page,tm.getTextureAtlases().size());
            atlases.add(page);
            x=4; y=4; rowHeight=0;
        }
        var atlas=atlases.get(atlases.size()-1);
        var buffered=new BufferedImage(width,height,BufferedImage.TYPE_INT_ARGB);
        var paint=buffered.createGraphics();
        paint.setComposite(AlphaComposite.Src);
        paint.drawImage(file,0,0,null);
        paint.dispose();
        var image=CModelImage.Companion.a(model,id,new CImageResource(buffered,false),
            "折原すみれ 新規原画",new CModelImageGuid(UUID.randomUUID()));
        var entry=new CTextureAtlas.ModelImageEntry(atlas,image.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(x,y)));
        atlas.getModelImages().add(entry);
        var mesh=new CArtMeshSource(model);
        mesh.setId(new CDrawableId(id));
        drawables.put(id,mesh);
        mesh.setLocalName(id);
        model.addParameterControllableSource(mesh);
        var root=model.getRootPart();
        root.addChild(mesh,root.getChildGuids().size());
        var input=new CTextureInputExtension(mesh);
        mesh.addExtension(input,mesh.getExtensions().size());
        input.addTextureInput(new CTextureInput_ModelImage(input,image));
        var region=new CTextureInput_TextureAtlasRegion(input,atlas);
        region.setAtlasLocalToCanvasTransform(new CAffine(AffineTransform.getTranslateInstance(l-x,t-y)));
        input.addTextureInput(region);
        input.setCurrentTextureInputData(region);
        mesh.setTextureState(TextureState.TEXTURE_ATLAS);
        mesh.setVisible(true);
        var geometry=new GEditableMesh2(new GEditableMeshGuid(UUID.randomUUID()));
        geometry.setCoordType(CANVAS);
        geometry.setUseDelaunayTriangulation(false);
        var positions=new HashMap<Float,float[]>();
        String shapeAxis="ParamSumireGesture";
        int columns=2,rows=2;
        var gridFile=folder.resolve(id+".grid");
        if(Files.exists(gridFile)) {
            var lines=Files.readAllLines(gridFile);
            var dimensions=lines.get(0).split("\t");
            columns=Integer.parseInt(dimensions[0]);
            rows=Integer.parseInt(dimensions[1]);
            if(dimensions.length>2)shapeAxis=dimensions[2];
            for(String line:lines.subList(1,lines.size())) {
                var values=line.split("\t");
                if(values.length!=columns*rows*2+1)throw new IllegalStateException(id);
                var vertices=new float[values.length-1];
                for(int i=0;i<vertices.length;i++)vertices[i]=Float.parseFloat(values[i+1]);
                positions.put(Float.parseFloat(values[0]),vertices);
            }
        }
        var coords=new float[columns*rows*2];
        for(int rowIndex=0;rowIndex<rows;rowIndex++) {
            for(int col=0;col<columns;col++) {
                int i=rowIndex*columns+col;
                coords[i*2]=l+(r-l)*col/(float)(columns-1);
                coords[i*2+1]=t+(b-t)*rowIndex/(float)(rows-1);
                geometry.addPoint(coords[i*2],coords[i*2+1],MPoint2.PointType.NORMAL,i+1);
            }
        }
        var indices=new int[(rows-1)*(columns-1)*6];
        int offset=0;
        for(int rowIndex=0;rowIndex<rows-1;rowIndex++) {
            for(int col=0;col<columns-1;col++) {
                int a=rowIndex*columns+col,c=a+columns;
                System.arraycopy(new int[]{a,a+1,c+1,c+1,c,a},0,indices,offset,6);
                offset+=6;
                for(int[] pair:new int[][]{{a,a+1},{a+1,c+1},{c+1,c},{c,a},{a,c+1}})
                    geometry.addEdgeIfNotExists(pair[0],pair[1],MEdge.EdgeType.NORMAL,false);
            }
        }
        geometry.setNextPointUid(columns*rows+1);
        geometry.setUpdated();
        mesh.setEditableMesh(geometry);
        mesh.setUvs(coords.clone());
        mesh.setPositions(coords.clone());
        mesh.setIndices(indices);
        var base=new CArtMeshForm(mesh,order,1,coords.clone(),CANVAS);
        mesh.getKeyforms().clear();
        mesh.getKeyforms().add(base);
        var grid=new KeyformGridSource(mesh);
        mesh.setKeyformGridSource(grid);
        grid.setInitialKeyform(base.getGuid());
        var axes=new LinkedHashMap<CParameterGuid, Map<Float,Float>>();
        var shapeParameter=positions.isEmpty()?null:Objects.requireNonNull(parameters.get(shapeAxis),shapeAxis);
        if (!specs.isBlank() && !specs.equals("-")) {
            for(String spec:specs.split(";")){
                String[] axis=spec.split(":");
                var p=Objects.requireNonNull(parameters.get(axis[0]),axis[0]);
                var values=new LinkedHashMap<Float,Float>();
                for(String key:axis[1].split(",")){
                    String[] pair=key.split("=");
                    values.put(Float.parseFloat(pair[0]),Float.parseFloat(pair[1]));
                }
                axes.put(p.getGuid(),values);
                for(float key:values.keySet()) grid.addKey(key,p.getGuid());
            }
            for(var point:grid.getKeyformsOnGrid()){
                float opacity=1;
                float bend=0;
                float[] pose=null;
                for(var key:point.a().a()) {
                    opacity*=axes.get(key.getParameterGuid()).get(key.getValue());
                    if(rotation.length>0 && parameters.get(rotation[0]).getGuid().equals(key.getParameterGuid()))
                        bend=key.getValue();
                    if(shapeParameter!=null && shapeParameter.getGuid().equals(key.getParameterGuid()))
                        pose=positions.get(key.getValue());
                }
                var form=mesh.getKeyForm(point.b());
                form.setOpacity(opacity);
                if(pose!=null)form.setPositions(pose.clone());
                if(rotation.length>0) {
                    double pivotX=Double.parseDouble(rotation[1]), pivotY=Double.parseDouble(rotation[2]);
                    double angle=Math.toRadians(Double.parseDouble(rotation[3])*bend);
                    float[] shape=pose==null?coords.clone():pose.clone();
                    if(pose!=null) {
                        double u=(pivotX-l)/(r-l)*(columns-1), v=(pivotY-t)/(b-t)*(rows-1);
                        int col=Math.max(0,Math.min((int)Math.floor(u),columns-2));
                        int rowIndex=Math.max(0,Math.min((int)Math.floor(v),rows-2));
                        u-=col;
                        v-=rowIndex;
                        int at=2*(rowIndex*columns+col), below=at+2*columns;
                        pivotX=(1-v)*((1-u)*pose[at]+u*pose[at+2])
                              +v*((1-u)*pose[below]+u*pose[below+2]);
                        pivotY=(1-v)*((1-u)*pose[at+1]+u*pose[at+3])
                              +v*((1-u)*pose[below+1]+u*pose[below+3]);
                    }
                    for(int i=0;i<shape.length;i+=2) {
                        double dx=shape[i]-pivotX, dy=shape[i+1]-pivotY;
                        shape[i]=(float)(pivotX+dx*Math.cos(angle)-dy*Math.sin(angle));
                        shape[i+1]=(float)(pivotY+dx*Math.sin(angle)+dy*Math.cos(angle));
                    }
                    form.setPositions(shape);
                }
                form.setUpdated();
            }
        }
        mesh.setMeshUpdatedFlag__testImpl();
        x+=width+8;
        rowHeight=Math.max(rowHeight,height);
    }

    private void build(Path parts, Path out) throws Exception {
        model.getCanvas().setPixelSize(768,1152);
        model.getModelInfo().setOriginInPixels(new CPoint(384,576));
        model.getModelInfo().setPixelsPerUnit(768);
        if (model.getRootPart()==null) model.createRootPart();
        for(String line:Files.readAllLines(parts.resolve("parameters.tsv")).stream().skip(1).toList()) {
            String[] p=line.split("\t");
            parameter(p[0],p[1],Float.parseFloat(p[2]),Float.parseFloat(p[3]),Float.parseFloat(p[4]));
        }
        for(String line:Files.readAllLines(parts.resolve("layers.tsv")).stream().skip(1).toList())
            add(parts,line.split("\t",-1));
        for(String line:Files.readAllLines(parts.resolve("clipping.tsv")).stream().skip(1).toList()) {
            String[] pair=line.split("\t");
            var drawable=Objects.requireNonNull(drawables.get(pair[0]),pair[0]);
            var mask=Objects.requireNonNull(drawables.get(pair[1]),pair[1]);
            drawable.getClipGuidList().add(mask.getGuid());
        }
        var progress=Class.forName("com.live2d.util.a.a");
        var zero=progress.getMethod("e").invoke(null);
        for(var page:atlases)page.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress)
            .invoke(page,true,true,zero);
        model.updateVisibleAndLockHierarchy();
        model.updateParamInstance(false);
        model.updateModelInstances();
        Files.createDirectories(out);
        var path=out.resolve(NAME+".cmo3");
        if(!model.saveModel(path.toFile(),false))throw new IllegalStateException("CMO3 was not saved");
        var reopened=CModelSource.Companion.a(path.toFile(),false);
        reopened.getTextureManager().changeModelTextureInput_toAtlas();
        var settings=new CMocExportSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(384);settings.setOriginY(576);settings.setPixelsPerUnit(768);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();
        exporter.a(settings);
        var pack=(dE)exporter.getClass().getMethod("a",CModelSource.class,progress).invoke(exporter,reopened,zero);
        var bytes=new byte[pack.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=pack.a().get(i);
        Files.write(out.resolve(NAME+".moc3"),bytes);
        Files.writeString(out.resolve(NAME+".cdi3.json"),new CDisplayInfoJsonParser().a(reopened,true,true));
        for(int i=0;i<pack.b().size();i++){
            pack.b().get(i).getImage().writeImage(out.resolve(String.format("texture_%02d.png",i)).toFile());
        }
        System.out.printf("SDK 5.0, %d ArtMeshes, %d textures%n",reopened.getAllArtMeshes().size(),pack.b().size());
    }
    public static void main(String[] args) {
        try { new BuildSumireIndependent().build(Path.of(args[0]),Path.of(args[1])); System.exit(0); }
        catch(Throwable e) { e.printStackTrace(); System.exit(1); }
    }
}
