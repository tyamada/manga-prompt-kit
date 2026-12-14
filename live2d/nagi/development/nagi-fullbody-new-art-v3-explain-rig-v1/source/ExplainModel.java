package nagi;

import com.live2d.cubism.CETargetVersion;
import com.live2d.cubism.doc.animation.CAnimation;
import com.live2d.cubism.doc.animation.io.s;
import com.live2d.cubism.doc.animation.movie.track.ICMvTrack_Source;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.serialize.CompressOption;
import com.live2d.serialize.archiver.ArchiveReader;
import com.live2d.serialize.archiver.ArchiveWriter;
import java.io.File;
import java.lang.reflect.Proxy;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;
import javax.imageio.ImageIO;

public final class ExplainModel {
    static final String NAME = "nagi-fullbody-new-art-v3-explain-rig-v1";
    static final int LAST = 84;
    static final int FRAME_RATE = 30;
    static final int ATLAS_SIZE = 2048;

    static CModelSource model() throws Exception {
        var model = new CModelSource("瀬尾凪 原画v3「説明」v1", false);
        model.getCanvas().setPixelSize(640, 1024);
        var selector = BuildNagi.parameter(model, "ParamNagiExplainFrame", "説明のコマ", 0, LAST, 0);
        var atlases = new ArrayList<CTextureAtlas>();
        CTextureAtlas atlas = null;
        int tx=8,ty=8,rowHeight=0;
        for (String row : Files.readAllLines(Path.of("sprites.csv"))) {
            var data = row.split(",");
            var id = data[0];
            int x = Integer.parseInt(data[1]), y = Integer.parseInt(data[2]);
            int index = Integer.parseInt(data[3]);
            var pixels = ImageIO.read(new File(id+".png"));
            int width=pixels.getWidth(), height=pixels.getHeight();
            if(tx+width+8>ATLAS_SIZE){tx=8;ty+=rowHeight+8;rowHeight=0;}
            if(atlas==null || ty+height+8>ATLAS_SIZE){
                atlas=new CTextureAtlas(model,"説明 "+(atlases.size()+1),ATLAS_SIZE,ATLAS_SIZE);
                model.getTextureManager().addTextureAtlas(atlas,atlases.size());
                atlases.add(atlas);
                tx=8;ty=8;rowHeight=0;
            }
            var vertices = BuildNagi.points(x,y,width,height,1,1);
            var sprite = new BuildNagi.Sprite(id,x,y,1,width,height);
            var mesh = BuildNagi.sprite(model,atlas,sprite,tx,ty,1,1,vertices);
            if(index<0){
                BuildNagi.setKeys(mesh,List.of(),new ArrayList<>(List.of(
                    new BuildNagi.Form(vertices,100,1,BuildNagi.CANVAS,List.of()))));
            }else{
                var values = new ArrayList<Float>();
                var forms = new ArrayList<BuildNagi.Form>();
                // Narrow interpolation at the boundary is only for manual
                // scrubbing. The authored motion uses stepped integer values.
                if(index>0){values.add(index-.51f);values.add(index-.49f);}
                values.add((float)index);
                if(index<LAST){values.add(index+.49f);values.add(index+.51f);}
                for(int key=0;key<values.size();key++){
                    float opacity=Math.abs(values.get(key)-index)<.5f?1:0;
                    forms.add(new BuildNagi.Form(vertices.clone(),120,opacity,BuildNagi.CANVAS,List.of(key)));
                }
                BuildNagi.setKeys(mesh,List.of(new BuildNagi.Key(selector.parameter(),values,null)),forms);
            }
            tx+=width+8;rowHeight=Math.max(rowHeight,height);
        }
        var progress = Class.forName("com.live2d.util.a.a");
        var neutral = progress.getMethod("e").invoke(null);
        for(var page:atlases){
            page.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress)
                .invoke(page,true,true,neutral);
        }
        model.updateModelInstances();
        return model;
    }

    static void animation(CModelSource model,File cmo,File can) throws Exception {
        var document=new CAnimation("瀬尾凪 説明");
        document.setFile(can);
        document.setHideAbsolutePathIfLinkError(true);
        document.setTargetVersion(CETargetVersion.Animation.FOR_MOVIE);
        var track=document.createNewSceneWithModel(model,cmo,LAST+1,FRAME_RATE,"説明").getSecond();
        var scene=document.getCurrentScene();
        if(!document.getScenes().contains(scene))document.addScene(scene);
        scene.setTargetVersion(CETargetVersion.Animation.FOR_MOVIE);
        var callbackType=Class.forName("com.live2d.cubism.doc.modeling.ui.viewerForOriginalWorkflow.b.a");
        var callback=Proxy.newProxyInstance(callbackType.getClassLoader(), new Class<?>[]{callbackType},
            (proxy,method,args)->{
                if(method.getReturnType()==boolean.class)return true;
                throw new IllegalArgumentException("Motion import: "+args[0]);
            });
        if(s.class.getMethod("a",ICMvTrack_Source.class,File.class,boolean.class,callbackType)
            .invoke(s.a,track,new File("explain.motion3.json"),false,callback)==null)
            throw new IllegalStateException("Could not import explain motion");
        var info=scene.getMovieInfo();
        info.setWidth(640);info.setHeight(1024);
        scene.getCanvas().setPixelSize(640,1024);
        info.setDuration(LAST);info.setWorkspaceStart(0);info.setWorkspaceEnd(LAST);info.setLoopMotion(false);
        track.setDuration(LAST+1);
        scene.setExportMotionFile(true);
        if(!document.saveAnimation(can,false)) throw new IllegalStateException("Could not save CAN3");
        makePortable(can);
    }

    static void makePortable(File can) throws Exception {
        var reader=new ArchiveReader(can);
        var xml=new String(reader.getFirstFileByTag("main_xml"),StandardCharsets.UTF_8);
        reader.close();
        var prefix=Pattern.quote(NAME);
        xml=xml.replaceAll("(<file xs.n=\"(?:file|srcFile)\">)[^<]+[\\\\/]("+prefix+"\\.(?:can3|cmo3)</file>)","$1$2");
        if(xml.contains(":/")||xml.contains(":\\"))throw new IllegalStateException("CAN3 contains an absolute path");
        byte[] bytes=xml.getBytes(StandardCharsets.UTF_8);
        var writer=new ArchiveWriter(false,"----".toCharArray(),new int[]{0,0,0});
        writer.addFileEntry("main.xml","main_xml",CompressOption.FAST,(name,stream)->{
            try{stream.write(bytes);}catch(java.io.IOException error){throw new java.io.UncheckedIOException(error);}
            return kotlin.Unit.INSTANCE;
        });
        var temporary=new File("portable.can3").getCanonicalFile();
        writer.write(temporary);
        var reopened=CAnimation.Companion.a(temporary,false,new com.live2d.cubism.doc.animation.movie.res.a(),false);
        var track=reopened.getCurrentScene().getAllTracks().stream()
            .filter(x->x instanceof com.live2d.cubism.doc.animation.movie.track.CMvTrack_Live2DModel_Source)
            .map(x->(com.live2d.cubism.doc.animation.movie.track.CMvTrack_Live2DModel_Source)x)
            .findFirst().orElseThrow();
        if(track.getModel()==null)throw new IllegalStateException("Portable CAN3 lost its model");
        Files.move(temporary.toPath(),can.toPath(),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
    }

    static void save() throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model=model();
        var cmo=new File(NAME+".cmo3").getCanonicalFile();
        if(!model.saveModel(cmo,false))throw new IllegalStateException("Could not save CMO3");
        var reloaded=CModelSource.Companion.a(cmo,false);
        animation(reloaded,cmo,new File(NAME+".can3").getCanonicalFile());
        NagiV3GreetingRig.previewExport(reloaded,Path.of("."));
        Files.move(Path.of("greeting.moc3"),Path.of(NAME+".moc3"),java.nio.file.StandardCopyOption.REPLACE_EXISTING);
        System.out.println("Saved CMO3 and verified portable CAN3.");
    }

    public static void main(String[] args) {
        try {
            save();
            System.exit(0);
        } catch (Exception error) {
            error.printStackTrace();
            System.exit(1);
        }
    }
}
