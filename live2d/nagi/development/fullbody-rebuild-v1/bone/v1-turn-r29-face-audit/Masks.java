package fresh;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.*;
import java.awt.image.*;
import com.live2d.sdk.cubism.core.*;
public class Masks{
 static final int W=570,H=600;
 static int[] top=new int[W*H],skin=top.clone(),ink=top.clone(),below=top.clone();
 static BufferedImage tex;static String[] lastHair=new String[W*H], underBrow=lastHair.clone();
 static void paint(CubismDrawableView d){
  String name=d.getId();
  boolean base=!name.startsWith("Under_");
  double opacity=d.getOpacity();if(opacity<.5)return;
  boolean hair=name.matches("(RestHair_|Hair_|Under_Edge_Hair_|Under_(Back|SideBack|TempleBang|ShortReverse|BangBridge|LongBehindEar|SideSleeve|WispSleeve|TurnCap|EarHairline)).*");
  int owner=names.indexOf(name)+1;  float[] xy=d.getVertexPositions(),uv=d.getVertexUvs();
  short[] ix=d.getIndices();
  double[] p=new double[xy.length];
  for(int k=0;k<p.length;k++)p[k]=k%2==0?285+xy[k]*2048*3*930/3718.:(2048-xy[k]*2048-3900)*3*930/3718.+2790;
  for(int k=0;k<ix.length;k+=3){
   int a=2*ix[k],b=2*ix[k+1],c=2*ix[k+2];
   double x=p[a],y=p[a+1],u=p[b]-x,v=p[b+1]-y,l=p[c]-x,m=p[c+1]-y,det=u*m-l*v;
   int i0=Math.max(0,(int)Math.min(x,Math.min(p[b],p[c]))),i1=Math.min(W,(int)Math.max(x,Math.max(p[b],p[c]))+1);
   int j0=Math.max(0,(int)Math.min(y,Math.min(p[b+1],p[c+1]))),j1=Math.min(H,(int)Math.max(y,Math.max(p[b+1],p[c+1]))+1);
   for(int j=j0;j<j1;j++)for(int i=i0;i<i1;i++){
    double r=i+.5-x,s=j+.5-y,t=(r*m-s*l)/det,z=(s*u-r*v)/det,w=1-t-z;
    if(t<0||z<0||w<0)continue;
    int tx=(int)((uv[a]*w+uv[b]*t+uv[c]*z)*2048),ty=(int)((1-uv[a+1]*w-uv[b+1]*t-uv[c+1]*z)*2048);
    int col=tex.getRGB(tx,ty);if((col>>>24)*opacity<128)continue;
    int at=j*W+i;    skin[at]=hair?1:0;if(!hair)top[at]=owner;
   }
  }
 }
 static List<String> names=new ArrayList<>();
 static int R(int c){return c>>16&255;}static int G(int c){return c>>8&255;}static int B(int c){return c&255;}
 static boolean flesh(int c){return c>>>24>=128&&R(c)>150&&G(c)>85&&R(c)-B(c)>17&&R(c)-G(c)>10;}
 static boolean dark(int c){return c>>>24>=128&&R(c)<115&&G(c)<116&&B(c)<160;}
 static String div(double a,int n){return n>0?String.format(Locale.ROOT,"%.2f",a/n):"";}
 static int diff(int a,int b){return Math.abs(R(a)-R(b))+Math.abs(G(a)-G(b))+Math.abs(B(a)-B(b));}
  static boolean edge(int[] im,int i){
  int v=im[i];return diff(v,im[i-1])>=72||diff(v,im[i+1])>=72||diff(v,im[i-W])>=72||diff(v,im[i+W])>=72;
 }
 static int[] rgb(BufferedImage im){return im.getRGB(0,0,W,H,null,0,W);}
 public static void main(String[] args)throws Exception{
 Path dir=Path.of(args[0]),root=dir.resolve("../v1-turn-r29");
 for(String row:Files.readAllLines(root.resolve("meshes.csv"))){
 String name=row.split(",")[0];
 if(name.matches("Face|Under_Face|Under_Profile|Under_TurnTemple_L|Under_TempleSkin_.|Ear_.|Under_EarBowl_.|Chin|JawLine|Neck|ChinShadow|Under_Neck|BrowInk_.|Brow_.|Under_Brow_.|Nose|Lip.*|Swap_(ClosedLid_.|Teeth|LipOpen|MouthInside|Tongue)|LidFold_.|(Under_)?(Iris|Sclera)_.|Glint_.|Lash.*"))names.add(name);
 }
 Files.write(dir.resolve("parts.txt"),names);
 tex=ImageIO.read(root.resolve("viewer/atlas.png").toFile());
 var model=CubismMoc.instantiate(Files.readAllBytes(root.resolve("viewer/Nagi.moc3"))).instantiateModel();
 var ds=model.getDrawableViews().clone();
 try(var out=new PrintWriter(dir.resolve("measure.csv").toFile());var js=new PrintWriter(dir.resolve("mask.js").toFile());var holes=new PrintWriter(dir.resolve("hidden.csv").toFile())){
 out.println("frame,seconds,art,part,visible,covered,commonSkin,dR,dG,dB,skinMAE,allMAE,nearMAE,darkPctDiff,hiddenSkin,hiddenDark,edgeCount,edgePx,flatN,flatR,flatG,flatB");
 holes.println("frame,region,artSkin,coveredArtSkin,underHairTransparent,exposedTransparent");
 js.println("const mask={");
 for(String row:Files.readAllLines(root.resolve("frames.csv"))){
 if(!row.endsWith(",0"))continue;String[] f=row.split(",");int t=Integer.parseInt(f[0]),i=t-398;
 var art=ImageIO.read(new File("art"+t+".png")).getSubimage(195,0,W,H);
 var live=ImageIO.read(new File("ZoomHair"+t+".png")).getSubimage(195,0,W,H);
 var bare=ImageIO.read(new File("Bare"+t+".png"));
 var board=new BufferedImage(3*W,H,1);var g=board.createGraphics();
 g.setColor(new java.awt.Color(240,245,250));g.fillRect(0,0,3*W,H);
 for(int x=0;x<W;x+=12)for(int y=0;y<H;y+=12)if((x+y)%24==0){g.setColor(new java.awt.Color(205,217,231));g.fillRect(W*2+x,y,12,12);}
 g.drawImage(art,0,0,null);g.drawImage(live,W,0,null);g.drawImage(bare,2*W,0,null);g.dispose();
 ImageIO.write(board,"png",dir.resolve("views/"+i+".png").toFile());
 int[] a=rgb(art),m=rgb(live),b=rgb(bare);
 model.findParameterView("ParamBoneFrame").setValue(t);model.update();
 Arrays.sort(ds,Comparator.comparingInt(CubismDrawableView::getDrawOrder).thenComparingInt(CubismDrawableView::getIndex));
 Arrays.fill(top,0);Arrays.fill(skin,0);for(var d:ds)paint(d);
 int[][] hist=new int[names.size()+1][18],gap=new int[4][4];
 js.print(i+":[");
 for(int p=0;p<W*H;p++){
 int x=p%W,y=p/W,u=a[p],v=m[p],w=b[p],k=top[p];
 boolean hidden=skin[p]==1;
 int region=y>=420&&y<500&&Math.abs(x-285)<65?3:y>=165&&y<375&&x>95&&x<475?(x<215?0:x>=355?2:1):-1;
 if(region>=0){
 var h=gap[region];
 if(flesh(u)){h[0]++;if(hidden)h[1]++;if((v>>>24)<128)h[3]++;}
 if(hidden&&(w>>>24)<128)h[2]++;
 }
 if(k==0)continue;
 if(x==0||top[p-1]!=k||skin[p-1]!=skin[p]){
 int q=p;while(q+1<W*H&&(q+1)%W!=0&&top[q+1]==k&&skin[q+1]==skin[p])q++;
 js.print(p+","+(q-p+1)+","+(k+(hidden?128:0))+",");
 }
 var z=hist[k];
 if(hidden){z[1]++;if(flesh(w))z[10]++;if(dark(w))z[11]++;continue;}
 z[0]++;if(flesh(u)&&flesh(v)){z[2]++;z[3]+=R(v)-R(u);z[4]+=G(v)-G(u);z[5]+=B(v)-B(u);z[6]+=diff(u,v);}
  if(y>=36&&x>=36&&y<H-36&&x<W-36){
  if(edge(m,p)){
   int best=1296;
   for(int dy=-35;dy<=35;dy++)for(int dx=-35;dx<=35;dx++){
    if(dx*dx+dy*dy>=best)continue;
    if(edge(a,p+W*dy+dx))best=dx*dx+dy*dy;
   }
   z[12]++;z[13]+=Math.round(Math.sqrt(best)*100);
  }
  boolean flat=flesh(u)&&flesh(v);
  for(int j:new int[]{-4,4,-4*W,4*W})if(diff(m[p+j],v)>20||diff(a[p+j],u)>20)flat=false;
  if(flat){z[14]++;z[15]+=R(v)-R(u);z[16]+=G(v)-G(u);z[17]+=B(v)-B(u);}
 }
 int err=diff(u,v);z[7]+=err;z[9]+=(dark(v)?1:0)-(dark(u)?1:0);
 for(int dy=-6;dy<=6;dy+=2)for(int dx=-6;dx<=6;dx+=2)if(dx*dx+dy*dy<=36&&x+dx>=0&&x+dx<W&&y+dy>=0&&y+dy<H)err=Math.min(err,diff(a[p+dy*W+dx],v));z[8]+=err;
 }
 js.println("],");
 for(int j=1;j<hist.length;j++){
 int[] z=hist[j];int n=z[0],c=z[2];
 out.println(i+","+f[1]+","+f[2]+","+names.get(j-1)+","+n+","+z[1]+","+c+","+div(z[3],c)+","+div(z[4],c)+","+div(z[5],c)+","+div(z[6]/3.,c)+","+div(z[7]/3.,n)+","+div(z[8]/3.,n)+","+div(z[9]*100.,n)+","+z[10]+","+z[11]+","+z[12]+","+div(z[13]/300.,z[12])+","+z[14]+","+div(z[15],z[14])+","+div(z[16],z[14])+","+div(z[17],z[14]));
 }
 for(int j=0;j<4;j++){int[] z=gap[j];holes.println(i+","+new String[]{"left","center","right","neck"}[j]+","+z[0]+","+z[1]+","+z[2]+","+z[3]);}
 }
 js.println("}");
 }
 }
}
