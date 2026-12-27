package fresh;
import java.io.*;
import java.nio.file.*;
import javax.imageio.*;
class Inside extends Audit{
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var rows=Files.readAllLines(d.resolve("frames.csv"));
 try(var log=new PrintWriter(d.resolve("inside.csv").toFile())){
 log.println("frame,offset,newEnclosed,formerEnclosed,matchingGaps,lostGaps,matchingSkin,lostSkin,changedPixels,lowestAlphaDelta,noGapWithin1px,newHairOnGap");
 for(int i=0;i<97;i++){
 var r=rows.get(i+1).split(",");
 int[] ref=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile()).getRGB(0,0,W,H,null,0,W);
 int[] old=ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 int[] now=ImageIO.read(new File("ZoomHair"+(398+i)+".png")).getRGB(0,0,W,H,null,0,W);
 boolean[] a=new boolean[ref.length],b=a.clone(),c=a.clone();
 for(int j=0;j<a.length;j++){a[j]=hair(ref[j]);b[j]=hair(old[j]);c[j]=hair(now[j]);}
 int q=0,absent=0,n=0,f=0,o=0,l=0,s=0,t=0,p=0,low=0;
 for(int y=10;y<H-10;y++)for(int x=10;x<W-10;x++){
 int j=y*W+x,u=old[j]>>>24,v=now[j]>>>24;
 if(enclosed(now,j)&&!enclosed(old,j))n++;if(enclosed(old,j)&&!enclosed(now,j))f++;
 low=Math.min(low,v-u);
 if(old[j]!=now[j])p++;
 if(flags(a,j)!=0&&flags(b,j)!=0){o++;if(flags(c,j)==0){l++;if(c[j])q++;boolean near=false;for(int dx=-2;dx<=2;dx++)for(int dy=-2;dy<=2;dy++)if(dx*dx+dy*dy<=4&&flags(c,j+dx+dy*W)!=0)near=true;if(!near)absent++;}}
 if(skin(ref[j])&&skin(old[j])){s++;if(!skin(now[j]))t++;}
 }
 log.println(i+","+r[3]+","+n+","+f+","+o+","+l+","+s+","+t+","+p+","+low+","+absent+","+q);
 }}
 }}
