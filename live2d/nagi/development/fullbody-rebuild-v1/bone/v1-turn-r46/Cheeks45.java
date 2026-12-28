package fresh;
import java.io.*;import java.nio.file.*;import java.util.*;
class Cheeks45 extends Metrics45{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 try(var out=new PrintWriter(d.resolve("cheeks.csv").toFile())){
 out.println("frame,offset,revision,leftRough,rightRough,meanRough");
 for(int i=0;i<=96;i++){
 var r=rows.get(i+1).split(",");
 for(int k=0;k<3;k++){
 var c=new Region(k==0?d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile():new File(k==1?System.getProperty("prior"):".","ZoomHair"+(398+i)+".png"));
 var l=Region.rough(c.left,324,390,1);var b=Region.rough(c.right,324,390,1);
 out.printf(Locale.ROOT,"%d,%s,%s,%.4f,%.4f,%.4f%n",i,r[3],k==0?"art":k==1?"45":"46",l,b,(l+b)/2);
 }}}}}
