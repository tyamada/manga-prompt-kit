import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
class Switch{
 public static void main(String[] args)throws Exception{
 var rows=Files.readAllLines(Path.of(args[0],"switch.txt"));
 int n=rows.size()/4;
 var sheet=new BufferedImage(1040,182*n,1);var g=sheet.createGraphics();
 g.setColor(new Color(0xf4f7fa));g.fillRect(0,0,1040,sheet.getHeight());
 g.setFont(new Font("SansSerif",Font.BOLD,15));g.setColor(new Color(0x173552));
 for(int m=0;m<2;m++){
 var p=new ProcessBuilder("ffmpeg","-v","error","-i",m==0?"../mesh-v14/preview.mp4":"preview.mp4","-pix_fmt","bgr24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 var im=new BufferedImage(592,794,BufferedImage.TYPE_3BYTE_BGR);byte[] data=((DataBufferByte)im.getRaster().getDataBuffer()).getData();
 for(int i=0;i<511;i++){
 if(p.getInputStream().readNBytes(data,0,data.length)!=data.length)throw new Error();
 for(int q=0;q<rows.size();q++){
 var a=rows.get(q).split(" ");if(Integer.parseInt(a[0])!=i)continue;
 int x=Integer.parseInt(a[3]),y=Integer.parseInt(a[4]),left=m*520+q%4*128+5,top=q/4*182+26;
 g.drawString("v"+(m+8)+" "+a[1]+" "+a[2],left,top-6);
 g.drawImage(im,left,top,left+126,top+150,x-50,y-60,x+50,y+60,null);
 }}
 if(p.waitFor()!=0)throw new Error();
 }
 javax.imageio.ImageIO.write(sheet,"png",new File("switch.png"));
 }
}
