package fresh;
import java.nio.file.*;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import static java.lang.Math.*;
public class Detail extends Audit{
 public static void main(String[] args)throws Exception{
 Path root=Path.of(args[0]);var rows=Files.readAllLines(root.resolve("frames.csv"));
 var out=new BufferedImage(1296,1064,1);var pen=out.createGraphics();pen.setColor(new Color(0xf1f5fa));pen.fillRect(0,0,1296,1064);
 pen.setColor(new Color(0x173142));pen.setFont(new Font("Meiryo",1,18));String[] labels={"原画","改訂35","改訂36"};for(int k=0;k<3;k++)pen.drawString(labels[k],290+k*386,27);
 var boxes=new int[][]{{64,85,402,270,180},{17,240,104,270,180},{35,223,131,270,180},{50,183,737,270,180}};
 int[][] last=new int[2][];
 try(var p=new PrintWriter(root.resolve("detail.csv").toFile())){
 p.println("frame,time,offset,rev,window,hairXor,skinXor,slotsXor,diagXor,clear,stepHair,stepSkin,stepRGB");
 for(int i=0;i<97;i++){
 var row=rows.get(i+1).split(",");var ref=ImageIO.read(root.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile());
 var a=ref.getRGB(0,0,W,H,null,0,W);boolean[] ha=new boolean[a.length];for(int j=0;j<a.length;j++)ha[j]=hair(a[j]);
 for(int rev=0;rev<2;rev++){
 var im=ImageIO.read(new File((rev==0?"ZoomOld":"Zoom")+"Hair"+(398+i)+".png"));
 var b=im.getRGB(0,0,W,H,null,0,W);boolean[] hb=new boolean[b.length];for(int j=0;j<b.length;j++)hb[j]=hair(b[j]);
 for(int k=0;k<=4;k++){
 var z=k==4?new int[]{-1,10,10,W-20,H-20}:boxes[k];int x=z[1],y=z[2],w=z[3],h=z[4];
 if(k!=4&&abs(i-z[0])>7)continue;
 if(i==z[0]){int top=36+256*k;pen.drawString(row[1]+" 秒",12,top+126);
 for(int j=0;j<2;j++){int l=128+386*(j==0?0:rev+1);pen.drawImage(j==0?ref:im,l,top,l+378,top+252,x,y,x+w,y+h,null);}}
 int diff=0,s=0,g=0,d=0,e=0,sh=0,ss=0;double rgb=0;
 for(int v=y;v<y+h;v++)for(int u=x;u<x+w;u++){
 int j=v*W+u,f=flags(ha,j),l=flags(hb,j);
 if(ha[j]!=hb[j])diff++;if(skin(a[j])!=skin(b[j]))s++;
 if((f!=0)!=(l!=0))g++;if((f!=0&&(f&2)==0)!=(l!=0&&(l&2)==0))d++;
 if(l!=0&&enclosed(b,j))e++;
 if(i>0){int prev=last[rev][j];if(hair(prev)!=hb[j])sh++;if(skin(prev)!=skin(b[j]))ss++;
 for(int t=0;t<24;t+=8)rgb+=abs(((prev>>t&255)-245)*(prev>>>24)-((b[j]>>t&255)-245)*(b[j]>>>24))/255.;}
 }
 p.println(i+","+row[1]+","+row[3]+","+(35+rev)+","+z[0]+","+diff/9.+","+s/9.+","+g/9.+","+d/9.+","+e/9.+","+sh/9.+","+ss/9.+","+rgb/(w*h*3));
 }last[rev]=b;
 }}}
 pen.dispose();ImageIO.write(out,"png",root.resolve("detail.png").toFile());
 }
}
