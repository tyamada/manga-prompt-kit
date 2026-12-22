import java.awt.geom.AffineTransform;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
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

class BuildBody {
    static final String NAME = "kurumi-3d-bone-bow-art-aligned-v1";
    static final CDeformerGuid ROOT = CDeformerGuid.Companion.a();
    static final CoordType CANVAS = new CoordType("Canvas");
    static final CoordType LOCAL = new CoordType("DeformerLocal");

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
        var image=CModelImage.Companion.a(model,art.name,new CImageResource(buffered,false),"三輪くるみ 全身原画",new CModelImageGuid(UUID.randomUUID()));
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

    static float[] points(float x,float y,float w,float h,int rows,int cols) {
        float[] p=new float[(rows+1)*(cols+1)*2];
        for(int r=0;r<=rows;r++) for(int c=0;c<=cols;c++) {
            int i=2*(r*(cols+1)+c);
            p[i]=x+w*c/cols;
            p[i+1]=y+h*r/rows;
        }
        return p;
    }

    static CDeformerGuid addTurnWarp(CModelSource model,CDeformerGuid parent,String name,
                                     Key key,int rows,int cols,List<float[]> points,List<Float> opacities) {
        return addWarp(model,parent,name,List.of(key),rows,cols,points,opacities);
    }

    static void addBindings(KeyformGridSource grid,List<Key> keys) {
        for(var key:keys) {
            var binding=new KeyformBindingSource(grid);
            binding.setParameterGuid(key.parameter.getGuid());
            binding.setInterpolationType(InterpolationType.LINEAR);
            binding.setKeys(new ArrayList<>(key.values));
            grid.getKeyformBindings().add(binding);
        }
    }

    static KeyformGridAccessKey gridIndex(KeyformGridSource grid,List<Key> keys,int index) {
        var bindings=new ArrayList<KeyOnParameter>();
        for(int i=0;i<keys.size();i++) {
            int count=keys.get(i).values.size();
            bindings.add(new KeyOnParameter(grid.getKeyformBindings().get(i),index%count));
            index/=count;
        }
        return new KeyformGridAccessKey(bindings);
    }

    static CDeformerGuid addWarp(CModelSource model,CDeformerGuid parent,String name,
                                 List<Key> keys,int rows,int cols,List<float[]> points,List<Float> opacities) {
        var warp=new CWarpDeformerSource(model);
        warp.setId(new CDeformerId(name));
        warp.setLocalName(name);
        warp.setTargetDeformerGuid(parent);
        model.getDeformerSourceSet().add(warp,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(warp,model.getRootPart().getChildren().size());
        warp.setRow(rows);
        warp.setCol(cols);
        var grid=new KeyformGridSource(warp);
        warp.setKeyformGridSource(grid);
        warp.getKeyforms().clear();
        addBindings(grid,keys);
        for(int at=0;at<points.size();at++) {
            var form=new CWarpDeformerForm(warp,null,LOCAL);
            form.setPositions(points.get(at));
            form.setOpacity(opacities.get(at));
            warp.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(
                gridIndex(grid,keys,at),form.getGuid()));
        }
        return warp.getGuid();
    }

    record Box(float x,float y,float width,float height) {}

    static CDeformerGuid rotation(CModelSource model,CDeformerGuid parent,String name,List<Key> keys,
                                     float[] xs,float[] ys,float[] angles,float handle) {
        var rot=new CRotationDeformerSource(model);
        rot.setId(new CDeformerId(name));
        rot.setLocalName(name);
        rot.setTargetDeformerGuid(parent);
        rot.setBaseAngle(0);
        rot.setHandleLengthOnCanvas(handle);
        model.getDeformerSourceSet().add(rot,model.getDeformerSourceSet().getSources().size());
        model.getRootPart().addChild(rot,model.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(rot);
        rot.setKeyformGridSource(grid);
        rot.getKeyforms().clear();
        addBindings(grid,keys);
        for(int i=0;i<xs.length;i++) {
            var form=new CRotationDeformerForm(rot,null,parent.equals(ROOT)?CANVAS:LOCAL);
            form.setOriginX(xs[i]);
            form.setOriginY(ys[i]);
            form.setAngle(angles[i]);
            form.setScale(1);
            form.setOpacity(1);
            rot.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(
                gridIndex(grid,keys,i),form.getGuid()));
        }
        return rot.getGuid();
    }

    static float[] dimensions(String[] cells) {
        float[] values=new float[cells.length];
        for(int i=0;i<cells.length;i++) values[i]=Float.parseFloat(cells[i]);
        return values;
    }

    record Parent(CDeformerGuid guid,Box box,float x,float y) {}

