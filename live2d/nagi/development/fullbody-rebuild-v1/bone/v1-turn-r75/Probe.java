package fresh;
import com.live2d.sdk.cubism.core.*;
import java.util.*;
import java.nio.file.*;
import java.io.*;
import static java.lang.Math.*;
class Probe{
 static CubismModel load(Path dir)throws Exception{return CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();}
 }
