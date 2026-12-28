import java.nio.file.*;
import java.io.*;
class Section extends Local{
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of("overall.csv"));
 try(var f=new PrintWriter("sections.csv")){
 f.println("k,art,version,region,y,artCount,modelCount,extra,missing,firstArt,firstModel,lastArt,lastModel");
 for(int k=0;k<=192;k++){
 var r=rows.get(k+1).split(",");var ref=read(Path.of("../v1-turn-r13/hair-art/"+r[1]+"-plain.png"));
 for(int v=0;v<2;v++){
 int[] a=read(Path.of(args[v],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(75+v)+"_"+k/2+".png"));
 for(int zone=0;zone<=1;zone++){
 int start=zone==0?(k<80?335:450):232;
 for(int y=zone==0?130:335;y<=(zone==0?208:425);y+=2){
 int nr=0,na=0,extra=0,miss=0,ar=-1,al=-1,br=-1,bl=-1;
 for(int x=start;x<=start+(zone==0?84:105);x++){
 boolean before=skin(ref[y*780+x]),live=skin(a[y*780+x]);
 if(before){nr++;if(al<0)al=x;ar=x;}
 if(live){na++;if(bl<0)bl=x;br=x;}
 if(live&&!before)extra++;if(before&&!live)miss++;}
 f.println(k+","+r[1]+","+(75+v)+","+(zone==0?"part":"cheek")+","+y+","+nr+","+na+","+extra+","+miss+","+al+","+bl+","+ar+","+br);
 }}}}}}}
