import java.awt.*;import java.io.*;import java.nio.file.*;import java.awt.image.*;import javax.imageio.*;
class Views{
 public static void main(String[]args)throws Exception{
 var b=new BufferedImage(1200,920,1);var g=b.createGraphics();g.setColor(new Color(0xf3f6fa));g.fillRect(0,0,1200,920);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
 g.setFont(new Font("SansSerif",1,16));
 for(int m=0;m<2;m++){
 String id=m==0?"wave-041":"explain-025";
 int v=0;
 for(String view:new String[]{"front","right45","right90","left45"}){
 String s=Files.lines(Path.of("../motion-v4/projection.csv")).filter(l->l.startsWith(id+","+view+",Palm.R,")).findFirst().get();
 String[] p=s.split(",");int u=(int)Double.parseDouble(p[3]),h=(int)Double.parseDouble(p[4]);
 for(int j=0;j<2;j++){
 var im=ImageIO.read(new File((j==0?"../motion-v4/":"")+"art/"+id+"-"+view+".png"));
 int x=v*300,y=m*460+230*j;
 g.setColor(new Color(0x213951));g.drawString(id+"   /   "+view+"   /   v"+(4+j),x+12,y+21);
 g.setColor(Color.white);g.fillRect(x+2,y+28,296,200);
 g.drawImage(im,x+2,y+28,x+298,y+228,u-130,h-88,u+130,h+88,null);
 }
 v++;
 }
 }
 ImageIO.write(b,"png",new File("views.png"));
}}
