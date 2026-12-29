package fresh;
import java.io.*;import java.nio.file.*;
class Motion44 extends Compare44{
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));
 try(var out=new PrintWriter(dir.resolve("motion.csv").toFile())){
 out.println("from,to,artFrom,artTo,refChange,live43,live44,mismatch43,mismatch44,blink43,blink44");
 boolean[][] prev=null,older=null;String last="";
 for(int i=0;i<=96;i++){
 var id=rows.get(i+1).split(",")[2];var b=new boolean[3][W*H];
 for(int k=0;k<3;k++){
 int[] v=read(k==0?dir.resolve("../v1-turn-r13/hair-art/"+id+"-plain.png").toFile():new File(k==1?System.getProperty("prior"):".","ZoomHair"+(398+i)+".png"));
 for(int j=0;j<v.length;j++)b[k][j]=hair(v[j]);}
 if(i>0){int[] n=new int[7];
 for(int y=432;y<H-10;y++)for(int x=185;x<595;x++){
 int j=x+y*W;boolean a=b[0][j]!=prev[0][j];if(a)n[0]++;
 for(int k=1;k<=2;k++){boolean l=b[k][j]!=prev[k][j];if(l)n[k]++;
 if(a!=l)n[k+2]++;
 if(older!=null&&l&&older[k][j]==b[k][j]&&!a&&prev[0][j]==older[0][j])n[k+4]++;}}
 out.print((i-1)+","+i+","+last+","+id);for(int q:n)out.print(","+q);out.println();}
 older=prev;prev=b;last=id;
 }}}}
