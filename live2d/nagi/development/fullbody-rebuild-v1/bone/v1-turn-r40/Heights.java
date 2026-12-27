package fresh;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.io.*;
import static java.lang.Math.*;
class Heights extends Audit {
 static int top(int[] p){for(int i=0;i<W*H;i++)if((p[i]>>>24)>120)return i/W;return -1;}
 public static void main(String[] args)throws Exception{
 Path d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 try(var log=new PrintWriter(d.resolve("height.csv").toFile())){
 log.println("frame,y39,y40,silhouetteChanges,earChanges,lowerChanges,crownRGB39,crownRGB40,rootRGB39,rootRGB40");
 for(int i=0;i<97;i++){
 var ref=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+rows.get(i+1).split(",")[2]+"-plain.png").toFile()).getRGB(0,0,W,H,null,0,W);
 var old=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 var now=ImageIO.read(new File("ZoomHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 int changes=0,ear=0,lower=0;double[] diff=new double[4];int[] n=new int[2];
 for(int j=0;j<ref.length;j++){
 int x=j%W,y=j/W;
 if(((old[j]>>>24)>120)!=((now[j]>>>24)>120))changes++;
 if(old[j]!=now[j]&&y>240)lower++;
 if(old[j]!=now[j]&&y>=260&&y<=390&&(x<326||x>435))ear++;
 int k=(y>=13&&y<83&&x>=335&&x<465)?0:((y>=83&&y<220&&x>=307&&x<555)?1:-1);
 if(k>=0){n[k]+=3;for(int l=0;l<24;l+=8){
 diff[2*k]+=abs((old[j]>>l&255)-(ref[j]>>l&255));diff[2*k+1]+=abs((now[j]>>l&255)-(ref[j]>>l&255));}}}
 log.println(i+","+top(old)+","+top(now)+","+changes+","+ear+","+lower+","+diff[0]/n[0]+","+diff[1]/n[0]+","+diff[2]/n[1]+","+diff[3]/n[1]);}
 }}
}
