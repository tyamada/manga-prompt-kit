import java.io.*;
import javax.imageio.*;
class Ranges{public static void main(String[] args)throws Exception{
for(var n:"right45 right135 left135 left45 back".split(" ")){
var im=ImageIO.read(new File((false?"":"art/")+n+".png"));
for(int y:n.equals("feet")?new int[]{500,520,600,665}:n.equals("heads")?new int[]{630,650}:new int[]{800,1427}){
int start=-1;String r="";
for(int x=0;x<im.getWidth();x++){int p=im.getRGB(x,y);if(p<0){if(start<0)start=x;}else if(start>=0){if(x-start>5)r+=" "+start+"-"+(x-1);start=-1;}}
System.out.println(n+y+r);}}}}
