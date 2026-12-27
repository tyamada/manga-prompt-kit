package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import java.awt.image.*;
import com.live2d.sdk.cubism.core.*;
public class Layers{
 static final int W=480,H=105;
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
  for(int k=0;k<p.length;k++)p[k]=k%2==0?240+xy[k]*2048*3*930/3718.:(2048-xy[k]*2048-3900)*3*930/3718.+2790-180;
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
     if((col>>16&255)>135&&(col>>16&255)>(col&255)){skin[at]=brow;below[at]=top[at];underBrow[at]=lastHair[at];}
     else ink[at]=brow;
    }
    lastHair[at]=hair?name:null;top[at]=brow>0?brow:hair?3:4;
   }
  }
 }
 public static void main(String[] args)throws Exception{
  Path dir=Path.of(args[0]);
  var plate=new BufferedImage(1460,728,1);var g=plate.createGraphics();
  g.setColor(new java.awt.Color(0x182942));g.fillRect(0,0,1460,728);
  g.setFont(new java.awt.Font("Meiryo",1,19));g.setColor(java.awt.Color.WHITE);
  g.drawString("参照原画",12,28);g.drawString("改訂27",498,28);g.drawString("改訂26 眉素材の肌色　緑＝肌などの上　赤＝髪の上",984,28);
  var samples=List.of(0,23,47,72);
  try(var gaps=new PrintWriter(dir.resolve("brow-gap.csv").toFile());var area=new PrintWriter(dir.resolve("skin.csv").toFile());var log=new PrintWriter(dir.resolve("brows.csv").toFile());var stack=new PrintWriter(dir.resolve("stack.csv").toFile())){
   gaps.println("frame,revision,rightInkGapPx");
   area.println("frame,time,id,offset,side,artSkinPercent,r26SkinPercent,r27SkinPercent");
   log.println("revision,frame,side,skinVisibleArea,overHairArea,skinHiddenArea,inkVisibleArea,hairUnderSkin");
   stack.println("revision,frame,id,drawOrder,opacity,multiplyR,screenR");
   int[][] refInk=new int[97][];
   for(int ver:new int[]{26,27}){
    var root=ver==26?dir.resolve("../v1-turn-r26"):dir;
    tex=ImageIO.read(root.resolve("viewer/atlas.png").toFile());
    var model=CubismMoc.instantiate(Files.readAllBytes(root.resolve("viewer/Nagi.moc3"))).instantiateModel();
    var ds=model.getDrawableViews().clone();
    for(int i=0;i<=96;i++){
     model.findParameterView("ParamBoneFrame").setValue(i+398);model.update();
     Arrays.sort(ds,Comparator.comparingInt(CubismDrawableView::getDrawOrder).thenComparingInt(CubismDrawableView::getIndex));
     for(int[] a:new int[][]{top,skin,ink,below})Arrays.fill(a,0);
     for(var d:ds){
      if(d.getId().matches("Brow(Ink)?_.*|Under_TurnTemple_L|Under_TurnCap|Face|Under_Profile|Ear_[LR]|Hair_.*|Under_ShortReverse_.*|Under_Edge_Hair_Bang.*|Under_TempleSkin_.*|Under_WispSleeve_.*"))
       stack.println(ver+","+i+","+d.getId()+","+d.getDrawOrder()+","+d.getOpacity()+","+d.getMultiplyColors()[0]+","+d.getScreenColors()[0]);
      paint(d);
     }
     boolean[] cols=new boolean[W];for(int k=0;k<ink.length;k++)if(ink[k]==2)cols[k%W]=true;
     int last=-1,gap=0;for(int j=0;j<W;j++)if(cols[j]){if(last>=0)gap=Math.max(gap,j-last-1);last=j;}
     gaps.println(i+","+ver+","+gap/3.);
     if(ver==26)refInk[i]=ink.clone();
     if(ver==27){
      var row=Files.readAllLines(dir.resolve("frames.csv")).get(i+1).split(",");
      var pics=new BufferedImage[]{ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+row[2]+"-plain.png").toFile()),ImageIO.read(new File("ZoomOldHair"+(398+i)+".png")),ImageIO.read(new File("ZoomHair"+(398+i)+".png"))};
      for(int b=1;b<=2;b++){
       int xmin=W,xmax=0,ymin=H,ymax=0;
       for(int k=0;k<ink.length;k++)if(refInk[i][k]==b){xmin=Math.min(xmin,k%W);xmax=Math.max(xmax,k%W);ymin=Math.min(ymin,k/W);ymax=Math.max(ymax,k/W);}
       if(xmin>xmax)throw new AssertionError(i);
       area.print(i+","+row[1]+","+row[2]+","+row[3]+","+(b==1?"left":"right"));
       for(var pic:pics){
        int n=0,m=0;
        for(int y=ymin-9;y<=ymax+9;y++)for(int x=xmin-9;x<=xmax+9;x++){
         int c=pic.getRGB(150+x,180+y),r=c>>16&255;
         if((c>>>24)>=128&&r>135&&r>(c&255)+8)n++;
         m++;
        }
        area.printf(Locale.ROOT,",%.3f",100.*n/m);
       }
       area.println();
      }
     }
     if(samples.contains(i)){
      var r=Files.readAllLines(dir.resolve("frames.csv")).get(i+1).split(",");
      var art=ImageIO.read(dir.resolve("../v1-turn-r13/hair-art/"+r[2]+"-plain.png").toFile());
      var frame=ImageIO.read(new File((ver==26?"ZoomOldHair":"ZoomHair")+(398+i)+".png"));
      int base=67+samples.indexOf(i)*166;
      g.setColor(java.awt.Color.WHITE);g.drawString(r[1]+" 秒    "+r[2],10,base-6);
      for(int k=0;k<3;k++){if(ver==26?k!=2:k==2)continue;
       int xx=5+k*486;
       g.setColor(new java.awt.Color(242,246,250));g.fillRect(xx,base,480,130);
       g.drawImage(k==0?art:frame,xx,base,xx+480,base+130,150,164,630,294,null);
      }
      for(int k=0;k<top.length;k++)if(ver==26&&skin[k]!=0&&top[k]==skin[k])plate.setRGB(977+k%W,base+16+k/W,below[k]==3?0xff4660:0x11bb95);
     }
     for(int b=1;b<3;b++){
      var overlap=new TreeSet<String>();int n=0,over=0,hidden=0,dark=0;
      for(int k=0;k<top.length;k++){
       if(skin[k]==b){if(top[k]==b){n++;if(below[k]==3){over++;overlap.add(underBrow[k]);}}else hidden++;}
       if(ink[k]==b&&top[k]==b)dark++;
      }
      log.printf(Locale.ROOT,"%d,%d,%s,%.2f,%.2f,%.2f,%.2f,%s%n",ver,i,b==1?"left":"right",n/9.,over/9.,hidden/9.,dark/9.,String.join("|",overlap));
     }
    }
   }
  }
  g.dispose();ImageIO.write(plate,"png",dir.resolve("brow-area.png").toFile());
 }
}
