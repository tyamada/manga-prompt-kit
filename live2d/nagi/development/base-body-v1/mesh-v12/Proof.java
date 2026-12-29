import java.awt.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.ImageIO;
class Proof{
 static BufferedImage img(String path)throws Exception{return ImageIO.read(new File(path+".png"));}
 static Graphics2D prepare(BufferedImage b){
 var g=b.createGraphics();g.setColor(new Color(0xf2f6fa));g.fillRect(0,0,b.getWidth(),b.getHeight());g.setColor(new Color(0x173552));g.setFont(new Font("Yu Gothic",1,20));g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);return g;
 }
 public static void main(String[]args)throws Exception{
 var b=new BufferedImage(1170,868,1);var g=prepare(b);
 String[] labels={"正面原画","メッシュ合成（アトラス）","白・黒背景での最大差 × 80"};
 for(int k=0;k<3;k++){
 var im=img(new String[]{"../front-v1/idle","idle","difference"}[k]);int x=k*390,s=k==0?106:202;
 g.drawString(labels[k],x+35,41);g.drawImage(im,x,61,x+390,854,s,0,s+780,1586,null);}
 ImageIO.write(b,"png",new File("comparison.png"));
 b=new BufferedImage(1320,904,1);g=prepare(b);
 String[] list={"wave","explain","bow","shift","turn","mouth"};
 labels=new String[]{"あいさつ  1.367 s","説明  0.833 s","お礼  1.333 s","左右の重心移動  0.933 s","顔の左右往復  0.767 s","口の開閉  0.933 s"};
 g.drawString("赤   内部の透過候補（自然な空間を含む）　　　 緑   補完で覆った範囲　　　 青   本体同士の重なり",42,38);
 for(int i=0;i<6;i++){
 int x=(i%3)*440,y=(i/3)*422+55;var im=img(args[0]+"/"+list[i]);
 g.drawString(labels[i],x+23,y+25);int l=new int[]{128,197,294,180,417,417}[i],t=new int[]{110,299,163,350,35,35}[i];
 int size=i<4?760:350;
 g.drawImage(im,x+12,y+37,x+428,y+417,l,t,l+size,t+size*380/416,null);
 }
 ImageIO.write(b,"png",new File("proof.png"));
 }
}
