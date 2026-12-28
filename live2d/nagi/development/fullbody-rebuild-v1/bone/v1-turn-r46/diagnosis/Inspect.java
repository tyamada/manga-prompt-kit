import java.awt.*;import java.awt.image.*;import java.io.*;import javax.imageio.*;import static java.lang.Math.*;
class Inspect{
 static BufferedImage read(String file)throws Exception{return ImageIO.read(new File(file+".png"));}
 static boolean skin(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return r>177&&r>b+12&&g>b+1;}
 static boolean hair(int c){int r=c>>16&255;return r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static double l(int c){return .299*(c>>16&255)+.587*(c>>8&255)+.114*(c&255);}
 static int line(BufferedImage a,int x){
 double best=65;int at=0;
 for(int y=79;y<=130;y++){
 int c=a.getRGB(x,y-6);
 if(!skin(c)||(c>>16&255)<=230||(c>>8&255)<=184||!skin(a.getRGB(x,y+6)))continue;
 double v=l(c)-l(a.getRGB(x,y));if(v>best){best=v;at=y;}
 }return at;}
 static double dip(BufferedImage a,int x,int y){double v=255;
 for(int i=-1;i<=1;i++)v=min(v,l(a.getRGB(x,y+i)));return v;}
 public static void main(String[]args)throws Exception{
 var jaw=new BufferedImage(1080,6*115,1);var g=jaw.createGraphics();
 var out=new PrintWriter("diagnosis/inspect.csv");
 out.println("frame,common,within4,medianDy,doubleCandidates,bangsDiff,leftDiff,rightDiff,bangsChange,leftChange,rightChange,bangsFlash,leftFlash,rightFlash");
 BufferedImage[] a=new BufferedImage[97],b=a.clone();
 for(int i=0;i<=96;i++){a[i]=read("face/"+i);b[i]=read(args[0]+"/ZoomHair"+(398+i)).getSubimage(210,320,360,142);}
 for(int i=0;i<=96;i++){
 out.print(i);
 if(i>0){
 var mid=read("middle/46-"+(i-1));var ds=new java.util.ArrayList<Integer>();int near=0,both=0;
 for(int x=32;x<328;x++){
 int p=line(b[i-1],x),q=line(b[i],x);if(p*q==0)continue;
 ds.add(q-p);if(abs(p-q)<=4)near++;
 else{double m=l(mid.getRGB(x,(p+q)/2));if(m-max(dip(mid,x,p),dip(mid,x,q))>18)both++;}
 }
 ds.sort(null);out.print(","+ds.size()+","+near+","+(ds.isEmpty()?"":ds.get(ds.size()/2))+","+both);
 if(i>=63&&i<=68){int y=(i-63)*115;g.setColor(Color.WHITE);
 int k=0;for(var img:new BufferedImage[]{b[i-1],mid,b[i]}){g.drawString(String.format("%.3f s",(i-1+.5*k)/30),360*k+10,y+15);g.drawImage(img.getSubimage(0,49,360,93),360*k++,y+20,null);}}
 }else out.print(",,,,");
 for(int mode=0;mode<3;mode++)for(int[] box:new int[][]{{134,118,294,241},{66,205,146,354},{286,205,366,354}}){
 int n=0;
 for(int y=box[1];y<box[3];y++)for(int x=box[0];x<box[2];x++){
 int c=a[i].getRGB(x+840,y),d=mode==0?a[i].getRGB(x,y):a[max(0,i-1)].getRGB(x+840,y);
 if(!(hair(c)&&skin(d)||skin(c)&&hair(d)))continue;
 if(mode==2&&hair(d)!=hair(a[min(96,i+1)].getRGB(x+840,y)))continue;
 n++;}
 out.print(","+n);}
 out.println();}
 var sheet=new BufferedImage(1200,9*150,1);var h=sheet.createGraphics();
 int row=0;
 for(int i:new int[]{14,32,33,35,64,80,82,83,95}){
 int x=0;
 for(int j:new int[]{i,i-1,i,i+1}){
 h.setColor(Color.WHITE);h.drawString((x==0?"Art ":"R46 ")+j+"  "+String.format("%.3f",j/30.),x, row+14);
 h.drawImage(a[j].getSubimage((x==0?0:840)+45,130,330,231),x,row+18,190,132,null);x+=190;}
 for(int u:new int[]{0,840}){h.drawImage(a[i].getSubimage(u+103,148,220,141),x,row+6,null);x+=220;}
 row+=150;}
 h.dispose();ImageIO.write(sheet,"png",new File("diagnosis/hair.png"));
 var compare=new BufferedImage(1110,8*205,1);var c=compare.createGraphics();row=0;
 for(int i:new int[]{14,32,33,64,65,80,82,95}){
 int x=0;for(int rev=44;rev<=46;rev++){
 var img=read(args[0].replace("-r46","-r"+rev)+"/ZoomHair"+(398+i));
 c.setColor(Color.WHITE);c.drawString("R"+rev+"   "+i+"   "+String.format("%.3f s",i/30.),x+10,row+14);
 c.drawImage(img.getSubimage(207,177,366,185),x,row+18,null);x+=370;
 } row+=205;}
 c.dispose();ImageIO.write(compare,"png",new File("diagnosis/versions.png"));
 out.close();g.dispose();ImageIO.write(jaw,"png",new File("diagnosis/jaw.png"));
 }
}
