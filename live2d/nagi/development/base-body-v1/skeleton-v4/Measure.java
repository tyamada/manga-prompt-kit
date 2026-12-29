import javax.imageio.*;import java.io.*;
class Measure{public static void main(String[] a)throws Exception{
for(String n:new String[]{"right90","left90","right45","left45","back"}){
var im=ImageIO.read(new File("art/"+n+".png"));
for(int y:n.endsWith("90")?new int[]{325,330}:n.equals("back")?new int[]{792,793,794,795}:new int[]{806,855,934,937}){
String r="";int b=0;
for(int x=0;x<992;x++){int p=im.getRGB(x,y);if(p<0&&(!n.endsWith("45")||((p>>16)&255)>(p&255)+15)){if(b==0)b=x;}else if(b>0){if(x-b>2)r+=" "+b+"-"+(x-1);b=0;}}
System.out.println(n+y+r);}}}}
