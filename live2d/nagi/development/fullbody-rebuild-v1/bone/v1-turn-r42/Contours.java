package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Contours extends ShortLocks{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));
 try(var out=new PrintWriter(dir.resolve("contours.csv").toFile())){
 out.println("frame,seconds,ref,offset,rev,zone,contour,shape,gaps,skin");
 for(int i=0;i<97;i++){
 var r=rows.get(1+i).split(",");
 boolean[][] masks=new boolean[3][W*H];
 int[][] colors=new int[3][];
 for(int k=0;k<3;k++){
 var im=ImageIO.read(k==0?dir.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile():new File((k==1?"ZoomOld":"Zoom")+"Hair"+r[0]+".png"));
 colors[k]=im.getRGB(0,0,W,H,null,0,W);
 for(int j=0;j<W*H;j++)masks[k][j]=hair(colors[k][j]);}
 for(int k=1;k<=2;k++)for(int z=0;z<2;z++){
 double dist=0;int n=0,d=0,s=0,f=0;
 var a=masks[0];var b=masks[k];
 for(int y=32;y<432;y++)for(int x=172;x<608;x++){
 if(zone(x,y)!=z)continue;
 int j=y*W+x;
 if(boundary(a,j)){dist+=nearest(b,j);n++;}
 if(boundary(b,j)){dist+=nearest(a,j);n++;}
 if(a[j]!=b[j])d++;
 if(skin(colors[0][j])!=skin(colors[k][j]))s++;
 if((flags(a,j)>0)!=(flags(b,j)>0))f++;
 }
 out.println(i+","+r[1]+","+r[2]+","+r[3]+","+(40+k)+","+parts[z]+","+dist/n+","+d/9.+","+f/9.+","+s/9.);
 }
 }}}
}
