import java.awt.geom.AffineTransform;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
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

class KurumiCels {
    record Sprite(String name,float x,float y,float scale,int w,int h){}
    record Form(float[] xy,int order,float opacity,com.live2d.doc.CoordType coord,List<Integer> keys){}
    record Key(CParameterSource parameter,List<Float> values,com.live2d.cubism.doc.model.interpolator.KeyformBindingSource reference){}

    static CParameterSource addParameter(CModelSource model,String id,String name,int min,int max) {
        var p=new CParameterSource(new CParameterId(id),name,min,max,0,"",null,CParameterSource.Type.NORMAL);
        model.getParameterSourceSet().add(p,model.getParameterSourceSet().getSources().size());
        model.getRootParameterGroup().add(p,model.getRootParameterGroup().getChildGuids().size());
        return p;
    }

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

    static void switchMesh(CArtMeshSource mesh,List<Key> existing,List<Form> originals,Key pose,boolean raised){
        var grid=new ArrayList<>(existing);
        grid.add(pose);
        var output=new ArrayList<Form>();
        for(var form:originals)for(int state=0;state<pose.values.size();state++){
            var at=new ArrayList<>(form.keys);
            at.add(state);
            output.add(new Form(form.xy.clone(),form.order,(raised==(state!=0))?form.opacity:0,form.coord,at));
        }
        setKeys(mesh,grid,output);
    }

    static CArtMeshSource sprite(CModelSource model,CArtMeshSource sibling,CTextureAtlas atlas,Sprite art,int tx,int ty,int rows,int cols,float[] artPoints) throws Exception {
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



    static Key selector(CModelSource m,String id,String label,int count) {
        var values=new ArrayList<Float>();
        for(int i=0;i<=count;i++) values.add((float)i);
        return new Key(addParameter(m,id,label,0,count),values,null);
    }

    record Joint(CDeformerGuid guid,float x,float y){}
    static Joint rotation(CModelSource m,Joint parent,String id,float x,float y,Key key,boolean warpParent){
        var d=new CRotationDeformerSource(m);
        d.setId(new CDeformerId(id));
        d.setLocalName(id);
        d.setTargetDeformerGuid(parent.guid);
        m.getDeformerSourceSet().add(d,m.getDeformerSourceSet().getSources().size());
        var part=m.getRootPart();
        part.addChild(d,part.getChildren().size());
        d.setHandleLengthOnCanvas(68);
        var grid=new KeyformGridSource(d);
        d.setKeyformGridSource(grid);
        d.getKeyforms().clear();
        var bind=new KeyformBindingSource(grid);
        bind.setParameterGuid(key.parameter.getGuid());
        bind.setInterpolationType(InterpolationType.LINEAR);
        bind.setKeys(new ArrayList<>(key.values));
        grid.getKeyformBindings().add(bind);
        for(int i=0;i<key.values.size();i++){
            var form=new CRotationDeformerForm(d,null,new com.live2d.doc.CoordType("DeformerLocal"));
            form.setOriginX(warpParent?(x+128)/1920:x-parent.x);
            form.setOriginY(warpParent?(y+128)/3712:y-parent.y);
            form.setAngle(key.values.get(i));
            form.setScale(1);
            form.setOpacity(1);
            d.getKeyforms().add(form);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(
                new KeyformGridAccessKey(List.of(new KeyOnParameter(bind,i))),form.getGuid()));
        }
        return new Joint(d.getGuid(),x,y);
    }

    static float coord(String[] cells,int i){
        return Float.parseFloat(cells[i]);
    }

