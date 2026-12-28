package fresh;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Compare59 extends CheckSeam {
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
 if(R>L){found++;err+=bestScore*.5;artW+=R-L;widthErr+=abs(r-l-R+L);centerErr+=abs(l+r-L-R)*.5;}
 }
 return new double[]{n,area,tip,width/max(1,n),rough/max(1,roughN),found,artW/max(1,found),err/max(1,found),widthErr/max(1,found),centerErr/max(1,found),area-support,ear,earOver,change};
 }
 public static void main(String[]args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("overall.csv"));String old=System.getProperty("prior")+"/";
 int[][] prev=new int[4][];
 try(var out=new PrintWriter(d.resolve("audit/tufts.csv").toFile());var all=new PrintWriter(d.resolve("audit/visible.csv").toFile())){
 out.println("k,sec,ref,offset,strand,rev,rows,area,bottomY,width,roughness,matchedRows,matchedArtWidth,edgeMAE,widthMAE,centerMAE,offArtHair,earSkinIntersect,earSkinCovered,change");
 all.println("k,sec,ref,offset,xor58,xor59,skinCovered58,skinCovered59,hairMiss58,hairMiss59,earZoneXor58,earZoneXor59");
 for(int k=0;k<=192;k++){
 var f=rows.get(k+1).split(",");var ref=f[1];String z=k%2==0?"ZoomHair"+(398+k/2)+".png":"mid59_"+k/2+".png";
 int[] art=read(d.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toString(),0);
 int[][] full={read(old+z.replace("mid59_","mid58_"),0),read(z,0)};
 int[] metrics=new int[8];
 for(int y=top;y<bottom;y++)for(int x=left;x<right;x++){
 int j=780*y+x;for(int v=0;v<2;v++){
 boolean a=hair(art[j]),b=hair(full[v][j]);
 if(a!=b){metrics[v]++;if(x>=420&&y>=265&&y<360)metrics[6+v]++;}
 if(skin(art[j])&&b)metrics[2+v]++;
 if(a&&!b)metrics[4+v]++;}}
 all.printf(Locale.ROOT,"%d,%.4f,%s,%s",k,k/60.,ref,f[2]);for(int m:metrics)all.print(","+m);all.println();
 int[][] solo=new int[4][];
 for(int i=0;i<4;i++){
 String name=i<2?"ear":"cheek";int v=i%2;
 var p=read((v==0?"prior":"")+name+k+".png",47);solo[i]=p;
 var scores=analyze(p,art,prev[i],full[v]);prev[i]=p;
 out.printf(Locale.ROOT,"%d,%.4f,%s,%s,%s,%d",k,k/60.,ref,f[2],name,58+v);
 for(double score:scores)out.printf(Locale.ROOT,",%.5f",score);out.println();}
 var im=new BufferedImage(1456,832,BufferedImage.TYPE_INT_RGB);var g=im.createGraphics();
 g.setColor(new Color(0x142132));g.fillRect(0,0,1456,832);g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,24));
 g.drawString(String.format(Locale.ROOT,"瀬尾凪　画面右の短い横髪    %.3f 秒     原画 %s   %.3f 秒",k/60.,ref,(k+Double.parseDouble(f[2])*2)/60.),28,40);
 int j=0;for(int[] p:new int[][]{art,full[0],full[1],solo[0],solo[1],solo[2],solo[3]}){
 var tmp=new BufferedImage(780,440,BufferedImage.TYPE_INT_ARGB);tmp.setRGB(0,0,780,440,p,0,780);
 boolean first=j<3;int x=first?22+j*470:22+(j-3)*353,y=first?92:512,ww=first?457:340,hh=first?366:290;
 g.setFont(new Font("Meiryo",1,18));g.setColor(Color.WHITE);g.drawString(new String[]{"正面原画","改訂58","改訂59","耳側   58","耳側   59","頬側   58","頬側   59"}[j],x,y-11);
 g.setColor(new Color(0xe4ebf3));g.fillRect(x,y,ww,hh);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 g.drawImage(tmp,x,y,x+ww,y+hh,first?336:370,first?152:160,first?666:650,first?416:399,null);j++;}
 g.dispose();ImageIO.write(im,"png",new File("strand"+k+".png"));
 if(k%20==0){out.flush();all.flush();System.out.println("PASS "+k);}
 }}}
}
