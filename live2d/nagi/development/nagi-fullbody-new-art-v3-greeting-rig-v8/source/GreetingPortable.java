package nagi;

import com.live2d.serialize.CompressOption;
import com.live2d.serialize.archiver.ArchiveReader;
import com.live2d.serialize.archiver.ArchiveWriter;
import com.live2d.cubism.doc.animation.CAnimation;
import com.live2d.cubism.doc.animation.movie.res.a;
import com.live2d.cubism.doc.animation.movie.track.CMvTrack_Live2DModel_Source;
import com.live2d.cubism.doc.model.id.CParameterId;
import java.io.File;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.StandardCopyOption;
import java.util.regex.Pattern;

public final class GreetingPortable {
    public static void main(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var file=new File(args[0]).getCanonicalFile();
        var reader=new ArchiveReader(file);
        var xml=new String(reader.getFirstFileByTag("main_xml"),StandardCharsets.UTF_8);
        reader.close();
        var prefix=Pattern.quote(NagiV3GreetingRig.NAME);
        xml=xml.replaceAll("(<file xs.n=\"(?:file|srcFile)\">)[^<]+[\\\\/]("+prefix+"\\.(?:can3|cmo3)</file>)","$1$2");
        if(xml.contains(":/")||xml.contains(":\\"))throw new IllegalStateException("CAN3 still includes an absolute file path");
        final var payload=xml.getBytes(StandardCharsets.UTF_8);
        var writer=new ArchiveWriter(false,"----".toCharArray(),new int[]{0,0,0});
        writer.addFileEntry("main.xml","main_xml",CompressOption.FAST,(name,stream)->{
            try{stream.write(payload);}catch(IOException error){throw new UncheckedIOException(error);}
            return kotlin.Unit.INSTANCE;
        });
        var sibling=new File(args[1]).getCanonicalFile();
        writer.write(sibling);
        var scene=CAnimation.Companion.a(sibling,false,new a(),false).getCurrentScene();
        var track=(CMvTrack_Live2DModel_Source)scene.getAllTracks().stream()
            .filter(x->x instanceof CMvTrack_Live2DModel_Source).findFirst().orElseThrow();
        var model=track.getModel();
        if(model==null||!track.getResourceRef().getSrcFile().getCanonicalFile().getParentFile().equals(sibling.getParentFile()))
            throw new IllegalStateException("The sibling model did not load");
        for(String id:new String[]{"ParamNagiV3ShoulderR","ParamNagiV3ElbowR","ParamNagiV3WristR",
                                   "ParamNagiV3PalmR","ParamNagiV4ForearmPerspective","ParamNagiV6ElbowCloth"}){
            var p=model.getParameterSourceSet().get(new CParameterId(id));
            var c=track.getKeyParamEffect$cubism().getAttrByParamId(p);
            int[] keys=c.getKeyFrames();
            if(keys.length<5||keys[0]!=0||keys[keys.length-1]!=162)
                throw new IllegalStateException("Incomplete curve "+id);
        }
        Files.copy(sibling.toPath(),file.toPath(),StandardCopyOption.REPLACE_EXISTING);
        System.out.println("CAN3 reopened with sibling CMO3. Arm and forearm perspective curves end on frame 162.");
        System.exit(0);
    }
}
