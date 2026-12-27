package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.image.*;
import javax.imageio.*;
import java.util.*;
import static java.lang.Math.*;
import com.live2d.sdk.cubism.core.*;
public class Guard extends Audit{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var frames=Files.readAllLines(dir.resolve("frames.csv"));
 var m=CubismMoc.instantiate(Files.readAllBytes(dir.resolve("viewer/Nagi.moc3"))).instantiateModel();
 Map<String,BufferedImage> masks=new TreeMap<>();Files.createDirectories(dir.resolve("guards"));
 for(int i=1;i<96;i++){
 m.findParameterView("ParamBoneFrame").setValue(398+i);m.update();
 var row=frames.get(i+1).split(",");
 int[] a=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile()).getRGB(0,0,W,H,null,0,W);
 int[] b=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 int[] c=ImageIO.read(new File("ZoomHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 boolean[] ha=new boolean[a.length],hb=ha.clone(),hc=ha.clone(),block=ha.clone();
 for(int j=0;j<a.length;j++){ha[j]=hair(a[j]);hb[j]=hair(b[j]);hc[j]=hair(c[j]);}
 for(int y=10;y<H-10;y++)for(int x=10;x<W-10;x++){
 int j=y*W+x;
 block[j]=(flags(ha,j)!=0&&flags(hb,j)!=0&&flags(hc,j)==0)||(skin(a[j])&&skin(b[j])&&!skin(c[j]));
 }
 for(var d:m.getDrawableViews()){
 String name=d.getId();if(!name.startsWith("Hair_V14_"))continue;
 float[] uv=d.getVertexUvs(),p=d.getVertexPositions();short[] ix=d.getIndices();
 int w=round(2048*abs(uv[0]-uv[uv.length-2])),h=round(2048*abs(uv[1]-uv[uv.length-1]));
 var mask=masks.computeIfAbsent(name,id->new BufferedImage(w,h,BufferedImage.TYPE_BYTE_GRAY));
 for(int t=0;t<ix.length;t+=3){
 int l=2*ix[t],s=2*ix[t+1],r=2*ix[t+2];
 double x=390+p[l]*1536,y=1399-p[l+1]*1536,dx=(p[s]-p[l])*1536,dy=(p[l+1]-p[s+1])*1536,ex=(p[r]-p[l])*1536,ey=(p[l+1]-p[r+1])*1536,z=dx*ey-dy*ex;
 for(int Y=max(0,(int)floor(y+min(0,min(dy,ey))));Y<=min(H-1,y+max(0,max(dy,ey)));Y++)
 for(int X=max(0,(int)floor(x+min(0,min(dx,ex))));X<=min(W-1,x+max(0,max(dx,ex)));X++){
 if(!block[Y*W+X])continue;
 double u=((X+.5-x)*ey-(Y+.5-y)*ex)/z,v=((Y+.5-y)*dx-(X+.5-x)*dy)/z;
 if(u<0||v<0||u+v>1)continue;
 int U=(int)floor(abs((uv[l]-uv[0])+(uv[s]-uv[l])*u+(uv[r]-uv[l])*v)*2048),V=(int)floor(abs((uv[l+1]-uv[1])+(uv[s+1]-uv[l+1])*u+(uv[r+1]-uv[l+1])*v)*2048);
 for(int j=max(0,V-1);j<=min(h-1,V+1);j++)for(int k=max(0,U-1);k<=min(w-1,U+1);k++)mask.setRGB(k,j,0xffffff);
 }}}
 }
 for(var entry:masks.entrySet()){var im=entry.getValue();System.out.println(entry.getKey()+" "+im.getWidth()+"x"+im.getHeight());ImageIO.write(im,"png",dir.resolve("guards/"+entry.getKey()+".png").toFile());}
 }
}
