import java.awt.image.*;import java.io.*;import javax.imageio.*;
class Diff61{
 public static void main(String[]args)throws Exception{
 for(String s:args){
 BufferedImage a=ImageIO.read(new File(System.getProperty("prior"),s+".png")),b=ImageIO.read(new File(s+".png"));
 int n=0,w=a.getWidth(),h=a.getHeight(),l=w,r=0,u=h,d=0,alpha=0,max=0,large=0;
 for(int y=0;y<h;y++)for(int x=0;x<w;x++){
 int p=a.getRGB(x,y),q=b.getRGB(x,y);if(p==q)continue;
 n++;l=Math.min(l,x);u=Math.min(u,y);r=Math.max(r,x);d=Math.max(d,y);
 if(p>>>24!=q>>>24)alpha++;
 int diff=0;for(int j=0;j<=24;j+=8)diff=Math.max(diff,Math.abs((p>>j&255)-(q>>j&255)));if(diff>3)large++;max=Math.max(max,diff);
 }
 System.out.println(s+" "+n+" "+l+"-"+r+","+u+"-"+d+" alpha "+alpha+" max "+max+" large "+large);
 }}}
