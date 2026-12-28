import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
class CompareParts{
 static BufferedImage read(String name)throws Exception{
 var f=new File(name+".png");
 for(int i=0;!f.exists()&&i<150;i++)Thread.sleep(1000);
 return ImageIO.read(f);
 }
 public static void main(String[] args)throws Exception{
 File dir=new File(args[0]);var pic=new BufferedImage(1180,1420,1);var g=pic.createGraphics();
 g.setColor(new Color(0xe5edf5));g.fillRect(0,0,1180,1420);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 g.setFont(new Font("Meiryo",1,19));
 try(var out=new PrintWriter(new File(dir,"test.csv"))){
 out.println("group,k,sec,baseArea,withUnder,withDetail,underDelta,detailDelta");
 int pos=0;
 for(String name:new String[]{"short59","long59","bang59","back"}){
 for(int k:new int[]{0,2,33,46,95,96,97,138,144,186,192}){
 var a=read("base"+name+k);var c=read(name+k);var b=(name.equals("short59")||name.equals("bang59"))?read("clean"+name+k):c;
 double[] area=new double[3];int i=0;
 for(var im:new BufferedImage[]{a,b,c}){
 for(int pixel:im.getRGB(0,0,780,1344,null,0,780))area[i]+=(pixel>>>24)/255.;
 i++;}
 out.printf(java.util.Locale.ROOT,"%s,%d,%.3f,%.1f,%.1f,%.1f,%.1f,%.1f%n",name,k,k/60.,area[0],area[1],area[2],area[1]-area[0],area[2]-area[1]);
 if(!(name.equals("short59")&&(k==138||k==96)||name.equals("long59")&&k==46||name.equals("bang59")&&k==138||name.equals("back")&&k==46))continue;
 int x=0,y=pos++*284;
 for(var im:new BufferedImage[]{a,b,c}){
 int l=120,u=120,w=540,h=355;
 if(name.equals("long59"))u=298;
 if(name.equals("bang59"))u=68;
 if(name.equals("back")){l=0;w=780;u=201;h=515;}
 g.setColor(new Color(0x1e2c45));g.fillRect(x,y,392,35);g.setColor(Color.WHITE);
 g.drawString(x==0?String.format(java.util.Locale.ROOT,"%.3f s     本体と毛先",k/60.):x==393?"縁・裏の補完を追加":"単独動画の表示",x+18,y+24);
 g.drawImage(im,x+7,y+36,x+386,y+283,l,u,l+w,u+h,null);x+=393;
 }
 }}}
 g.dispose();ImageIO.write(pic,"png",new File(dir,"test.png"));
 }}
