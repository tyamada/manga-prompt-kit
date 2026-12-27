import java.io.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
import java.util.*;
class Verify extends Plates{
 static int[] read(String path)throws Exception{
  var im=ImageIO.read(new File(path));if(im.getWidth()!=W||im.getHeight()!=H)throw new Exception(path);
  return im.getRGB(0,0,W,H,null,0,W);}
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("times.csv"));if(rows.size()!=34)throw new Exception();
 try(var out=new PrintWriter("verified.csv")){
 out.println("seconds,file,originalDiff,stackDiff,overlap,unassigned");
 for(int i=0;i<=32;i++){
 var r=rows.get(i+1).split(",");String name=r[2]+".png";
 if(Integer.parseInt(r[0])!=3*i||Math.abs(Double.parseDouble(r[1])-i*.1)>.00001)throw new Exception(name);
 var full=read("full/"+name);var s=read("layers/visible/"+name);int rep=0,hole=0,diff=0,original=-1;
 for(int k=1;k<6;k++){
 var a=read(parts[k]+"/"+name);
 if(Arrays.equals(full,a))throw new Exception(name);
 if(i==32&&!Arrays.equals(a,read(parts[k]+"/f000.png")))throw new Exception("end");
 if(k==1)continue;
 int[] layer=read("layers/"+parts[k]+"/"+name);
 for(int j=0;j<N;j++)if(layer[j]!=0){if(s[j]!=0)rep++;s[j]=layer[j];}}
 if(r[7].equals("original")){
 var src=read("../../bone/v1-turn-r13/hair-art/"+r[3]+"-plain.png");
 original=0;for(int j=0;j<N;j++)if(src[j]!=full[j])original++;}
 for(int j=0;j<N;j++){if(s[j]==0)hole++;if(s[j]!=full[j])diff++;}
 out.println(r[1]+","+name+","+original+","+diff+","+rep+","+hole);
 if(rep+hole+diff!=0||original>0)throw new Exception(name);
 }}System.out.println("PASS 33 x 6 + 33 x 5");}}
