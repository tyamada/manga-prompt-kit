import java.awt.geom.AffineTransform;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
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

class SleeveCutouts {
    record Sprite(String name,float x,float y,float scale,int w,int h){}
    record Form(float[] xy,int order,float opacity,com.live2d.doc.CoordType coord,List<Integer> keys){}
    record Key(CParameterSource parameter,List<Float> values,com.live2d.cubism.doc.model.interpolator.KeyformBindingSource reference){}

    static List<Form> forms(CArtMeshSource mesh) {
        var grid=mesh.getKeyformGridSource();
        var forms=new ArrayList<Form>();
        for(var row:grid.getKeyformsOnGrid()){
            var source=mesh.getKeyforms().stream().filter(f->f.getGuid().equals(row.b())).findFirst().orElseThrow();
            var keys=new ArrayList<Integer>();
            for(var binding:grid.getKeyformBindings()){
                var key=row.a().a().stream().filter(k->k.getBinding()==binding).findFirst().orElseThrow();
                keys.add(binding.getKeys().indexOf(key.getValue()));
            }
            forms.add(new Form(source.getPositions().clone(), source.getDrawOrder(),source.getOpacity(),source.getCoordType(),keys));
        }
        return forms;
    }

    static List<Key> keys(CArtMeshSource mesh){
        return mesh.getKeyformGridSource().getKeyformBindings().stream().map(k->new Key(k.getParameter(),List.copyOf(k.getKeys()),k)).toList();
    }

    static void setKeys(CArtMeshSource mesh,List<Key> keys,List<Form> forms){
        var grid=new KeyformGridSource(mesh);
        mesh.setKeyformGridSource(grid);
        mesh.getKeyforms().clear();
        for(var k:keys){
            var binding=new KeyformBindingSource(grid);
            binding.setParameterGuid(k.parameter.getGuid());
            binding.setInterpolationType(k.reference.getInterpolationType());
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

    static CArtMeshSource sprite(CModelSource model,CArtMeshSource sibling,CTextureAtlas atlas,Sprite art,int tx,int ty,int rows,int cols,float[] artPoints) throws Exception {
        var loaded=ImageIO.read(new File(art.name+".png"));
        var buffered=new java.awt.image.BufferedImage(loaded.getWidth(),loaded.getHeight(),java.awt.image.BufferedImage.TYPE_INT_ARGB);
        var graphics=buffered.createGraphics();
        graphics.setComposite(java.awt.AlphaComposite.Src);
        graphics.drawImage(loaded,0,0,null);
        graphics.dispose();
        var image=CModelImage.Companion.a(model,art.name,new CImageResource(buffered,false),"右腕の演技",new CModelImageGuid(UUID.randomUUID()));
        var entry=new CTextureAtlas.ModelImageEntry(atlas,image.getGuid(),new CAffine());
        entry.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tx,ty)));
        atlas.getModelImages().add(entry);

        var mesh=new CArtMeshSource(model);
        mesh.setId(new CDrawableId(art.name));
        mesh.setLocalName(art.name);
        mesh.setTargetDeformerGuid(sibling.getTargetDeformerGuid());
        model.addParameterControllableSource(mesh);
        sibling.getParent().addChild(mesh,sibling.getParent().getChildren().indexOf(sibling)+1);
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
        edges.setCoordType(sibling.getDefaultKeyForm().getCoordType());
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



    record Band(String event,String sprite,float first,float last){}
    private static final float EDGE = .00006f;
    private static final double X_SCALE = 1.08;
    private static final double Y_SCALE = 1.053333333333;

    static int bindingIndex(List<Key> bindings,String id) {
        for(int i=0;i<bindings.size();i++)
            if(bindings.get(i).parameter.getId().toString().equals(id))return i;
        throw new IllegalArgumentException("Missing "+id);
    }

    static float[] lerp(float[] before,float[] after,float t){
        var out=before.clone();
        for(int i=0;i<out.length;i++)out[i]+=(after[i]-before[i])*t;
        return out;
    }

    static int ceiling(List<Float> values,float point){
        int index=Collections.binarySearch(values,point);
        if(index<0)index=-index-1;
        return Math.min(index,values.size()-1);
    }

    static Form at(List<Float> x,List<Form> forms,float pos){
        int right=ceiling(x,pos);
        if(right==0||x.get(right)==pos)return forms.get(right);
        var l=forms.get(right-1);
        var r=forms.get(right);
        float t=(pos-x.get(right-1))/(x.get(right)-x.get(right-1));
        if(l.order!=r.order||l.coord!=r.coord)throw new IllegalStateException("Uniform hand order expected");
        return new Form(lerp(l.xy,r.xy,t),l.order,l.opacity+(r.opacity-l.opacity)*t,l.coord,l.keys);
    }

    static float primaryWeight(float pos,List<Band> events){
        for(var event:events){
            if(pos<event.first-EDGE||pos>event.last+EDGE)continue;
            if(pos<event.first+EDGE)return Math.max(0,Math.min(1,(event.first+EDGE-pos)/(2*EDGE)));
            if(pos>event.last-EDGE)return Math.max(0,Math.min(1,(pos-event.last+EDGE)/(2*EDGE)));
            return 0;
        }
        return 1;
    }

