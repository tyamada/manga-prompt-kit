package fresh;
import java.io.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.*;
import java.nio.file.*;
class Tips extends Baseline{
 static boolean strand(int c){int r=c>>16&255;return r<138&&(c&255)>r+3&&(c>>>24)>120;}
 static int flat(BufferedImage im,int x){
 int best=0;for(int y=297;y<=302;y++){
 int n=0;for(int a=x-14;a<x+28;a++){
 if(strand(im.getRGB(a,y))&&((im.getRGB(a,y+3)>>16)&255)>155)n++;else n=0;
 best=Math.max(best,n);}}
 return best;}
 static int tip(BufferedImage im,int x){
 int max=0;
 for(int a=x-14;a<x+18;a++)for(int y=271;y<311;y++){
 if(!strand(im.getRGB(a,y)))continue;
 int count=0;for(int i=0;i<19;i++)if(strand(im.getRGB(a,y-i))||strand(im.getRGB(a+i/3,y-i)))count++;
 if(count>=16&&((im.getRGB(a,y+4)>>16)&255)>155&&Math.abs(y-(x>366?296:294))<17)max=Math.max(y,max);
 }return max;}
 public static void main(String[] args)throws Exception{
 var d=Path.of(args[0]);var o=d.resolve("../v1-turn-r52-audit");var r=Files.readAllLines(d.resolve("overall.csv"));
 int[] xs=new int[193];for(var s:Files.readAllLines(o.resolve("track.csv")))if(s.startsWith("BangLong_C,")){var w=s.split(",");xs[Integer.parseInt(w[1])]=(int)Double.parseDouble(w[7]);}xs[0]=xs[192]=378;
 var sheet=new BufferedImage(4*320,5*197,1);var g=sheet.createGraphics();g.setFont(new Font("Dialog",1,14));int h=0;
 try(var log=new PrintWriter(o.resolve("central.csv").toFile())){
 log.println("half,ref,offset,anchorX,artY,liveY,artEndWidth,liveEndWidth");
 for(int k=0;k<=192;k++){
 var a=r.get(k+1).split(",");
 var ar=ImageIO.read(d.resolve("../v1-turn-r13/hair-art/"+a[1]+"-plain.png").toFile());var li=ImageIO.read(new File(file(k).replace("mid51","mid52")));
 log.println(k+","+a[1]+","+a[2]+","+xs[k]+","+tip(ar,xs[k])+","+tip(li,xs[k])+","+flat(ar,xs[k])+","+flat(li,xs[k]));
 if(!java.util.Set.of(24,26,28,30,40,46,64,66,140,144,158,160,182,184,186,188,1,34,128,192).contains(k))continue;
 int left=k==1?312:k==34?232:k==128?365:k>=182?312:k<=66?(k<=30?394:373):236,top=k==1||k==34||k==128||k>=182?167:241;
 int j=0;for(var im:new BufferedImage[]{ar,li}){
 int x=h%4*320+158*j++,y=h/4*197;
 g.setColor(Color.WHITE);g.drawString(j==1?String.format("Art %.3f",(k/2.+Double.parseDouble(a[2]))/30):String.format("Live2D %.3f",k/60.),x+5,y+16);
 g.drawImage(im,x,y+20,x+156,y+195,left,top,left+156,top+175,null);
 g.setColor(Color.YELLOW);for(int u=200;u<420;u+=50)if(u>=top&&u<top+175){g.drawLine(x,y+20+u-top,x+7,y+20+u-top);g.drawString(""+u,x+8,y+24+u-top);}
 }h++;
 }}
 g.dispose();ImageIO.write(sheet,"png",o.resolve("tips.png").toFile());
 }}
