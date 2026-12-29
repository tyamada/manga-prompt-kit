import java.io.*;
import java.util.*;
import java.awt.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Track{
 public static void main(String[]args)throws Exception{
 var rows=Files.readAllLines(Path.of(args[0],"tracks.txt"));
 var sheet=new BufferedImage(1280,4*144,1);var g=sheet.createGraphics();g.setColor(Color.WHITE);g.fillRect(0,0,1280,576);g.setColor(Color.BLACK);
 var p=new ProcessBuilder("ffmpeg","-v","error","-i",args[1],"-pix_fmt","bgr24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 var im=new BufferedImage(592,794,BufferedImage.TYPE_3BYTE_BGR);byte[] data=((DataBufferByte)im.getRaster().getDataBuffer()).getData();
 int row=0;int[] prior=new int[160*120];boolean[] last=new boolean[160*120];
 try(var log=new PrintWriter(args[3])){
 log.println("motion,frame,switchFrame,shift,area,meanLumaStep");
 for(int i=0;i<511;i++){
 if(p.getInputStream().readNBytes(data,0,data.length)!=data.length)throw new Error();
 if(row>=rows.size())continue;
 String[] a=rows.get(row).split(" ");if(i!=Integer.parseInt(a[0]))continue;
 double x=Double.parseDouble(a[4]),y=Double.parseDouble(a[5]),t=Double.parseDouble(a[6]);
 int ox=row%8*160,oy=row/8*144,area=0,diff=0,delta=0,common=0;
 for(int j=0;j<120;j++)for(int k=0;k<160;k++){
 int bx=(int)((x+k*Math.cos(t)-(j-60)*Math.sin(t))/2),by=(int)((y+k*Math.sin(t)+(j-60)*Math.cos(t))/2);
 int c=im.getRGB(bx,by);sheet.setRGB(ox+k,oy+j,c);
 boolean cur=(c&255)<230;int n=j*160+k;int lum=((c>>16&255)*77+(c>>8&255)*150+(c&255)*29)>>8;
 if(cur&&last[n]&&k>=32&&k<126){common++;delta+=Math.abs(lum-prior[n]);}prior[n]=lum;
 if(cur!=last[n])diff++;last[n]=cur;if(cur)area++;
 }
 g.drawString(a[1]+" "+a[2]+" "+diff,ox+5,oy+134);
 if(row%8!=0)log.println(a[1]+","+a[2]+","+a[3]+","+diff+","+area+","+String.format(Locale.ROOT,"%.3f",delta/(double)Math.max(1,common)));
 row++;
 }}
 if(p.waitFor()!=0)throw new Error();
 ImageIO.write(sheet,"png",new File(args[2]));
 }}