    static void legacy(CArtMeshSource mesh,String path,List<Band> events) {
        var binding=new ArrayList<>(keys(mesh));
        int index=bindingIndex(binding,path);
        var original=binding.get(index);
        var edited=new TreeSet<>(original.values);
        for(var band:events){
            edited.add(band.first-EDGE);
            edited.add(band.first+EDGE);
            edited.add(band.last-EDGE);
            edited.add(band.last+EDGE);
        }
        var old=original.values;
        var next=List.copyOf(edited);
        binding.set(index,new Key(original.parameter,next,original.reference));
        var groups=new HashMap<List<Integer>,List<Form>>();
        for(var form:forms(mesh)){
            var ids=new ArrayList<>(form.keys);ids.remove(index);
            groups.computeIfAbsent(ids,unused->new ArrayList<>()).add(form);
        }
        var built=new ArrayList<Form>();
        for(var group:groups.values()){
            group.sort(Comparator.comparingInt(form->form.keys.get(index)));
            for(int i=0;i<next.size();i++){
                float phase=next.get(i);
                var q=at(old,group,phase);
                var ids=new ArrayList<>(q.keys);ids.set(index,i);
                built.add(new Form(q.xy,q.order,q.opacity*primaryWeight(phase,events),q.coord,ids));
            }
        }
        setKeys(mesh,binding,built);
    }


    record Card(String id, float first, float last, float phase, float x, float y, int width, int height) {}

    static float[] corners(Card card, Form form) {
        float centerX=0, centerY=0;
        for(int column=0;column<5;column++){
            int at=(5*5+column)*2;
            centerX+=form.xy[at]/5;
            centerY+=form.xy[at+1]/5;
        }
        var xy=new float[8];
        for(int row=0;row<=1;row++)for(int col=0;col<=1;col++){
            int vertex=(row*2+col)*2;
            xy[vertex]=centerX+(float)((card.x+col*card.width)/(1024*X_SCALE));
            xy[vertex+1]=centerY+(float)((card.y+row*card.height)/(1536*Y_SCALE));
        }
        return xy;
    }

    static void run(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model=CModelSource.Companion.a(new File(args[0]),false);
        model.setName("Koyomi VTube Studio v27 Sleeve Cutouts");
        var sleeve=(CArtMeshSource)model.getObject("FistGestureSleeve0");
        String path="ParamGesturePathR";
        var bindings=keys(sleeve);
        int pathIndex=bindingIndex(bindings,path);
        var original=bindings.get(pathIndex);
        var groups=new LinkedHashMap<List<Integer>,List<Form>>();
        for(var form:forms(sleeve)){
            var signature=new ArrayList<>(form.keys);signature.remove(pathIndex);
            groups.computeIfAbsent(signature,unused->new ArrayList<>()).add(form);
        }
        for(var row:groups.values())row.sort(Comparator.comparingInt(f->f.keys.get(pathIndex)));

        var cards=new ArrayList<Card>();
        for(String line:Files.readAllLines(Path.of("cutouts.tsv"))){
            var c=line.split("\t");
            cards.add(new Card(c[0],Float.parseFloat(c[1]),Float.parseFloat(c[2]),Float.parseFloat(c[3]),
                               Float.parseFloat(c[4]),Float.parseFloat(c[5]),Integer.parseInt(c[6]),Integer.parseInt(c[7])));
        }
        var atlas=new CTextureAtlas(model,"右袖・こぶしを下ろす途中",2048,2048);
        model.getTextureManager().addTextureAtlas(atlas,model.getTextureManager().getTextureAtlases().size());
        var refresh=List.of(atlas);
        for(int index=0;index<cards.size();index++){
            var card=cards.get(index);
            int tx=8+index%6*332,ty=8+index/6*350;
            Files.copy(Path.of("cutouts",card.id+".png"),Path.of(card.id+".png"),StandardCopyOption.REPLACE_EXISTING);
            var mesh=sprite(model,sleeve,atlas,new Sprite(card.id,0,0,1,card.width,card.height),tx,ty,1,1,
                new float[]{0,0,card.width,0,0,card.height,card.width,card.height});
            var keys=new ArrayList<>(bindings);
            var times=List.of(0f,card.first-EDGE,card.first+EDGE,card.last-EDGE,card.last+EDGE,4f);
            keys.set(pathIndex,new Key(original.parameter,times,original.reference));
            var output=new ArrayList<Form>();
            for(var row:groups.values()){
                var sample=at(original.values,row,card.phase);
                var fixed=corners(card,sample);
                for(int i=0;i<times.size();i++){
                    var indices=new ArrayList<>(sample.keys);
                    indices.set(pathIndex,i);
                    float alpha=(i==2||i==3)?sample.opacity:0;
                    output.add(new Form(fixed,sample.order,alpha,sample.coord,indices));
                }
            }
            setKeys(mesh,keys,output);
        }
        legacy(sleeve,path,List.of(new Band("cutouts","",cards.getFirst().first,cards.getLast().last)));
        var progress=Class.forName("com.live2d.util.a.a");
        var noProgress=progress.getMethod("e").invoke(null);
        for(var changed:refresh)
            changed.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(changed,true,true,noProgress);
        model.updateModelInstances();
        if(!model.saveModel(new File("koyomi-vts-v27.cmo3"),false))throw new IllegalStateException("CMO3 save failed");
        var option=new CMocExportSetting();
        option.setExportFormat(CMocExportFormat.V5_00_00);
        option.setExportInvisiblePart(true);option.setExportInvisibleArtMesh(true);option.setExportInvisibleAlias(true);
        option.setOriginX(1600);option.setOriginY(2400);option.setPixelsPerUnit(1024);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();exporter.a(option);
        var data=(dE)exporter.getClass().getMethod("a",CModelSource.class,progress).invoke(exporter,model,noProgress);
        var bytes=new byte[data.a().size()];for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(Path.of("koyomi-vts-v27.moc3"),bytes);
        Files.writeString(Path.of("koyomi-vts-v27.cdi3.json"),new CDisplayInfoJsonParser().a(model,true,true));
        for(int i=0;i<data.b().size();i++)data.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
    }
    public static void main(String[] args){
        try{run(args);System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}
    }
}
