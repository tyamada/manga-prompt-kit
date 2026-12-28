import java.awt.*;
import java.io.*;
import java.awt.image.*;
import javax.imageio.*;
class Detail{
 public static void main(String[]args)throws Exception{
 var pic=new BufferedImage(968,990,1);var g=pic.createGraphics();g.setColor(new Color(0x172437));g.fillRect(0,0,968,990);g.setFont(new Font("Meiryo",1,18));g.setColor(Color.WHITE);
 int r=0;for(int[] item:new int[][]{{34,450,245},{64,467,246},{100,305,270},{67,477,249}}){
 int k=item[0],x=item[1]-163-48,y=item[2]-96-48,top=48+r*228;var im=ImageIO.read(new File("seam"+k+".png"));
 g.drawString(String.format("%.3f",k/60.),13,top+86);g.drawString(r==2?"画面左":"画面右",13,top+113);
 int j=0;for(int i:new int[]{0,1,2,3}){int left=100+216*j,xx=x+456*i;if(r==0)g.drawString(new String[]{"正面原画","改訂54","改訂55","隙間の判定"}[j],left+14,30);
 g.drawImage(im,left,top,left+212,top+212,xx,36+y,xx+96,y+132,null);j++;}r++;
 }g.setFont(new Font("Meiryo",0,15));g.drawString("赤　肌色が残る　 緑　髪色に復帰　 紫　中間色　 橙　肌を被覆　 1.117 秒の参照原画は 1.067 秒",30,978);
 g.dispose();ImageIO.write(pic,"png",new File(args[0],"detail.png"));}}
