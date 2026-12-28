import java.io.*;
import java.util.*;
import java.nio.file.*;
class Regions extends Inspect{
 static int[] blend(int[] a,int bg){
 var b=a.clone();for(int i=0;i<a.length;i++){int al=a[i]>>>24;b[i]=((red(a[i])*al+bg*(255-al))/255)<<16;}return b;}
 static int diff(int[] a,int[] b,int l,int r,int u,int d){
 int s=0;for(int y=u;y<=d;y++)for(int x=l;x<=r;x++){int j=780*y+x;if(skin(a[j])!=skin(b[j]))s++;}return s;}
 static int frame(int[] a,int[] w){return edge(a,w[0],w[1],w[2],w[3]);}
 static int fixed(int[] a){return edge(a,394,405,329,365)+edge(a,376,423,386,403);}
 public static void main(String[] args)throws Exception{
 var windows=new HashMap<String,int[]>();
 for(String line:Files.readAllLines(Path.of("../v1-turn-r72/meshes.csv"))){
 String[] r=line.split(",");if(!r[1].matches("Nose|LipUpper|LipLower|BrowInk_[RL]"))continue;
 int[] q=new int[4];for(int j=0;j<4;j++)q[j]=(int)Math.round(Double.parseDouble(r[5+j]))-(j%2);
 windows.put(r[0]+r[1],q);}
 var rows=Files.readAllLines(Path.of("overall.csv"));
 try(var f=new PrintWriter("regions.csv")){
 f.println("k,version,noseWhite,mouthWhite,noseDark,mouthDark,fixedWhite,fixedDark,browL,browR,browMismatch,foreheadMismatch,cheekDarkMAE,chinMismatch,partRight206,partWidth206,partX152,boxAlphaLoss");
 for(int k=0;k<=192;k++){
 var ref=read(Path.of("../v1-turn-r13/hair-art/"+rows.get(k+1).split(",")[1]+"-plain.png"));
 var n=windows.get(k+"Nose");var m=windows.get(k+"LipUpper");m[3]=windows.get(k+"LipLower")[3];
 for(int v=-1;v<=1;v++){
 var a=v<0?ref:read(Path.of(args[v],k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+(72+v)+"_"+k/2+".png"));
 var w=blend(a,255);var b=blend(a,23);
 f.print(k+","+(v<0?"art":72+v)+","+frame(w,n)+","+frame(w,m)+","+frame(b,n)+","+frame(b,m)+","+fixed(w)+","+fixed(b));
 int error=0;
 for(String id:new String[]{"R","L"}){
 int[] z=windows.get((k==0?192:k)+"BrowInk_"+id);
 int l=z[0]-6,r=z[1]+6,u=z[2]-12,d=z[3]+6;
 f.print(","+area(a,l,r,u,d));error+=diff(a,ref,l,r,u,d);}
 int shade=0,alpha=0;
 for(int y=355;y<426;y++)for(int x=232;x<330;x++){int j=780*y+x;shade+=Math.abs(red(a[j])-red(ref[j]));}
 int end=0,first=-1;
 for(int x=335;x<460;x++)if(skin(a[206*780+x]))end=x;
 for(int x=450;x<=534;x++)if(skin(a[152*780+x])){first=x;break;}
 for(int y=324;y<=410;y++)for(int x=370;x<430;x++)alpha+=255-(a[780*y+x]>>>24);
 f.printf(Locale.ROOT,",%d,%d,%.4f,%d,%d,%d,%d,%d%n",error,diff(a,ref,250,570,100,224),shade/6958.,diff(a,ref,270,525,410,457),end,area(a,335,419,206,206),first,alpha);
 }}}}}
