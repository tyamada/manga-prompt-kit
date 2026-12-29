package fresh;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import java.io.*;
import java.nio.file.*;
import static java.lang.Math.*;
class Review extends Audit{
 static File folder;
 static BufferedImage frame(int rev,int k)throws Exception{
 return ImageIO.read(new File(rev==49?System.getProperty("prior"):".",k%2==0?"ZoomHair"+(398+k/2)+".png":"mid"+rev+"_"+(k/2)+".png"));}
 static double x(BufferedImage im,int k){
 int a=484-min(k-160,6)*4-max(k-166,0)*2;int n=0,sum=0;
 for(int y=222;y<242;y++)for(int j=a-10;j<=a+10;j++)if(hair(im.getRGB(j,y))&&!hair(im.getRGB(j-1,y))){sum+=j;n++;break;}
 if(n!=20)throw new AssertionError(n);return sum/20.;}
 public static void main(String[]args)throws Exception{
 folder=new File(args[0]);var rows=Files.readAllLines(folder.toPath().resolve("frames.csv"));
 var sheet=new BufferedImage(1160,1030,1);var g=sheet.createGraphics();g.setColor(new Color(0x152538));g.fillRect(0,0,1160,1030);
 g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,20));
 int i=0;
 for(int[] c:new int[][]{{88,284,0},{150,137,205},{144,475,450},{166,356,180}}){
 int k=c[0],x=c[1],y=c[2],h=254*i;
 var r=rows.get(1+k/2).split(",");var art=ImageIO.read(new File(folder,"../v1-turn-r13/hair-art/"+r[2]+"-plain.png"));
 String label=new String[]{"頭頂・分け目","こめかみ・耳","後ろ髪下部","画面右の前髪"}[i++];
 var p=new BufferedImage[]{art,frame(49,k),frame(50,k)};
 for(int j=0;j<3;j++){
 int l=10+384*j;g.setColor(Color.WHITE);g.drawString(new String[]{label+"   "+r[1]+" 秒   原画","改訂49","改訂50"}[j],l+6,h+29);
 g.setColor(new Color(0xdee6ee));g.fillRect(l,h+39,374,210);
 g.drawImage(p[j],l,h+39,l+374,h+249,x,y,x+187,y+105,null);
 }}
 g.dispose();ImageIO.write(sheet,"png",new File(folder,"review.png"));
 try(var out=new PrintWriter(new File(folder,"visible.csv"))){
 out.println("half,sec,x49,x50,step49,step50,acc49,acc50");
 double a=0,b=0,u=0,v=0;
 for(int k=160;k<=172;k++){
 double l=x(frame(49,k),k),m=x(frame(50,k),k);
 out.println(k+","+k/60.+","+l+","+m+","+(k>160?l-a:"")+","+(k>160?m-b:"")+","+(k>161?l-a-u:"")+","+(k>161?m-b-v:""));
 u=l-a;v=m-b;a=l;b=m;}
 }}
}