    static void createBones(CModelSource model,Key key,Map<String,Parent> parts) throws Exception {
        var rotations=new HashMap<String,CDeformerGuid>();
        var positions=new HashMap<String,float[]>();
        var fingerForms=new HashMap<String,String[]>();
        var controls=new LinkedHashMap<String,Key>();
        for(String line:Files.readAllLines(Path.of("finger-forms.tsv"))) {
            var row=line.split("\t");
            fingerForms.put(row[0],row);
            controls.computeIfAbsent(row[1],id->parameter(model,id,row[2],-1,1,0));
        }
        for(String line:Files.readAllLines(Path.of("bone-forms.tsv"))) {
            String[] cells=line.split("\t");
            String id=cells[0],parent=cells[1];
            float[] form=dimensions(Arrays.copyOfRange(cells,2,cells.length));
            int neutralCount=key.values.size();
            if(form.length!=neutralCount*8) throw new IllegalStateException(id+" bone forms");
            var finger=fingerForms.get(id);
            List<Key> keys=List.of(key);
            int neutralIndex=0;
            if(finger!=null) {
                var alternate=dimensions(Arrays.copyOfRange(finger,3,finger.length));
                if(alternate.length!=form.length*2) throw new IllegalStateException(id+" finger forms");
                var combined=new float[form.length*3];
                System.arraycopy(alternate,0,combined,0,form.length);
                System.arraycopy(form,0,combined,form.length,form.length);
                System.arraycopy(alternate,form.length,combined,form.length*2,form.length);
                form=combined;
                keys=List.of(key,controls.get(finger[1]));
                neutralIndex=neutralCount;
            }
            int count=form.length/8;
            float[] x=new float[count],y=new float[count],a=new float[count];
            for(int i=0;i<count;i++){
                x[i]=form[8*i]; y[i]=form[8*i+1]; a[i]=form[8*i+2];
            }
            var rot=rotation(model,parent.isEmpty()?ROOT:rotations.get(parent),
                             "R_"+id,keys,x,y,a,40);
            rotations.put(id,rot);
            float[] center=parent.isEmpty()?new float[]{x[neutralIndex],y[neutralIndex]}:
                new float[]{positions.get(parent)[0]+x[neutralIndex],positions.get(parent)[1]+y[neutralIndex]};
            positions.put(id,center);
            // The warp is a child of this rotation only. Child joints use the
            // 3D-calculated pivots projected directly into the parent rotation.
            boolean face=id.equals("Head");
            var box=face ? new Box(-280,-380,560,500) : new Box(-460,-500,920,1000);
            int rows=face ? 13 : 2, cols=face ? 8 : 2;
            var forms=new ArrayList<float[]>();
            for(int i=0;i<count;i++){
                float[] grid=points(box.x,box.y,box.width,box.height,rows,cols);
                int offset=8*i+3;
                for(int j=0;j<grid.length;j+=2){
                    float u=grid[j],v=grid[j+1];
                    if(face) {
                        float faceWeight=(float)Math.exp(-Math.pow((v+103f)/105f,2)-Math.pow(u/112f,2));
                        v+=form[offset+4]*17f*faceWeight;
                    }
                    grid[j]=form[offset]*u+form[offset+1]*v;
                    grid[j+1]=form[offset+2]*u+form[offset+3]*v;
                }
                forms.add(grid);
            }
            var warp=addWarp(model,rot,"W_"+id,keys,rows,cols,forms,Collections.nCopies(count,1f));
            parts.put(id,new Parent(warp,box,center[0],center[1]));
            if(face){
                // The painted bow already includes perspective. Only the
                // projected head joint, not the face plane warp, carries it.
                var paintBox=new Box(-380,-680,760,1400);
                var identity=points(paintBox.x,paintBox.y,paintBox.width,paintBox.height,2,2);
                var paint=addTurnWarp(model,rot,"W_BowPaintRegistration",key,2,2,
                                      Collections.nCopies(count,identity),Collections.nCopies(count,1f));
                parts.put("BowPaintAnchor",new Parent(paint,paintBox,center[0],center[1]));
            }
        }
    }

