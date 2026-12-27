import javax.imageio.ImageIO;
import java.io.*;
class Roots{
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter("roots.csv")){
 out.println("frame,side,v30_gap,v31_gap,v30_emptyRows,v31_emptyRows");
 for(int i=0;i<=96;i+=3){
 String f=String.format("f%03d.png",i);
 int[][] gap={{780,780},{780,780}},voids=new int[2][2];
 for(int v=0;v<2;v++){
 String p=v==0?"../turn-hair-imagegen-v30/":"";
 var bare=ImageIO.read(new File(p+"bare/"+f));var layer=ImageIO.read(new File(p+"layers/long/"+f));
 for(int s=0;s<2;s++)for(int y=295;y<575;y++){
 int x0=s*779,dx=1-2*s,x=x0;
 while(x>=0&&x<780&&(bare.getRGB(x,y)>>8&255)>=224)x+=dx;
 int width=0;
 for(int u=x0;u!=x0+dx*390;u+=dx)if((layer.getRGB(u,y)>>>24)>127){
 width++;if(y<375)gap[s][v]=Math.min(gap[s][v],Math.max(0,dx*(x-u)-1));}
 if(y>=360&&width<3)voids[s][v]++;
 }}
 for(int s=0;s<2;s++)out.printf("%d,%s,%d,%d,%d,%d%n",i,s==0?"L":"R",gap[s][0],gap[s][1],voids[s][0],voids[s][1]);
 }}}
}
