// Adapted from Kurumi art-revision-v1/source/RebuildKurumi.java in this repository.
package nagi;

import java.awt.geom.AffineTransform;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.interpolator.*;
import com.live2d.cubism.doc.model.param.CParameterSource;
import com.live2d.cubism.doc.model.texture.modelImage.CModelImage;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.graphics.CImageResource;
import com.live2d.graphics3d.editableMesh.*;
import com.live2d.type.*;
import com.live2d.doc.CoordType;

class BuildNagi {
    static final String NAME = "nagi-fullbody-new-art-v1";
    static final CDeformerGuid ROOT = CDeformerGuid.Companion.a();
    static final CoordType CANVAS = new CoordType("Canvas");
    static final CoordType LOCAL = new CoordType("DeformerLocal");
    static final float X0 = -112, Y0 = -112, WIDTH = 864, HEIGHT = 1248;
    record Sprite(String name,float x,float y,float scale,int w,int h){}
    record Form(float[] xy,int order,float opacity,CoordType coord,List<Integer> keys){}
    record Key(CParameterSource parameter,List<Float> values,KeyformBindingSource reference){}

    static void setKeys(CArtMeshSource mesh,List<Key> keys,List<Form> forms){
        var grid=new KeyformGridSource(mesh);
        mesh.setKeyformGridSource(grid);
        mesh.getKeyforms().clear();
        for(var k:keys){
            var binding=new KeyformBindingSource(grid);
            binding.setParameterGuid(k.parameter.getGuid());
            binding.setInterpolationType(k.reference==null?InterpolationType.LINEAR:k.reference.getInterpolationType());
            binding.setKeys(new ArrayList<>(k.values));
            grid.getKeyformBindings().add(binding);
        }
        forms.sort((a,b)->{
            for(int i=a.keys.size()-1;i>=0;i--){
                int result=Integer.compare(a.keys.get(i),b.keys.get(i));
                if(result!=0)return result;
            }
            return 0;
        });
        for(var f:forms){
            var form=new CArtMeshForm(mesh,f.order,f.opacity,f.xy,f.coord);
            mesh.getKeyforms().add(form);
            var key=new ArrayList<KeyOnParameter>();
            for(int i=0;i<f.keys.size();i++)key.add(new KeyOnParameter(grid.getKeyformBindings().get(i),f.keys.get(i)));
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(new KeyformGridAccessKey(key),form.getGuid()));
        }
    }

    static CArtMeshSource sprite(CModelSource model,CTextureAtlas atlas,Sprite art,int tx,int ty,int rows,int cols,float[] artPoints) throws Exception {
        var loaded=ImageIO.read(new File(art.name+".png"));
        var buffered=new java.awt.image.BufferedImage(loaded.getWidth(),loaded.getHeight(),java.awt.image.BufferedImage.TYPE_INT_ARGB);
        var graphics=buffered.createGraphics();
        graphics.setComposite(java.awt.AlphaComposite.Src);
        graphics.drawImage(loaded,0,0,null);
        graphics.dispose();
        var image=CModelImage.Companion.a(model,art.name,new CImageResource(buffered,false),"瀬尾凪 新規全身原画",new CModelImageGuid(UUID.randomUUID()));
        var entry=new CTextureAtlas.ModelImageEntry(atlas,image.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tx,ty)));
        atlas.getModelImages().add(entry);

        var mesh=new CArtMeshSource(model);
        mesh.setId(new CDrawableId(art.name));
        mesh.setLocalName(art.name);
        mesh.setTargetDeformerGuid(ROOT);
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



    static Key parameter(CModelSource model,String id,String label,float min,float max,float neutral) {
        var parameter = new CParameterSource(new CParameterId(id),label,min,max,neutral,
            "",null,CParameterSource.Type.NORMAL);
        model.getParameterSourceSet().add(parameter,model.getParameterSourceSet().getSources().size());
        model.getRootParameterGroup().add(parameter,model.getRootParameterGroup().getChildGuids().size());
        return new Key(parameter, min == neutral ? List.of(min,max) : List.of(min,neutral,max), null);
    }

    static float fade(float x) {
        float t=Math.max(0,Math.min(1,x));
        return t*t*(3-2*t);
    }

    static void deform(String id,float key,float[] p,int i) {
        float x=p[i],y=p[i+1];
        float head = 1-fade((y-175)/90);
        float upper = 1-fade((y-209)/710);
        float center = fade((y-195)/160)*(1-fade((y-360)/320));
        float v=key/30;
        switch(id) {
            case "ParamAngleX" -> p[i] += (14f + (x-320)*.081f)*head*v;
            case "ParamAngleY" -> p[i+1] += (12f+(y-150)*.04f)*head*v;
            case "ParamAngleZ" -> {
                p[i] -= (y-166)*.18f*head*v;
                p[i+1] += (x-320)*.18f*head*v;
            }
            case "ParamBreath" -> {
                p[i] += (x-320)*.018f*key*center;
                p[i+1] -= 7f*key*center;
            }
            case "ParamBodyAngleX" -> p[i] += 42f*upper*v;
            case "ParamBodyAngleY" -> p[i+1] += 32f*upper*v;
            case "ParamBodyAngleZ" -> {
                p[i] -= (y-426)*.18f*upper*v;
                p[i+1] += (x-320)*.18f*upper*v;
            }
        }
    }

    static CDeformerGuid addWarp(CModelSource model,CDeformerGuid parent,Key key) {
        var warp=new CWarpDeformerSource(model);
        String id=key.parameter.getId().toString();
        warp.setId(new CDeformerId("Warp"+id.substring(5)));
        warp.setLocalName(key.parameter.getName());
        warp.setTargetDeformerGuid(parent);
        model.getDeformerSourceSet().add(warp,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(warp,model.getRootPart().getChildren().size());
        int rows=12,cols=6;
        warp.setRow(rows);
        warp.setCol(cols);
        var grid=new KeyformGridSource(warp);
        warp.setKeyformGridSource(grid);
        warp.getKeyforms().clear();
        var binding=new KeyformBindingSource(grid);
        binding.setParameterGuid(key.parameter.getGuid());
        binding.setInterpolationType(InterpolationType.LINEAR);
        binding.setKeys(new ArrayList<>(key.values));
        grid.getKeyformBindings().add(binding);
        boolean root=parent.equals(ROOT);
        for(int at=0;at<key.values.size();at++) {
            var form=new CWarpDeformerForm(warp,null,root?CANVAS:LOCAL);
            float[] p=points(X0,Y0,WIDTH,HEIGHT,rows,cols);
            for(int i=0;i<p.length;i+=2) deform(id,key.values.get(at),p,i);
            form.setPositions(root?p:local(p));
            form.setOpacity(1);
            warp.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(
                new KeyformGridAccessKey(List.of(new KeyOnParameter(binding,at))),form.getGuid()));
        }
        return warp.getGuid();
    }

    static float[] local(float[] p) {
        float[] result=p.clone();
        for(int i=0;i<p.length;i+=2) {
            result[i]=(p[i]-X0)/WIDTH;
            result[i+1]=(p[i+1]-Y0)/HEIGHT;
        }
        return result;
    }

    static float[] points(float x,float y,float w,float h,int rows,int cols) {
        float[] p=new float[(rows+1)*(cols+1)*2];
        for(int r=0;r<=rows;r++) for(int c=0;c<=cols;c++) {
            int i=2*(r*(cols+1)+c);
            p[i]=x+w*c/cols;
            p[i+1]=y+h*r/rows;
        }
        return p;
    }

    record Flow(int width,int height,float[] data) {
        static Flow load(Path path) throws Exception {
            if (!Files.isRegularFile(path)) return null;
            var values=java.nio.ByteBuffer.wrap(Files.readAllBytes(path));
            int w=values.getInt(),h=values.getInt();
            float[] data=new float[w*h*2];
            values.asFloatBuffer().get(data);
            return new Flow(w,h,data);
        }

        void apply(float[] xy,float blend) {
            for(int i=0;i<xy.length;i+=2) {
                float fx=Math.max(0,Math.min(width-1.001f,xy[i]*width/640f));
                float fy=Math.max(0,Math.min(height-1.001f,xy[i+1]*height/1024f));
                int x=(int)fx,y=(int)fy;
                float dx=fx-x,dy=fy-y;
                for(int axis=0;axis<2;axis++) {
                    int a=2*(y*width+x)+axis;
                    int b=a+2*width;
                    float top=data[a]*(1-dx)+data[a+2]*dx;
                    float bottom=data[b]*(1-dx)+data[b+2]*dx;
                    xy[i+axis]+=blend*(top*(1-dy)+bottom*dy);
                }
            }
        }
    }

    // Keep one cel fully opaque during the overlap. The upper cel takes
    // over before the lower cel fades, avoiding a full-body opacity pulse.
    static final float[] FADE_IN = {0,.03f,.10f,.30f,.78f,1,1,1,1};
    static final float[] FADE_OUT = {1,1,1,1,1,1,.25f,.04f,0};
    static float celOpacity(float phase) {
        if(phase<=-1||phase>=1) return 0;
        if(phase==0) return 1;
        return phase<0?FADE_IN[Math.round((phase+1)*8)]:FADE_OUT[Math.round(phase*8)];
    }

    public static void main(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model=new CModelSource("瀬尾凪 新規全身原画 v1",false);
        model.getCanvas().setPixelSize(640,1024);
        var pose=parameter(model,"ParamNagiArtPose","修正全身原画",0,20,0);
        var tracked=new LinkedHashMap<String,Key>();
        tracked.put("EyeL",new Key(parameter(model,"ParamEyeLOpen","左目開閉",0,1,1).parameter,List.of(0f,.5f,1f),null));
        tracked.put("EyeR",new Key(parameter(model,"ParamEyeROpen","右目開閉",0,1,1).parameter,List.of(0f,.5f,1f),null));
        tracked.put("Mouth",parameter(model,"ParamMouthOpenY","口の開閉",0,1,0));
        tracked.put("MouthForm",parameter(model,"ParamMouthForm","口の形",-1,1,0));
        tracked.put("BrowL",parameter(model,"ParamBrowLY","左眉の上下",-1,1,0));
        tracked.put("BrowR",parameter(model,"ParamBrowRY","右眉の上下",-1,1,0));
        tracked.put("GazeX",parameter(model,"ParamEyeBallX","視線 左右",-1,1,0));
        tracked.put("GazeY",parameter(model,"ParamEyeBallY","視線 上下",-1,1,0));
        CDeformerGuid parent=ROOT;
        for(String id:List.of("ParamBodyAngleX","ParamBodyAngleY","ParamBodyAngleZ","ParamBreath",
                             "ParamAngleX","ParamAngleY","ParamAngleZ")) {
            boolean breath=id.equals("ParamBreath");
            var key=parameter(model,id,id,breath?0:-30,breath?1:30,0);
            parent=addWarp(model,parent,key);
        }
        var pages=new ArrayList<CTextureAtlas>();
        CTextureAtlas atlas=null;
        int tx=8,ty=8,rowHeight=0;
        int loadedCel=-1;
        Flow preceding=null,following=null;
        for(String row:Files.readAllLines(Path.of("sprites.tsv"))) {
            var f=row.split("\t");
            int cel=Integer.parseInt(f[0]);
            String name=f[1],type=f[2];
            if(cel!=loadedCel) {
                preceding=Flow.load(Path.of(String.format("flow%02dL.bin",cel)));
                following=Flow.load(Path.of(String.format("flow%02dR.bin",cel)));
                loadedCel=cel;
            }
            int x=Integer.parseInt(f[3]),y=Integer.parseInt(f[4]);
            var image=ImageIO.read(new File(name+".png"));
            int w=image.getWidth(),h=image.getHeight();
            if(tx+w+8>2048) {tx=8;ty+=rowHeight+8;rowHeight=0;}
            if(atlas==null||ty+h+8>2048) {
                atlas=new CTextureAtlas(model,"修正原画 "+(pages.size()+1),2048,2048);
                model.getTextureManager().addTextureAtlas(atlas,pages.size());
                pages.add(atlas);
                tx=8;ty=8;rowHeight=0;
            }
            boolean layer = type.startsWith("Layer");
            int rows = layer ? Math.max(3, (h + 19) / 20) : 3;
            int cols = layer ? Math.max(3, (w + 19) / 20) : 3;
            var vertices = points(x, y, w, h, rows, cols);
            var mesh = sprite(model, atlas, new Sprite(name, x, y, 1, w, h),
                              tx, ty, rows, cols, vertices);
            mesh.setTargetDeformerGuid(parent);
            var visibility = new ArrayList<Float>();
            if (cel > 0) {
                visibility.add(cel - 1f);
                if (preceding != null) for (int step = 7; step > 0; step--) visibility.add(cel - step / 8f);
            }
            visibility.add((float) cel);
            if (cel < 20) {
                if (following != null) for (int step = 1; step < 8; step++) visibility.add(cel + step / 8f);
                visibility.add(cel + 1f);
            }
            boolean low = type.endsWith("Low");
            boolean high = type.endsWith("High");
            boolean half = type.endsWith("Half");
            String feature = low ? type.substring(0, type.length() - 3) :
                             high || half ? type.substring(0, type.length() - 4) : type;
            var keys = new ArrayList<Key>();
            keys.add(new Key(pose.parameter, visibility, null));
            if (!layer) keys.add(Objects.requireNonNull(tracked.get(feature), feature));
            boolean openMouth = feature.equals("Mouth");
            if (openMouth) keys.add(tracked.get("MouthForm"));
            int order = layer ? Integer.parseInt(type.substring(5)) - 200 :
                feature.startsWith("Eye") ? 202 : feature.equals("Mouth") ? 205 :
                feature.startsWith("Brow") ? 199 : feature.equals("MouthForm") ? 204 : 196;
            // Shift the whole draw-order band for the higher incoming drawing.
            // This avoids interleaving its separate sleeve and body layers with
            // the previous drawing before their silhouettes meet.
            order = (order / 5) + cel * 47;
            var forms = new ArrayList<Form>();
            for (int a = 0; a < visibility.size(); a++) {
                float phase = visibility.get(a) - cel;
                float opacity = celOpacity(phase);
                var deformed = vertices.clone();
                Flow flow = phase < 0 ? preceding : following;
                if (flow != null && phase != 0) flow.apply(deformed, Math.abs(phase) * .83f);
                var geometry = local(deformed);
                if (layer) {
                    forms.add(new Form(geometry, order, opacity, LOCAL, List.of(a)));
                } else if (openMouth) {
                    float center = (x + w/2f - X0)/WIDTH;
                    for (int shape=0; shape<3; shape++) {
                        var adjusted = geometry.clone();
                        for (int vertex=0; vertex<adjusted.length; vertex+=2)
                            adjusted[vertex] = center + (adjusted[vertex]-center)*(1+(shape-1)*.16f);
                        forms.add(new Form(adjusted,order,0,LOCAL,List.of(a,0,shape)));
                        forms.add(new Form(adjusted.clone(),order,opacity,LOCAL,List.of(a,1,shape)));
                    }
                } else {
                    var values = keys.get(1).values;
                    int active = half ? 1 : feature.startsWith("Eye") || low ? 0 : values.size() - 1;
                    for (int b = 0; b < values.size(); b++) {
                        forms.add(new Form(geometry.clone(), order, b == active ? opacity : 0, LOCAL, List.of(a, b)));
                    }
                }
            }
            setKeys(mesh,keys,forms);
            tx+=w+8;
            rowHeight=Math.max(rowHeight,h);
        }

        var progress=Class.forName("com.live2d.util.a.a");
        var zero=progress.getMethod("e").invoke(null);
        for(var page:pages) page.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress)
            .invoke(page,true,true,zero);
        model.updateModelInstances();
        var output=new File(NAME+".cmo3");
        if(!model.saveModel(output,false)) throw new IllegalStateException("CMO3 save failed");
        var reloaded=CModelSource.Companion.a(output,false);
        var settings=new CMocExportSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setExportInvisiblePart(true);
        settings.setExportInvisibleArtMesh(true);
        settings.setOriginX(320);
        settings.setOriginY(512);
        settings.setPixelsPerUnit(640);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();
        exporter.a(settings);
        var pack=(dE) exporter.getClass().getMethod("a",CModelSource.class,progress)
            .invoke(exporter,reloaded,zero);
        var bytes=new byte[pack.a().size()];
        for(int i=0;i<bytes.length;i++) bytes[i]=pack.a().get(i);
        Files.write(Path.of(NAME+".moc3"),bytes);
        Files.writeString(Path.of(NAME+".cdi3.json"),new CDisplayInfoJsonParser().a(reloaded,true,true));
        for(int i=0;i<pack.b().size();i++) pack.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
        System.out.println("Saved " + output + " and " + pack.b().size() + " SDK 5.0 textures");
        System.exit(0);
    }
}
