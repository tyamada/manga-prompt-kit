package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.*;
public class Regions extends Audit {
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var frames=Files.readAllLines(d.resolve("frames.csv"));
 var boxes=Files.readAllLines(d.resolve("refine.csv"));
 try(var out=new PrintWriter(d.resolve("regions.csv").toFile())){
 out.println("frame,art,mesh,rev,hairXor,skinXor,slotsXor,rgb");
 for(int i=11;i<=82;i++){
 if(i>31&&i<65)continue;
 var p=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 var q=ImageIO.read(new File("ZoomHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 for(int j:i==19?new int[]{17,20}:new int[]{i}){
 String ref=frames.get(j+1).split(",")[2];
 var a=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile()).getRGB(0,0,W,H,null,0,W);
 for(int[] b:new int[][]{p,q}){
 boolean[] h=new boolean[W*H],g=h.clone();
 for(int k=0;k<h.length;k++){h[k]=hair(a[k]);g[k]=hair(b[k]);}
 for(String box:boxes.subList(1,boxes.size())){
 String[] r=box.split(",");int t=Integer.parseInt(r[1]),x=Integer.parseInt(r[2]),y=Integer.parseInt(r[3]),w=Integer.parseInt(r[4]),z=Integer.parseInt(r[5]);
 if(Math.abs(i-t)>Integer.parseInt(r[6]))continue;
 int hd=0,sd=0,gd=0,rgb=0;
 for(int v=y;v<y+z;v++)for(int u=x;u<x+w;u++){
 int k=v*W+u;if(h[k]!=g[k])hd++;if(skin(a[k])!=skin(b[k]))sd++;if((flags(h,k)!=0)!=(flags(g,k)!=0))gd++;
 for(int s=0;s<=16;s+=8)rgb+=Math.abs((a[k]>>s&255)-(b[k]>>s&255));}
 out.println(i+","+ref+","+r[0]+","+(b==p?38:39)+","+hd/9.+","+sd/9.+","+gd/9.+","+rgb/(3.*w*z));
 }}}}}
 }
}
