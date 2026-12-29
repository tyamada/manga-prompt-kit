import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.io.*;
class HandProof {
 public static void main(String[] args)throws Exception{
  var sheet=new BufferedImage(1160,1004,BufferedImage.TYPE_INT_RGB);
  var g=sheet.createGraphics();
  g.setColor(new Color(0xf2f6fa));g.fillRect(0,0,1160,1004);
  g.setFont(new Font("Yu Gothic",Font.BOLD,22));
  g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  for(int r=0;r<3;r++){
   g.setColor(new Color(0x153451));g.drawString(new String[]{"動作原画 v5","メッシュ v10","メッシュ v11"}[r],12,65+r*320);
   Process p=r==0?null:new ProcessBuilder("ffmpeg","-v","error","-i",r==1?"../mesh-v10/preview.mp4":"preview.mp4","-vf","select=between(n\\,99\\,102)","-fps_mode","passthrough","-pix_fmt","bgr24","-f","rawvideo","-").redirectError(ProcessBuilder.Redirect.INHERIT).start();
   for(int i=0;i<4;i++){
    int x=12+288*i,y=76+320*r;
    if(r==0)g.drawString(String.format(java.util.Locale.ROOT,"%.3f s",(17+i)/30.),x+93,29);
    BufferedImage im;
    if(r==0)im=ImageIO.read(new File("../motion-v5/art/explain-0"+(17+i)+"-front.png"));
    else{im=new BufferedImage(592,794,BufferedImage.TYPE_3BYTE_BGR);var data=((DataBufferByte)im.getRaster().getDataBuffer()).getData();new DataInputStream(p.getInputStream()).readFully(data);}
    int k=r==0?1:2;
    g.setColor(Color.WHITE);g.fillRect(x,y,272,272);
    g.drawImage(im,x,y,x+272,y+272,186/k,614/k,458/k,886/k,null);
    g.setColor(new Color(0x153451));
   }
   if(p!=null&&p.waitFor()!=0)throw new IOException();
  }
  g.dispose();ImageIO.write(sheet,"png",new File("hand-reference.png"));
 }
}
