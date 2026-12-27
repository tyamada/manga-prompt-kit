package testhair;
import java.io.*;
class Masks {
 public static void main(String[] args)throws Exception{
 try(var p=new PrintWriter("masks.csv")){
 p.println("view,mode,value,skinXor,changedOpenPixels");
 for(String v:Motion.dirs)for(int m=0;m<3;m++)for(int n=-4;n<=4;n++){
 if(n==0&&m>0)continue;
 String f=m+"_"+n;
 var a=Scan.read(new File(args[0]+"13",v),f);var b=Scan.read(new File(args[0]+"14",v),f);
 int diff=0,holes=0;
 for(int y=65;y<405;y++)for(int x=200;x<440;x++){
 int c=a.getRGB(x,y),d=b.getRGB(x,y);
 if(Scan.skin(c)!=Scan.skin(d))diff++;
 if((c>>>24)<100&&(d>>>24)>=100){holes++;if(!(v.equals("left45")&&x==262&&y==181||v.equals("right45")&&x==401&&y==347||v.equals("right135")&&x==387&&y==257))throw new AssertionError(v+" "+x+" "+y);}
 }
 p.println(v+","+m+","+n+","+diff+","+holes);
 }}}
}
