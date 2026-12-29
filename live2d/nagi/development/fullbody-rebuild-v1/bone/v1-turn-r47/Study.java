package fresh;
import java.awt.*;import java.awt.image.*;import javax.imageio.*;import java.io.*;import java.nio.file.*;import static java.lang.Math.*;
class Study extends Check46{
 static BufferedImage read(File f)throws Exception{return ImageIO.read(f);}
 static BufferedImage frame(int rev,int k)throws Exception{
 return read(k%2==0?new File(rev==46?System.getProperty("prior"):".","ZoomHair"+(398+k/2)+".png"):new File("mid"+rev+"_"+(k/2)+".png"));}
 static int line(BufferedImage a,int x){
 double best=65;int at=0;
 for(int y=399;y<=450;y++){
 int c=a.getRGB(x,y-6);if(!light(c)||!flesh(a.getRGB(x,y+6)))continue;
 double v=l(c)-l(a.getRGB(x,y));if(v>best){best=v;at=y;}
 }return at;}
 static double dip(BufferedImage a,int x,int y){double v=255;for(int i=-1;i<=1;i++)v=min(v,l(a.getRGB(x,y+i)));return v;}
 static int top(BufferedImage a){for(int y=0;y<200;y++)for(int x=0;x<W;x++)if((a.getRGB(x,y)>>>24)>120)return y;return -1;}
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var rows=Files.readAllLines(dir.resolve("frames.csv"));var folder=dir.resolve("panels");Files.createDirectories(folder);
 try(var out=new PrintWriter(dir.resolve("study.csv").toFile());var out2=new PrintWriter(dir.resolve("jaw.csv").toFile())){
 out.println("half,time,ref,offsetFrames,rev,top,bangsDiff,leftDiff,rightDiff,skinXor,bangsChange,leftChange,rightChange,skinChange,holes");
 out2.println("from,rev,common,within4,medianDy,doubleCandidates,oldSitesDouble,midContrast");
 BufferedImage[][] buf=new BufferedImage[3][2];
 for(int k=0;k<=192;k++){

 int id=0;for(int z=0;z<=96;z++)if(rows.get(z+1).endsWith(",0")&&abs(2*z-k)<abs(2*id-k))id=z;
 String ref=rows.get(id+1).split(",")[2];
 var art=read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile());
 var panel=new BufferedImage(1230,460,1);var g=panel.createGraphics();
 g.setColor(new Color(0xe6edf5));g.fillRect(0,0,1230,460);g.setColor(new Color(0x102437));g.fillRect(0,0,1230,44);g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",1,18));
 g.drawString("原画 "+ref+"   "+String.format("%.3f s",id/30.),15,29);
 g.drawString("改訂46     "+String.format("%.3f s",k/60.),430,29);g.drawString("改訂47     "+String.format("%.3f s",k/60.),840,29);
 g.drawImage(art.getSubimage(187,55,406,410),2,47,null);
 for(int z=0;z<2;z++){
 int rev=z+46;var im=frame(rev,k);buf[k%3][z]=im;var prev=buf[(k+2)%3][z];
 g.drawImage(im.getSubimage(187,55,406,410),412+410*z,47,null);
 out.print(k+","+k/60.+","+ref+","+(id-k*.5)+","+rev+","+top(im));
 for(var b:new BufferedImage[]{art,prev}){
 int[] n=new int[4];
 if(b!=null)for(int y=146;y<462;y++)for(int x=228;x<552;x++){
 int p=im.getRGB(x,y),q=b.getRGB(x,y);
 if(flesh(p)!=flesh(q))n[3]++;
 if(!(flesh(p)&&hair(q)||flesh(q)&&hair(p)))continue;
 if(y>=155&&y<272&&abs(x-390)<90)n[0]++;
 if(y>=237&&y<376&&abs(x-390)>=90)n[x<390?1:2]++;}
 for(int v:n)out.print(","+v);}
 int holes=0;if(z==1)for(int y=147;y<461;y++)for(int x=228;x<552;x++)if((im.getRGB(x,y)>>>24)<100&&(buf[k%3][0].getRGB(x,y)>>>24)>200)holes++;
 out.println(","+holes);
 if(k>0&&k%2==0){
 var p=buf[(k+1)%3][z];var ds=new java.util.ArrayList<Integer>();int near=0,both=0,old=0;double sum=0;
 for(int x=242;x<538;x++){
 int u=line(p,x),v=line(im,x);
 if(u*v!=0){
 ds.add(v-u);if(abs(u-v)<=4)near++;
 else if(l(prev.getRGB(x,(u+v)/2))-max(dip(prev,x,u),dip(prev,x,v))>18)both++;
 sum+=contrast(prev,x,(u+v+1)/2);}
 u=line(buf[(k+1)%3][0],x);v=line(buf[k%3][0],x);
 if(u*v!=0&&abs(u-v)>4&&l(prev.getRGB(x,(u+v)/2))-max(dip(prev,x,u),dip(prev,x,v))>18)old++;
 }
 ds.sort(null);out2.println((k/2-1)+","+rev+","+ds.size()+","+near+","+(ds.isEmpty()?"":ds.get(ds.size()/2))+","+both+","+old+","+sum/max(1,ds.size()));}
 }
 g.dispose();ImageIO.write(panel,"png",folder.resolve(k+".png").toFile());
 }}
 }
}
