package fresh;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
class CheckSeam {
 static int w=780,h=440,n=w*h;
 static int[] load(String f,int y)throws Exception{return ImageIO.read(new File(f)).getRGB(0,y,w,h,null,0,w);}
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){int r=c>>16&255;return (c>>>24)>120&&r>146&&r>(c&255)+8;}
 static boolean[] near(int[] a){
 int[] r=new int[n];boolean[] b=new boolean[n];for(int i=w+1;i<n;i++)r[i]=hair(a[i])?1:Math.min(99,1+Math.min(r[i-1],r[i-w]));
 for(int i=n-w-2;i>=0;i--){r[i]=Math.min(r[i],1+Math.min(r[i+1],r[i+w]));b[i]=r[i]<=16;}return b;}
 public static void main(String[]args)throws Exception{
 String dir=args[0]+"/",out=dir;var lines=Files.readAllLines(Path.of(dir+"overall.csv"));

 String previous=System.getProperty("prior")+"/",old=previous.replace("-r54","-r53");
 var log=new PrintWriter(out+"seam.csv");log.println("k,sec,art,offset,screen,area,red54,red55,restored,other,skin54,skin55,hairLost54,hairLost55,extra54,extra55,overlap54,overlap55,clear54,clear55,hiddenSkin,alphaDiff");
 for(int k=0;k<=192;k++){
 String[] row=lines.get(k+1).split(",");String ref=row[1];
 String zf=k%2==0?"ZoomHair"+(398+k/2)+".png":"mid55_"+k/2+".png";
 int[] ar=load(dir+"../v1-turn-r13/hair-art/"+ref+"-plain.png",0),front=load(old+"front"+k+".png",47),bang=load(old+"solo"+k+".png",47),side=load(old+"side"+k+".png",47),prev=load(previous+zf.replace("mid55","mid54"),0),live=load(zf,0),b=load("solo"+k+".png",47),s=load("side"+k+".png",47);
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
 v[0]++;if(skin(live[i]))v[2]++;
 if(skin(prev[i])){v[1]++;if(lh){v[3]++;mark[i]=0xff00bb92;}else if(!skin(live[i])){v[4]++;mark[i]=0xffae6ded;}}
 if(skin(live[i]))mark[i]=0xffff3249;}
 log.printf("%d,%.3f,%s,%s,%s",k,k/60.,ref,row[2],z==0?"L":"R");for(int p:v)log.print(","+p);log.println();}
 var pic=new BufferedImage(4*456,326,1);var g=pic.createGraphics();g.setColor(new Color(0x172437));g.fillRect(0,0,pic.getWidth(),326);g.setFont(new Font("Meiryo",1,17));
 int j=0;for(int[] data:new int[][]{ar,prev,live,mark}){
 var im=new BufferedImage(w,h,2);im.setRGB(0,0,w,h,data,0,w);int x=j*456;
 g.setColor(Color.WHITE);g.drawString(new String[]{String.format("原画 %s    %.3f s",ref,(k+2*Double.parseDouble(row[2]))/60.),"改訂54",String.format("改訂55    %.3f s",k/60.),"緑  髪色に復帰   赤  肌色   橙  肌の被覆"}[j],x+10,25);
 g.setColor(new Color(0xeff2f5));g.fillRect(x,36,454,290);g.drawImage(im,x,36,x+454,326,163,96,617,386,null);j++;}
 g.dispose();ImageIO.write(pic,"png",new File("seam"+k+".png"));log.flush();}
 log.close();}
}
