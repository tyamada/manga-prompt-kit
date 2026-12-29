package fresh;
import java.io.*;import java.nio.file.*;import java.util.*;
class Paired extends Track{
 public static void main(String[]args)throws Exception{
 var dir=Path.of(args[0]);var f=dir.resolve("fringe");
 var refs=Files.readAllLines(dir.resolve("frames.csv"));var coords=Files.readAllLines(f.resolve("exposure.csv"));
 var points=new HashMap<String,int[]>();int n=0;
 for(var line:refs)if(line.endsWith(",0"))points.put(line.split(",")[2],marks[n++]);
 try(var out=new PrintWriter(f.resolve("paired.csv").toFile())){
 out.println("half,ref,gap,artRows,both,only47,only48,neither");
 for(int k=0;k<=192;k++){
 var values=coords.get(k+1).split(",");var ref=values[1];var a=points.get(ref);
 int p=Integer.parseInt(values[2]),q=Integer.parseInt(values[3]);
 var art=read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile());var x=frame(47,k);var y=frame(48,k);
 for(int z=1;z<=3;z++){
 int[] counts=new int[4];int total=0;
 for(int v=198;v<=260;v++){
 int l=axis(a,z,v),r=axis(a,z+1,v);
 if(!open(art,l,r,v))continue;
 total++;counts[(open(x,l+p,r+p,v)?0:2)+(open(y,l+q,r+q,v)?0:1)]++;}
 out.println(k+","+ref+","+z+","+total+","+counts[0]+","+counts[1]+","+counts[2]+","+counts[3]);
 }
 }}
 }}
