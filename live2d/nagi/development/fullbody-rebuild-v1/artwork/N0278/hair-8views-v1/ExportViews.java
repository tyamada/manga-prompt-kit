import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
public class ExportViews {
 static String[] names={"front","right45","right90","right135","back","left135","left90","left45"};
 static String[] layers={"bare","bangs","side","back"};
 static String[] labels={"正面","右前45°","右側面","右後45°","背面","左後45°","左側面","左前45°"};
 static String[] cap={"髪なし","前髪のみ","横髪のみ","後ろ髪のみ"};
 static void board(boolean heads)throws Exception{
  int w=heads?182:158,h=heads?214:414;
  var out=new BufferedImage(8*w+104,4*h+60,1);var g=out.createGraphics();g.setColor(new Color(0x192644));g.fillRect(0,0,out.getWidth(),out.getHeight());
  g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  g.setFont(new Font("Meiryo",Font.BOLD,15));g.setColor(Color.WHITE);g.drawString("凪   /  v1",15,33);
  for(int j=0;j<4;j++)for(int i=0;i<8;i++){
   int x=100+i*w,y=55+j*h;
   g.setColor(Color.WHITE);g.drawString(labels[i],x+w/2-g.getFontMetrics().stringWidth(labels[i])/2,33);g.drawString(cap[j],10,y+h/2);
   g.setColor(new Color((i+j)%2==0?0xf7f8fb:0xe6edf6));g.fillRect(x,y,w-2,h-2);
   var m=ImageIO.read(new File(layers[j]+"/"+names[i]+".png"));
   int a=heads?207:125,b=heads?5:0;
   g.drawImage(m,x,y,x+w-2,y+h-2,a,b,640-a,heads?270:1024,null);
  }
  ImageIO.write(out,"png",new File(heads?"heads.png":"views.png"));
 }
 public static void main(String[] args)throws Exception{
  try(var log=new PrintWriter("views.csv")){
   log.println("direction,layer,inputWidth,inputHeight,cutL,cutR,x0,y0,x1,y1,outputBottom,outputHeight");
   for(int i=0;i<11;i++){
    var im=ImageIO.read(new File(args[i]));int w=im.getWidth(),h=im.getHeight();
    int[] freq=new int[w],cuts={0,0,0,0,w};
    for(int x=0;x<w;x++)for(int y=0;y<h;y++)if((im.getRGB(x,y)>>>24)>96)freq[x]++;
    for(int k=1;k<4;k++){int mid=k*w/4,cut=mid;
     for(int x=mid-w/10;x<=mid+w/10;x++)if(freq[x]*w+Math.abs(x-mid)<freq[cut]*w+Math.abs(cut-mid))cut=x;
     cuts[k]=cut;
    }
    System.out.println(i+" "+w+"x"+h+" cuts "+Arrays.toString(cuts)+" "+freq[cuts[1]]+" "+freq[cuts[2]]+" "+freq[cuts[3]]);
    for(int j=0;j<4;j++){
     if(i==10&&j>=2)continue;
     if(i<8&&(j==1||j==3&&(i==3||i==5)))continue;
     int layer=i<8?j:i==10?3:1;
     int dir=i<8?i:i==10?(j==0?3:5):(i-8)*4+j;
     int l=w,r=0,t=h,b=0;
     for(int x=cuts[j];x<cuts[j+1];x++)for(int y=0;y<h;y++)if((im.getRGB(x,y)>>>24)>170){
      l=Math.min(l,x);r=Math.max(r,x);t=Math.min(t,y);b=Math.max(b,y);
     }
     int target=(layer==0||layer==2)?918:930;
     double scale=target/(double)(b-t+1);
     int cx=(l+r)/2;
     var out=new BufferedImage(640,1024,2);var g=out.createGraphics();
     g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
     g.translate(320,982);g.scale(scale,scale);g.translate(-cx,-b-1);
     g.drawImage(im.getSubimage(cuts[j],0,cuts[j+1]-cuts[j],h),cuts[j],0,null);g.dispose();
     new File(layers[layer]).mkdirs();ImageIO.write(out,"png",new File(layers[layer]+"/"+names[dir]+".png"));
     log.println(names[dir]+","+layers[layer]+","+w+","+h+","+cuts[j]+","+cuts[j+1]+","+l+","+t+","+r+","+b+",982,"+target);
    }
   }
  }
  board(true);board(false);
 }
}