    public static void main(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model=CModelSource.Companion.a(new File(args[0]),false);
        var arm=(CArtMeshSource)model.getObject("Arm_R");
        var armCel=selector(model,"ParamKurumiArmCel","右腕の原画",14);
        var bowCel=selector(model,"ParamKurumiBowCel","おじぎの原画",4);
        var armGate=new Key(armCel.parameter,List.of(0f,1f),null);
        var bowGate=new Key(bowCel.parameter,List.of(0f,1f),null);
        for(var mesh:List.copyOf(model.getAllArtMeshes())){
            var meshKeys=keys(mesh);
            var meshForms=forms(mesh);
            if(List.of("Sleeve_R","Arm_R","Hand_R").contains(mesh.getId().toString())){
                switchMesh(mesh,meshKeys,meshForms,armGate,false);
                meshKeys=keys(mesh);
                meshForms=forms(mesh);
            }
            switchMesh(mesh,meshKeys,meshForms,bowGate,false);
        }
        var atlasList=new ArrayList<CTextureAtlas>();
        var atlas=new CTextureAtlas(model,"右腕とおじぎ 1",2048,2048);
        atlasList.add(atlas);
        model.getTextureManager().addTextureAtlas(atlas,model.getTextureManager().getTextureAtlases().size());
        var enabledJoints=List.of("Shoulder","Elbow","Wrist");
        var rotations=new ArrayList<Key>();
        for(var label:enabledJoints)rotations.add(new Key(addParameter(
            model,"ParamKurumi"+label+"R",label+" R",-6,6),List.of(-6f,0f,6f),null));
        var joints=new HashMap<String,Joint>();
        int x=8,y=8,next=0;
        for(var line:Files.readAllLines(Path.of("rig.tsv"))){
            var fields=line.split("\t");
            int number=Integer.parseInt(fields[0]);
            boolean bow=number>14;
            String name=fields[1];
            var img=ImageIO.read(new File(name+".png"));
            var a=new Sprite(name,Float.parseFloat(fields[2]),Float.parseFloat(fields[3]),
                             Float.parseFloat(fields[4]),img.getWidth(),img.getHeight());
            if(x+a.w+8>2048){x=8;y+=next+8;next=0;}
            if(y+a.h+8>2048){
                atlas=new CTextureAtlas(model,"右腕とおじぎ "+(atlasList.size()+1),2048,2048);
                atlasList.add(atlas);
                model.getTextureManager().addTextureAtlas(atlas,model.getTextureManager().getTextureAtlases().size());
                x=8;y=8;next=0;
            }
            if(a.w+16>2048 || a.h+16>2048)throw new IllegalStateException("Oversized art");
            float right=a.x+a.w*a.scale;
            float lower=a.y+a.h*a.scale;
            var xy=new float[]{a.x,a.y,right,a.y,a.x,lower,right,lower};
            String segment=fields[5];
            Joint joint=null;
            if(!bow){
                int rank=enabledJoints.indexOf(segment);
                Joint parent=rank==0?new Joint(arm.getTargetDeformerGuid(),0,0):
                    joints.get(number+enabledJoints.get(rank-1));
                joint=rotation(model,parent,"Axis"+number+segment,
                    coord(fields,6+2*rank),coord(fields,7+2*rank),rotations.get(rank),rank==0);
                joints.put(number+segment,joint);
            }
            var mesh=sprite(model,arm,atlas,a,x,y,1,1,xy);
            x+=a.w+8;next=Math.max(next,a.h);
            mesh.setTargetDeformerGuid(bow?CDeformerGuid.Companion.a():joint.guid);
            var path=bow?bowCel:armCel;
            int phase=bow?number-14:number;
            var coords=xy.clone();
            if(!bow)for(int p=0;p<coords.length;p+=2){
                coords[p]=coords[p]-joint.x;
                coords[p+1]=coords[p+1]-joint.y;
            }
            var order=arm.getDefaultKeyForm().getDrawOrder()+(bow?0:enabledJoints.indexOf(segment));
            var coord=bow?new com.live2d.doc.CoordType("Canvas"):arm.getDefaultKeyForm().getCoordType();
            var matches=new ArrayList<Form>();
            for(int i=0;i<path.values.size();i++){
                matches.add(new Form(coords.clone(),order,i==phase?1:0,coord,bow?List.of(i):List.of(i,0)));
                if(!bow)matches.add(new Form(coords.clone(),order,0,coord,List.of(i,1)));
            }
            setKeys(mesh,bow?List.of(path):List.of(path,bowGate),matches);
        }
        atlas=new CTextureAtlas(model,"肩口の布地",256,512);
        atlasList.add(atlas);
        model.getTextureManager().addTextureAtlas(atlas,model.getTextureManager().getTextureAtlases().size());
        var fabric=new Sprite("TorsoShoulderBacking",510,814,1,160,360);
        float[] fabricCoords={510,814,670,814,510,1174,670,1174};
        var fabricMesh=sprite(model,arm,atlas,fabric,8,8,1,1,fabricCoords);
        float[] localFabric=fabricCoords.clone();
        for(int i=0;i<localFabric.length;i+=2){
            localFabric[i]=(localFabric[i]+128)/1920;
            localFabric[i+1]=(localFabric[i+1]+128)/3712;
        }
        var blouse=(CArtMeshSource)model.getObject("BlouseBody");
        int fabricOrder=blouse.getDefaultKeyForm().getDrawOrder()-1;
        var fabricForms=new ArrayList<Form>();
        for(int active=0;active<2;active++)for(int bow=0;bow<2;bow++){
            fabricForms.add(new Form(localFabric.clone(),fabricOrder,active==1&&bow==0?1:0,
                arm.getDefaultKeyForm().getCoordType(),List.of(active,bow)));
        }
        setKeys(fabricMesh,List.of(armGate,bowGate),fabricForms);
        var progress=Class.forName("com.live2d.util.a.a");
        var noProgress=progress.getMethod("e").invoke(null);
        for(var page:atlasList)page.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(page,true,true,noProgress);
        model.updateModelInstances();
        if(!model.saveModel(new File("kurumi-illustration-v2.cmo3"),false))throw new IllegalStateException("CMO3 save failed");
        model=CModelSource.Companion.a(new File("kurumi-illustration-v2.cmo3"),false);
        var option=new CMocExportSetting();
        option.setExportFormat(CMocExportFormat.V5_00_00);
        option.setExportInvisiblePart(true);option.setExportInvisibleArtMesh(true);
        option.setOriginX(832);option.setOriginY(1760);option.setPixelsPerUnit(1664);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();
        exporter.a(option);
        var data=(dE)exporter.getClass().getMethod("a",CModelSource.class,progress).invoke(exporter,model,noProgress);
        var bytes=new byte[data.a().size()];
        for(int i=0;i<bytes.length;i++)bytes[i]=data.a().get(i);
        Files.write(Path.of("kurumi-illustration-v2.moc3"),bytes);
        Files.writeString(Path.of("kurumi-illustration-v2.cdi3.json"),new CDisplayInfoJsonParser().a(model,true,true));
        for(int i=0;i<data.b().size();i++)data.b().get(i).getImage().writeImage(new File("texture_"+i+".png"));
        System.out.println("EXPORTED");
        System.exit(0);
    }
}
