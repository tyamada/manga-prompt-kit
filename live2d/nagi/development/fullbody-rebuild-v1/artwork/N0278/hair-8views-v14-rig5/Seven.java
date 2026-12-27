package testhair;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Seven{
 public static void main(String[] args)throws Exception{
 var out=new BufferedImage(785,1076,1);var g=out.createGraphics();
 g.setColor(Color.WHITE);g.fillRect(0,0,785,1076);g.setColor(Color.DARK_GRAY);
 g.setFont(new Font("SansSerif",1,16));
 for(int k=0;k<3;k++)g.drawString(new String[]{"Idle","v13","v14"}[k],270+197*k,26);
 try(var csv=new PrintWriter("seven.csv")){
 csv.println("view,mode,value,x,y,idle,v13,v14");
 int row=0;
 for(String line:Files.readAllLines(Path.of("../hair-8views-v13-rig4/points.csv"))){
 if(!line.matches(".*,(closed|wide|deep),.*"))continue;
 var f=line.split(",");int x=Integer.parseInt(f[3]),y=Integer.parseInt(f[4]),top=39+row++*148;
 String tag=(f[1].equals("swing")?0:f[1].equals("temple")?1:2)+"_"+f[2];
 g.setColor(Color.DARK_GRAY);g.drawString(f[0]+"  "+f[1]+" "+f[2],8,top+54);g.drawString("("+x+", "+y+")",8,top+79);
 csv.print(String.join(",",f[0],f[1],f[2],f[3],f[4]));
 for(int k=0;k<3;k++){
 var img=ImageIO.read(new File(args[0]+(k==1?13:14)+"/"+f[0]+"/"+(k==0?"0_0":tag)+".png"));
 int l=196+k*197;
 for(int a=0;a<21;a++)for(int b=0;b<15;b++){g.setColor(new Color((a+b)%2==0?0xa2dfe3:0x78bfce));g.fillRect(l+9*a,top+9*b,9,9);}
 g.drawImage(img,l,top,l+189,top+135,x-10,y-7,x+11,y+8,null);
 g.setColor(new Color(0xf87324));g.drawRect(l+89,top+62,10,10);
 csv.print(","+(img.getRGB(x,y)>>>24));
 }
 csv.println();
 }
 if(row!=7)throw new AssertionError();
 }
 g.dispose();ImageIO.write(out,"png",new File("seven.png"));
 }
}
