package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import java.awt.image.*;
import com.live2d.sdk.cubism.core.*;
public class Locks{
 static final int W=480,H=240;
 static int[] top=new int[W*H],skin=top.clone(),ink=top.clone(),below=top.clone();
 static BufferedImage tex;static String[] lastHair=new String[W*H], underBrow=lastHair.clone();
 static void paint(CubismDrawableView d){
  String name=d.getId();
  if(d.getOpacity()<.5)return;
  name=name.replace("BrowInk_","Brow_");int brow=name.equals("Brow_R")?1:name.equals("Brow_L")?2:0;
  boolean hair=name.equals("Under_TurnCap")||name.contains("Hair_")||name.contains("ShortReverse")||name.contains("BangBridge");
  float[] xy=d.getVertexPositions(),uv=d.getVertexUvs();
  short[] ix=d.getIndices();
  double[] p=new double[xy.length];
  for(int k=0;k<p.length;k++)p[k]=k%2==0?240+xy[k]*2048*3*930/3718.:(2048-xy[k]*2048-3900)*3*930/3718.+2790-192;
  for(int k=0;k<ix.length;k+=3){
   int a=2*ix[k],b=2*ix[k+1],c=2*ix[k+2];
   double x=p[a],y=p[a+1],u=p[b]-x,v=p[b+1]-y,l=p[c]-x,m=p[c+1]-y,det=u*m-l*v;
   int i0=Math.max(0,(int)Math.min(x,Math.min(p[b],p[c]))),i1=Math.min(W,(int)Math.max(x,Math.max(p[b],p[c]))+1);
   int j0=Math.max(0,(int)Math.min(y,Math.min(p[b+1],p[c+1]))),j1=Math.min(H,(int)Math.max(y,Math.max(p[b+1],p[c+1]))+1);
   for(int j=j0;j<j1;j++)for(int i=i0;i<i1;i++){
    double r=i+.5-x,s=j+.5-y,t=(r*m-s*l)/det,z=(s*u-r*v)/det,w=1-t-z;
    if(t<0||z<0||w<0)continue;
    int tx=(int)((uv[a]*w+uv[b]*t+uv[c]*z)*2048),ty=(int)((1-uv[a+1]*w-uv[b+1]*t-uv[c+1]*z)*2048);
    int col=tex.getRGB(tx,ty);if((col>>>24)*d.getOpacity()<128)continue;
    int at=j*W+i;
    if(brow>0){
     if((col>>16&255)>135&&(col>>16&255)>(col&255)){skin[at]=brow;underBrow[at]=lastHair[at];}
     else ink[at]=brow;
    }
    if(name.startsWith("Ear_")||name.startsWith("Under_EarBowl_"))below[at]=1;lastHair[at]=name;top[at]=brow>0?brow:hair?3:4;
   }
  }
 }
 static boolean lock(String n){return n!=null&&(n.contains("Hair_Short")||n.contains("Hair_Temple")||n.contains("ShortReverse"));}
 static boolean dark(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){return (c>>>24)>120&&(c>>16&255)>146&&(c>>16&255)>(c&255)+8;}
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]);var frames=Files.readAllLines(dir.resolve("frames.csv"));var folder=Files.createDirectories(dir.resolve("locks"));
 double[][] edge=new double[97][2];
 for(String line:Files.readAllLines(dir.resolve("../v1-turn-r32/all.csv"))){
  var p=line.split(",",-1);if(!p[4].startsWith("short"))continue;
  edge[Integer.parseInt(p[0])][p[4].endsWith("L")?0:1]=Math.abs(Double.parseDouble(p[6].isEmpty()?p[13]:p[6]));
 }
 var models=new com.live2d.sdk.cubism.core.CubismModel[2];var textures=new BufferedImage[2];
 for(int j=0;j<2;j++){
 Path v=j==0?dir.resolve("../v1-turn-r32/viewer"):dir.resolve("viewer");
 models[j]=CubismMoc.instantiate(Files.readAllBytes(v.resolve("Nagi.moc3"))).instantiateModel();textures[j]=ImageIO.read(v.resolve("atlas.png").toFile());
 }
 try(var out=new PrintWriter(dir.resolve("locks.csv").toFile())){
 out.println("frame,time,offset,side,version,maskDiff,rootDiff,tipDiff,sharedPixels,rgbMAE,rootRgbMAE,earSkinDiff,earCovered,earVisible,splitRows");
 for(int i=0;i<97;i++){
 String[] f=frames.get(i+1).split(",");
 var art=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+f[2]+"-plain.png").toFile());
 var plate=new BufferedImage(1100,536,1);var g=plate.createGraphics();g.setColor(new java.awt.Color(228,239,250));g.fillRect(0,0,1100,536);g.setFont(new java.awt.Font("Meiryo",1,15));g.setColor(new java.awt.Color(26,51,82));
 for(int j=0;j<2;j++){
 var model=models[j];tex=textures[j];var ds=model.getDrawableViews().clone();model.findParameterView("ParamBoneFrame").setValue(i+398);model.update();
 Arrays.sort(ds,Comparator.comparingInt(CubismDrawableView::getDrawOrder).thenComparingInt(CubismDrawableView::getIndex));
 Arrays.fill(lastHair,null);Arrays.fill(below,0);for(var d:ds)paint(d);
 var live=ImageIO.read(new File((j==0?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
 for(int k=0;k<2;k++){
 int sg=k==0?-1:1,cen=(int)Math.round(3*edge[i][k]),dy=k*268;
 int ox=390+sg*(cen+18)-108;
 g.drawString(f[1]+" s "+(k==0?"左":"右")+"  原画 "+f[2],6,dy+21);
 g.drawImage(art,2,dy+26,218,dy+266,ox,192,ox+216,432,null);
 int dx=222+j*220;
 g.drawString("改訂"+(32+j),dx+6,dy+21);
 g.drawImage(live,dx,dy+26,dx+216,dy+266,ox,192,ox+216,432,null);
 dx+=440;g.drawString("改訂"+(32+j)+"　短い横髪・耳",dx+6,dy+21);
 int count=0,rgb=0,rootN=0,rootRgb=0,mask=0,tip=0,root=0,es=0,covered=0,visible=0,split=0;
 for(int y=0;y<H;y++){
 int runs=0;boolean in=false;
 for(int sx=0;sx<216;sx++){
 int x=ox+sx,Y=y+192,X=(x-390)*sg,rel=X-cen;
 int a=art.getRGB(x,Y),b=live.getRGB(x,Y),idx=y*W+x-150;
 boolean valid=x>=150&&x<630,shortHair=valid&&lock(lastHair[idx]),ear=valid&&below[idx]==1;
 boolean exposed=ear&&lastHair[idx]!=null&&(lastHair[idx].startsWith("Ear_")||lastHair[idx].startsWith("Under_EarBowl"));
 if(X>=0&&ear&&shortHair)covered++;if(X>=0&&exposed)visible++;
 plate.setRGB(dx+sx,dy+26+y,shortHair?(ear?0xd15ca7:0x14948a):exposed?0xffb145:((b>>>24)<120?0xe4effa:b));
 if(rel< -35||rel>=53||X<0||Y<219||Y>=417)continue;
 if(rel>=16&&Y>=276&&Y<360&&skin(a)!=skin(b))es++;
 if(dark(a)!=dark(b)){mask++;if(Y<276)root++;if(Y>=324)tip++;}
 if((shortHair||i==0||i==96)&&dark(a)&&dark(b)){
 int err=0;for(int z=0;z<24;z+=8)err+=Math.abs((a>>z&255)-(b>>z&255));
 rgb+=err;count++;if(Y<276){rootRgb+=err;rootN++;}
 }
 if(shortHair&&!in)runs++;in=shortHair;
 }
 if(Ytip(y)&&runs>=3)split++;
 }
 out.printf(Locale.ROOT,"%d,%s,%s,%s,%d,%.2f,%.2f,%.2f,%d,%s,%s,%.2f,%.2f,%.2f,%d%n",i,f[1],f[3],k==0?"L":"R",32+j,mask/9.,root/9.,tip/9.,count,mean(rgb,count),mean(rootRgb,rootN),es/9.,covered/9.,visible/9.,split);
 }
 }
 g.dispose();ImageIO.write(plate,"png",folder.resolve(i+".png").toFile());
 }
 }
 }
 static boolean Ytip(int y){return y>=132&&y<180;}
 static String mean(int n,int k){return k==0?"":String.format(Locale.ROOT,"%.3f",n/(3.*k));}
}
