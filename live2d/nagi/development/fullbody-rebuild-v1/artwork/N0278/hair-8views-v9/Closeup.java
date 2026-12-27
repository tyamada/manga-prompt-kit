import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
class Closeup extends Locks {
 public static void main(String[] args)throws Exception{
 var m=new BufferedImage(960,960,1);var g=page(m);
 int row=0;
 for(int[] roi:new int[][]{{7,297,253},{3,365,253},{6,270,124}}){
 var src=ImageIO.read(new File(root,"skin/"+dirs[roi[0]]+".png"));
 for(int col=0;col<4;col++){
 int x=roi[1]-200+240*col,y=roi[2]-65+340;
 g.drawImage(src,240*col,320*row,240*col+240,320*row+320,x,y,x+78,y+104,null);}
 row++;}
 g.dispose();save(m,"details");
 }}
