import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.nio.file.*;
class Sheet{
 public static void main(String[] a)throws Exception{
 var rows=Files.readAllLines(Path.of("../v1-turn-r64/overall.csv"));
 for(int g=0;g<3;g++){
 int[] keys=g==0?new int[]{67,97,131,185,189}:g==1?new int[]{33,67,126,130,132,141,159,192}:new int[]{0,46,96,140,144,192};
 int w=g==0?220:380,h=g==0?164:182;
 var img=new BufferedImage((g==2?2:4)*w,keys.length*(h+24),1);var b=img.createGraphics();b.setColor(new Color(25,35,52));b.fillRect(0,0,img.getWidth(),img.getHeight());b.setColor(Color.WHITE);
 int top=0;
 for(int k:keys){int x=g==0?(k<90?280:k==131?375:345):210,y=g==0?70:320;
 for(int j=0;j<(g==2?2:4);j++){int t=g==2?k:Math.min(192,k+j-1-(k==192?1:0));boolean ref=j==3||g==2&&j==0;String id=rows.get(k+1).split(",")[1];if(t>192&&!ref)continue;
 var p=ref?Path.of("../v1-turn-r13/hair-art/"+id+"-plain.png"):Path.of(a[0],t%2==0?"ZoomHair"+(398+t/2)+".png":"mid64_"+t/2+".png");
 var im=ImageIO.read(p.toFile());b.drawString(ref?id+"  art":String.format("k%d    %.4f s",t,t/60.),j*w+8,top+16);
 b.drawImage(im,j*w,top+24,(j+1)*w,top+h+24,x,y,x+w,y+h,null);
 if(g==2){b.setColor(Color.YELLOW);b.drawLine(j*w+100,top+178,j*w+270,top+178);b.setColor(Color.CYAN);b.drawLine(j*w+100,top+164,j*w+270,top+164);b.setColor(Color.WHITE);}}
 top+=h+24;}
 b.dispose();ImageIO.write(img,"png",Path.of("area"+g+".png").toFile());}}}
