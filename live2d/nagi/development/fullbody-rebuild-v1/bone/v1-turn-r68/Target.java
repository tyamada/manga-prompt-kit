import java.nio.file.*;
import java.util.*;
class Target extends Lines{
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 System.out.println("k,left,center,right");
 for(int k=0;k<=192;k++){
 var r=rows.get(k+1).split(",");if(Double.parseDouble(r[2])!=0)continue;
 var a=read(Path.of("../v1-turn-r13/hair-art/"+r[1]+"-plain.png"));var b=read(Path.of(args[0],"ZoomHair"+(398+k/2)+".png"));
 System.out.print(k);for(int x=310;x<470;x+=54){var diff=new ArrayList<Integer>();for(int j=x;j<x+54;j++){
 int y=jaw(a,j),z=jaw(b,j);if(y>0&&z>0&&Math.abs(y-z)<16)diff.add(y-z);}
 Collections.sort(diff);System.out.print(","+(diff.size()<7?0:diff.get(diff.size()/2)));}System.out.println();}}}
