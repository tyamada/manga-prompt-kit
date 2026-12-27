package fresh;
import java.io.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
public class Opening16 extends Audit {
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter(Path.of(args[0],"opening16.csv").toFile())){
 out.println("rev,x,y,argb,hair,skin,diagonalOrHorizontalMask");
 for(String s:new String[]{"ZoomOld","Zoom"}){
 int[] pixels=ImageIO.read(new File(s+"Hair414.png")).getRGB(0,0,W,H,null,0,W);
 boolean[] h=new boolean[pixels.length];
 for(int j=0;j<h.length;j++)h[j]=hair(pixels[j]);
 for(int y=271;y<=289;y++)for(int x=520;x<=538;x++){
 int j=y*W+x;
 out.println((s.equals("ZoomOld")?37:38)+","+x+","+y+","+Integer.toHexString(pixels[j])+","+h[j]+","+skin(pixels[j])+","+flags(h,j));
 }
 }}}
}
