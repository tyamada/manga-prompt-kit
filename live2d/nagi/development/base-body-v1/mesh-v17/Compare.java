import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
class Compare{
 public static void main(String[] args)throws Exception{
 var sheet=new BufferedImage(1430,1148,1);var g=sheet.createGraphics();
 g.setColor(new Color(0xf4f7fa));g.fillRect(0,0,1430,1148);g.setFont(new Font("Yu Gothic",1,19));
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 int[][] regions={{120,330,300},{228,515,285},{433,192,315},{390,700,345},{440,65,305},{440,65,305}};
 int i=0;
 for(String tag:new String[]{"wave-041","explain-025","bow-040","shift-028","turn-023","mouth-028"}){
 String[] pair=tag.split("-");
 int x=i%2*715+8,y=i/2*369+30;
 g.setColor(new Color(0x173552));
 g.drawString(new String[]{"あいさつ","説明","お礼","左右の重心移動","顔の左右往復","口の開閉"}[i]+"   "+String.format("%.3f s",Integer.parseInt(pair[1])/30.),x+4,y);
 int[] r=regions[i];int height=i==3?458:r[2]*5/4;
 for(int col=0;col<3;col++){
 String file=switch(col){case 0->"../motion-v5/art/"+tag+"-front";case 1->args[1]+"/"+pair[0]+"-clean";default->args[0]+"/"+pair[0]+"-clean";};
 var img=ImageIO.read(new File(file+".png"));int u=x+col*234,k=1;
 g.setColor(Color.WHITE);g.fillRect(u,y+14,232,303);
 g.drawImage(img,u,y+14,u+232,y+14+height*232/r[2],r[0]/k,r[1]/k,(r[0]+r[2])/k,(r[1]+height)/k,null);
 g.setColor(new Color(0x173552));g.drawString(new String[]{"動作原画 v5","メッシュ v16","メッシュ v17"}[col],u+54,y+339);
 }
 i++;
 }
 ImageIO.write(sheet,"png",new File("reference.png"));
 }
}
