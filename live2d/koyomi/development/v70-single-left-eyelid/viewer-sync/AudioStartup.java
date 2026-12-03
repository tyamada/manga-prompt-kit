import java.lang.instrument.ClassFileTransformer;
import java.lang.instrument.Instrumentation;
import java.nio.file.*;
import java.security.ProtectionDomain;
import java.util.HexFormat;

public class AudioStartup {
    private static final HexFormat HEX=HexFormat.of();
    public static void premain(String log, Instrumentation instrumentation) throws Exception {
        Path journal=Path.of(log);
        Files.writeString(journal,"AudioStartup agent loaded\n");
        instrumentation.addTransformer(new ClassFileTransformer(){
            public byte[] transform(ClassLoader l,String name,Class<?> t,ProtectionDomain domain,byte[] bytes){
                if(!"javazoom/jlgui/basicplayer/BasicPlayer".equals(name))return null;
                byte[] old=HEX.parseHex("2ab40007b600b72ab4001cc6001e2ab4001cb900a401002a03b5000f");
                byte[] fix=HEX.parseHex("2ab4001cc600252ab4001cb900a401002a03b5000f2ab40007b600b7");
                int index=-1;
                for(int i=0;i<=bytes.length-old.length;i++){
                    if(!java.util.Arrays.equals(bytes,i,i+old.length,old,0,old.length))continue;
                    if(index!=-1)return null;
                    index=i;
                }
                if(index==-1)return null;
                byte[] copy=bytes.clone();
                System.arraycopy(fix,0,copy,index,fix.length);
                try{Files.writeString(journal,"BasicPlayer: PLAYING set before starting audio worker\n",StandardOpenOption.APPEND);}
                catch(Exception e){throw new IllegalStateException(e);}
                return copy;
            }
        });
    }
}