    public static void main(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model=new CModelSource("三輪くるみ 全身3Dボーン版 v1 おじぎの腕と手 原画合わせ",false);
        model.getCanvas().setPixelSize(1282,1824);
        var base=parameter(model,"ParamKurumiFullBody","全身3Dボーン動作",0,4,0);
        var samples=dimensions(Files.readString(Path.of("key-values.tsv")).strip().split("\t"));
        var values=new ArrayList<Float>();
        for(float sample:samples) values.add(sample);
        var key=new Key(base.parameter,values,null);
        var parents=new HashMap<String,Parent>();
        createBones(model,key,parents);
        var palmMark=parameter(model,"ParamKurumiPalmMarks","右手の掌の描線",0,1,0);
        int finalBowPlate=Integer.parseInt(Files.readString(Path.of("bow-plate-count.txt")).strip());
        var bowPaint=parameter(model,"ParamKurumiBowPaint","おじぎ頭部の描画",0,finalBowPlate,0);
        var atlas=new CTextureAtlas(model,"新作原画のテクスチャ",2048,2048);
        model.getTextureManager().addTextureAtlas(atlas,0);
        var pages=new ArrayList<CTextureAtlas>();
        pages.add(atlas);
        int tx=8,ty=8,band=0;
        for(String line:Files.readAllLines(Path.of("parts.tsv"))) {
            String[] f=line.split("\t");
            String name=f[0],role=f[1];
            float[] p=dimensions(Arrays.copyOfRange(f,2,f.length));
            int width=(int)p[2],height=(int)p[3],order=(int)p[4];
            if(tx+width+8>2048){tx=8;ty+=band+8;band=0;}
            if(ty+height+8>2048){
                atlas=new CTextureAtlas(model,"新作原画のテクスチャ "+(pages.size()+1),2048,2048);
                model.getTextureManager().addTextureAtlas(atlas,pages.size());
                pages.add(atlas);
                tx=8;ty=8;band=0;
            }
            int rows=Math.max(2,height/47),cols=Math.max(2,width/47);
            float[] artPoints=points(p[0],p[1],width,height,rows,cols);
            var mesh=sprite(model,atlas,new Sprite(name,p[0],p[1],1,width,height),tx,ty,rows,cols,artPoints);
            var parent=Objects.requireNonNull(parents.get(role),role);
            mesh.setTargetDeformerGuid(parent.guid);
            for(int i=0;i<artPoints.length;i+=2) {
                artPoints[i]=(artPoints[i]-parent.x-parent.box.x)/parent.box.width;
                artPoints[i+1]=(artPoints[i+1]-parent.y-parent.box.y)/parent.box.height;
            }
            var forms=new ArrayList<Form>();
            if(name.equals("PalmLinesR")){
                forms.add(new Form(artPoints.clone(),order,0f,LOCAL,List.of(0)));
                forms.add(new Form(artPoints.clone(),order,1f,LOCAL,List.of(1)));
                setKeys(mesh,List.of(palmMark),forms);
            } else if(role.equals("BowPaintAnchor")){
                int frame=Integer.parseInt(name.substring("BowPaint".length()));
                // Keep one painted plate visible except within a very narrow
                // transition window between adjacent sampled drawings.
                var marks=new ArrayList<Float>(List.of(0f,frame-.501f,frame-.499f));
                var opacity=new ArrayList<Float>(List.of(0f,0f,1f));
                if(frame<finalBowPlate){
                    marks.addAll(List.of(frame+.499f,frame+.501f,(float)finalBowPlate));
                    opacity.addAll(List.of(1f,0f,0f));
                } else {
                    marks.add((float)finalBowPlate);
                    opacity.add(1f);
                }
                var paintKey=new Key(bowPaint.parameter,marks,null);
                for(int i=0;i<marks.size();i++) forms.add(new Form(artPoints.clone(),order,opacity.get(i),LOCAL,List.of(i)));
                setKeys(mesh,List.of(paintKey),forms);
            } else if(role.equals("Head")||role.startsWith("Pony")){
                var hideKey=new Key(bowPaint.parameter,List.of(0f,.499f,.501f,(float)finalBowPlate),null);
                for(int i=0;i<4;i++) forms.add(new Form(artPoints.clone(),order,i<2?1f:0f,LOCAL,List.of(i)));
                setKeys(mesh,List.of(hideKey),forms);
            } else {
                forms.add(new Form(artPoints.clone(),order,1f,LOCAL,List.of()));
                setKeys(mesh,List.of(),forms);
            }
            tx+=width+8;
            band=Math.max(band,height);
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
        settings.setOriginX(641);
        settings.setOriginY(912);
        settings.setPixelsPerUnit(862);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();
        exporter.a(settings);
        var pack=(dE) exporter.getClass().getMethod("a",CModelSource.class,progress)
            .invoke(exporter,reloaded,zero);
        var bytes=new byte[pack.a().size()];
        for(int i=0;i<bytes.length;i++) bytes[i]=pack.a().get(i);
        Files.write(Path.of(NAME+".moc3"),bytes);
        Files.writeString(Path.of(NAME+".cdi3.json"),new CDisplayInfoJsonParser().a(reloaded,true,true));
        for(int i=0;i<pack.b().size();i++) pack.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
        System.out.println("EXPORTED");
        System.exit(0);
    }
}
