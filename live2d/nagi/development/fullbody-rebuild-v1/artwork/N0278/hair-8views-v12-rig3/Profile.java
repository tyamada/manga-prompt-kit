import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import java.io.*;
class Profile extends Audit {
 public static void main(String[] args)throws Exception{
 var ref=read(6,0);
 var out=new BufferedImage(1248,945,1);var g=out.createGraphics();
 g.setColor(Color.WHITE);g.fillRect(0,0,1248,945);
 try(var p=new PrintWriter("../../hair-8views-v12-rig3/profile.csv")){
 p.println("version,mode,input,region,reference,actual,gained,lost,fartherThan5,iou");
 for(int v=11;v<=12;v++)for(int m=0;m<3;m++)for(int n=-4;n<=4;n++){
 if(n==0&&m!=0)continue;
 var img=ImageIO.read(new File(args[0]+v+"/left90/"+m+"_"+n+".png"));
 var diff=new BufferedImage(640,1024,2);
 for(int area=0;area<2;area++){
 int count=0,gain=0,loss=0,far=0;
 for(int y=130;y<202;y++)for(int x=270;x<348;x++){
 if(area==0&&(x<288||x>318||y<145||y>191))continue;
 boolean a=skin(ref.getRGB(x,y)),b=skin(img.getRGB(x,y));
 if(a)count++;
 if(a&&!b)loss++;
 if(!a&&b){gain++;boolean near=false;
 for(int i=-5;i<=5;i++)for(int j=-5;j<=5;j++)if(i*i+j*j<=25&&skin(ref.getRGB(x+i,y+j)))near=true;
 if(!near)far++;}
 diff.setRGB(x,y,a==b?img.getRGB(x,y):a?0xff00bfee:0xffff8300);
 }
 p.println(v+","+m+","+n+","+area+","+count+","+(count+gain-loss)+","+gain+","+loss+","+far+","+(count-loss)/(double)(count+gain));
 }
 if(n==0||m==2&&Math.abs(n)==4){
 int y=n==0?0:n<0?315:630;
 for(int c=0;c<4;c++){
 if(c==1&&v==12||c!=1&&v==11)continue;
 g.setColor(Color.DARK_GRAY);g.setFont(new Font("SansSerif",1,18));g.drawString(new String[]{"Original","v11","v12","Skin change"}[c]+(c==0?"":"   "+(n==0?"idle":"both "+n)),312*c+8,y+20);
 g.drawImage(c==0?ref:c==3?diff:img,c*312,y+26,c*312+312,y+314,270,130,348,202,null);
 }
 }
 }
 }
 g.dispose();ImageIO.write(out,"png",new File("../../hair-8views-v12-rig3/left-reference.png"));
 }
}
