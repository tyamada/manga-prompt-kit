package fresh;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
class Targets {
 static int w=780,h=440,n=w*h;
 static int[] load(String f,int y)throws Exception{return ImageIO.read(new File(f)).getRGB(0,y,w,h,null,0,w);}
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){int r=c>>16&255;return (c>>>24)>120&&r>146&&r>(c&255)+8;}
 static boolean[] near(int[] a){
 int[] r=new int[n];boolean[] b=new boolean[n];for(int i=w+1;i<n;i++)r[i]=hair(a[i])?1:Math.min(99,1+Math.min(r[i-1],r[i-w]));
 for(int i=n-w-2;i>=0;i--){r[i]=Math.min(r[i],1+Math.min(r[i+1],r[i+w]));b[i]=r[i]<=16;}return b;}
 public static void main(String[]args)throws Exception{
 String dir=args[0]+"/",out=dir;var lines=Files.readAllLines(Path.of(dir+"overall.csv"));

 String previous=System.getProperty("prior")+"/",old=previous.replace("-r55","-r53");
 var pts=new PrintWriter(out+"sites.csv");var log=new PrintWriter("pilot-r55.csv");log.println("k,sec,art,offset,screen,area,red54,red55,restored,other,skin54,skin55,hairLost54,hairLost55,extra54,extra55,overlap54,overlap55,clear54,clear55,hiddenSkin,alphaDiff");
 for(int k=0;k<=192;k++){if(!lines.get(k+1).split(",")[2].equals("0.0"))continue;
 String[] row=lines.get(k+1).split(",");String ref=row[1];
 String zf=k%2==0?"ZoomHair"+(398+k/2)+".png":"mid55_"+k/2+".png";
 int[] ar=load(dir+"../v1-turn-r13/hair-art/"+ref+"-plain.png",0),front=load(old+"front"+k+".png",47),bang=load(old+"solo"+k+".png",47),side=load(old+"side"+k+".png",47),prev=load(previous+zf.replace("mid55","mid55"),0),live=load(previous+zf,0),b=load(previous+"solo"+k+".png",47),s=load(previous+"side"+k+".png",47);
 boolean[] nb=near(bang),ns=near(side);int[] mark=live.clone();
 for(int z=0;z<2;z++){
 int lo=z==0?150:420,hi=z==0?360:630;
 int[] v=new int[17];
 for(int y=125;y<365;y++)for(int x=lo;x<hi;x++){
 int i=x+y*w; if(!ns[i]||!nb[i])continue;
 boolean ah=hair(ar[i]),ph=hair(prev[i]),lh=hair(live[i]);
 if(hair(side[i])&&hair(bang[i]))v[11]++;
 if(hair(s[i])&&hair(b[i]))v[12]++;
 if(skin(prev[i]))v[5]++;if(skin(live[i]))v[6]++;
 if(ah&&!ph)v[7]++;if(ah&&!lh)v[8]++;
 if(!ah&&ph)v[9]++;if(!ah&&lh)v[10]++;
 if((prev[i]>>>24)<=120)v[13]++;if((live[i]>>>24)<=120)v[14]++;
 if((prev[i]>>>24)!=(live[i]>>>24))v[16]++;
 if(skin(ar[i])&&skin(prev[i])&&lh){v[15]++;mark[i]=0xffe08c2b;}
 if(!ah||hair(front[i]))continue;
 int cnt=0;for(int u=-3;u<=3;u++)for(int l=-3;l<=3;l++)if(hair(ar[i+u+w*l]))cnt++;
 if(cnt<34)continue;
 if(row[2].equals("0.0")&&skin(prev[i])) pts.println("point,"+k+",128,"+x+","+(y+47)+",1");v[0]++;if(skin(live[i]))v[2]++;
 if(skin(prev[i])){v[1]++;if(lh){v[3]++;mark[i]=0xff00bb92;}else if(!skin(live[i])){v[4]++;mark[i]=0xffae6ded;}}
 if(skin(live[i]))mark[i]=0xffff3249;}
 log.printf("%d,%.3f,%s,%s,%s",k,k/60.,ref,row[2],z==0?"L":"R");for(int p:v)log.print(","+p);log.println();}
}pts.close();}}
