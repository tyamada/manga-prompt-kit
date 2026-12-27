import java.util.*;
class Edge20 extends Audit {
 public static void main(String[] args)throws Exception{
  System.out.println("start,end,version,guideChange,extra,missing,reverse");
  for(int i:new int[]{27,28}){
   String f=String.format("f%03d.png",3*i),g=String.format("f%03d.png",3*i-3);
   Pic a=new Pic("full/"+g,1),b=new Pic("full/"+f,1);
   for(String v:new String[]{"v26","v27"}){
    String dir="../turn-hair-imagegen-"+v+"/composite/";
    Pic c=new Pic(dir+g,1),d=new Pic(dir+f,1);
    int guide=0,extra=0,missing=0,reverse=0;
    for(int y=444;y<509;y++)for(int x=330;x<351;x++){
     int j=y*W+x;
     boolean p=a.m[j]!=b.m[j],q=c.m[j]!=d.m[j];
     if(p)guide++;
     if(!p&&q)extra++;
     if(p&&!q)missing++;
     if(p&&q&&b.m[j]!=d.m[j])reverse++;
    }
    System.out.printf(Locale.US,"%.2f,%.2f,%s,%d,%d,%d,%d%n",(i-1)*.1,i*.1,v,guide,extra,missing,reverse);
   }
  }
 }
}
