package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Paired extends CheckSeam { static double[][] matches;
 static final int left=365,right=646,top=144,bottom=426;
 static int[] read(String file,int off)throws Exception{return ImageIO.read(new File(file)).getRGB(0,off,780,440,null,0,780);}
 static double crossing(int[] p,int i,int dir){
 int j=i;while((p[j]>>>24)>=128)j+=dir;
 int a=p[j-dir]>>>24,b=p[j]>>>24;
 return (j-dir)%780+.5+dir*(a-127.5)/(a-b);}
 static double[] analyze(int[] p,int[] art,int[] prev,int[] live){
 int n=0,roughN=0,support=0,ear=0,earOver=0,area=0,change=0,found=0,topY=500,tip=-1;
 double err=0,rough=0,width=0,artW=0,widthErr=0,centerErr=0;
 double[][] edge=new double[440][];
 for(int y=top;y<bottom;y++){
 int best=0,point=-1;
 for(int x=left;x<right;x++){
 int i=y*780+x,a=p[i]>>>24;
 if(prev!=null&&((a>=128)!=((prev[i]>>>24)>=128)))change++;
 if(a>=128){
 area++;topY=min(topY,y);tip=y;
 if(hair(art[i]))support++;
 if(y>=265&&y<360&&x>=420&&skin(art[i])){ear++;if(hair(live[i]))earOver++;}
 if(a>best){best=a;point=i;}
 }}
 if(point<0)continue;
 double l=crossing(p,point,-1),r=crossing(p,point,1);
 edge[y]=new double[]{l,r};width+=r-l;n++;
 if(edge[y-1]!=null&&edge[y-2]!=null){
 for(int s=0;s<2;s++){
 double u=edge[y][s]-edge[y-1][s],v=edge[y-1][s]-edge[y-2][s];
 if(max(abs(u),abs(v))<3){rough+=abs(u-v);roughN++;}}}
 // Require a visibly bounded hair run, not the entire mass of hair.
 double bestScore=1e9;int L=0,R=0;
 for(int x=left;x<right;){
 if(!hair(art[y*780+x])){x++;continue;}
 int a=x;while(x<right&&hair(art[y*780+x]))x++;
 if(a==left||x==right||x-a<2||x-a>max(28,2.5*(r-l)))continue;
 double d=abs(a-l)+abs(x-r);
 if(abs(a-l)<13&&abs(x-r)<13&&d<bestScore){bestScore=d;L=a;R=x;}
 }
 if(R>L){matches[y]=new double[]{L,R,l,r};found++;err+=bestScore*.5;artW+=R-L;widthErr+=abs(r-l-R+L);centerErr+=abs(l+r-L-R)*.5;}
 }
 return new double[]{n,area,tip,width/max(1,n),rough/max(1,roughN),found,artW/max(1,found),err/max(1,found),widthErr/max(1,found),centerErr/max(1,found),area-support,ear,earOver,change};
 }
 public static void main(String[]args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("overall.csv"));String old=System.getProperty("prior")+"/";
 try(var log=new PrintWriter(d.resolve("audit/paired.csv").toFile())){
 log.println("k,time,ref,offset,strand,count,edge58,edge59,width58,width59,center58,center59");
 for(int k=0;k<=192;k++){
 var row=rows.get(k+1).split(",");
 var art=read(d.resolve("../v1-turn-r13/hair-art/"+row[1]+"-plain.png").toString(),0);
 for(var group:java.util.List.of("ear","cheek")){
 matches=new double[440][];
 analyze(read("prior"+group+k+".png",47),art,null,art);
 var before=matches;matches=new double[440][];
 analyze(read(group+k+".png",47),art,null,art);
 var scores=new double[6];int count=0;
 for(int y=0;y<440;y++){
 var a=before[y];var b=matches[y];
 if(a==null||b==null||a[0]!=b[0]||a[1]!=b[1])continue;
 count++;
 for(int z=0;z<2;z++){
 var c=z==0?a:b;
 double u=c[2]-c[0],v=c[3]-c[1];
 scores[z]+=(abs(u)+abs(v))/2;
 scores[2+z]+=abs(u-v);
 scores[4+z]+=abs(u+v)/2;
 }}
 log.printf(Locale.ROOT,"%d,%.4f,%s,%s,%s,%d",k,k/60.,row[1],row[2],group,count);
 for(double x:scores)log.print(","+(count==0?"":Double.toString(x/count)));
 log.println();
 }}}}}
