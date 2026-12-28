package fresh;
import com.live2d.sdk.cubism.core.*;
import java.util.*;
import java.nio.file.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Baseline extends Audit{
 static int[] tex;static int W0=4096;
 static void mask(CubismDrawableView d,BitSet mask){
 if(d.getOpacity()<.01)return;
 var p=d.getVertexPositions();var uv=d.getVertexUvs();var idx=d.getIndices();
 for(int i=0;i<idx.length;i+=3){
 int a=2*idx[i],b=2*idx[i+1],c=2*idx[i+2];
 double X=390+p[a]*1536,Y=1399-p[a+1]*1536;
 double u=(p[b]-p[a])*1536,v=(p[a+1]-p[b+1])*1536,s=(p[c]-p[a])*1536,t=(p[a+1]-p[c+1])*1536,det=u*t-v*s;
 int x1=min(W-2,(int)(X+max(0,max(u,s)))),y1=min(H-2,(int)(Y+max(0,max(v,t))));
 for(int y=max(1,(int)(Y+min(0,min(v,t))));y<=y1;y++)
 for(int x=max(1,(int)(X+min(0,min(u,s))));x<=x1;x++){
 double q=((x+.5-X)*t-(y+.5-Y)*s)/det,r=(u*(y+.5-Y)-v*(x+.5-X))/det;
 if(q<0||r<0||q+r>1)continue;
 int xx=(int)(W0*(uv[a]+q*(uv[b]-uv[a])+r*(uv[c]-uv[a]))),yy=(int)(W0*(uv[a+1]+q*(uv[b+1]-uv[a+1])+r*(uv[c+1]-uv[a+1])));
 int color=tex[(4095-yy)*W0+xx];if((color>>>24)>80&&(!d.getId().startsWith("Fringe")||hair(color)))mask.set(y*W+x);
 }}}
 static int[] read(File f)throws Exception{return ImageIO.read(f).getRGB(0,0,W,H,null,0,W);}
 static int[] edges(int[] pix){
 var a=new int[pix.length];for(int j=W+1;j<a.length-W-1;j++){
 int l=pix[j-1],r=pix[j+1];if(!hair(l)&&!hair(r))continue;
 int g=((r>>>8)&255)-((l>>>8)&255);
 if(hair(l)!=hair(r))a[j]=hair(l)?2:-2;else if(abs(g)>=21)a[j]=g>0?1:-1;}return a;}
 static int match(int[] e,int j,int type){
 for(int i=0;i<=12;i++){if(e[j+i]==type)return i;if(e[j-i]==type)return -i;}return 99;}
 static String file(int k){return k%2==0?"ZoomHair"+(398+k/2)+".png":"mid48_"+k/2+".png";}
 static double[] stats(BitSet mask,int[] art,int[] live){
 double n=0,err=0,dx=0,pairs=0,width=0,refwidth=0,missing=0,cx=0;
 int prev=-1,L=0,R=0;
 for(int j=mask.nextSetBit(0);j>=0;j=mask.nextSetBit(j+1)){
 if(j%W<15||j%W>=W-15)continue;
 int q=live[j]!=0?j:live[j-1]!=0?j-1:live[j+1]!=0?j+1:-1;
 if(q<0||prev>=0&&q-prev<=2)continue;
 int z=match(art,q,live[q]);n++;cx+=q%W;err+=min(13,abs(z));
 if(z==99){missing++;prev=q;R=-1;continue;}dx+=z;
 if(R>=0&&prev>=0&&prev/W==q/W&&R<q+z&&mask.get((prev+q)/2)&&live[prev]*live[q]<0){
 pairs++;width+=q-L;refwidth+=q+z-R;}
 prev=q;L=q;R=q+z;
 }
 return new double[]{mask.cardinality(),n,missing,n==0?-1:err/n,n==missing?0:dx/(n-missing),pairs,pairs==0?-1:width/pairs,pairs==0?-1:refwidth/pairs,n==0?-1:cx/n};}
 public static void main(String[]args)throws Exception{
 Path dir=Path.of(args[0]);var m=Probe.load(dir);
 tex=ImageIO.read(dir.resolve("viewer/atlas.png").toFile()).getRGB(0,0,W0,W0,null,0,W0);
 var groups=new LinkedHashMap<String,List<CubismDrawableView>>();var refs=Files.readAllLines(dir.resolve("frames.csv"));
 for(var line:Files.readAllLines(dir.resolve("rig.csv")).subList(1,213)){var f=line.split(",");groups.computeIfAbsent(f[2],z->new ArrayList<>()).add(m.findDrawableView(f[0]));}
 var prior=new HashMap<String,double[]>();
 try(var out=new PrintWriter(dir.resolve("baseline.csv").toFile())){
 out.println("half,seconds,ref,offset,lock,area,samples,unmatched,edgeError,shift,pairs,width,artWidth,x,step,widthStep");
 BitSet bits=new BitSet();
 for(int k=0;k<=192;k++){
 int id=0;for(int z=1;z<=96;z++)if(refs.get(z+1).endsWith(",0")&&abs(2*z-k)<abs(2*id-k))id=z;
 String ref=refs.get(id+1).split(",")[2];
 var art=edges(read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile()));var live=edges(read(new File(file(k))));
 m.findParameterView("ParamBoneFrame").setValue(398+k*.5f);m.update();
 for(var e:groups.entrySet()){
 bits.clear();for(var v:e.getValue())mask(v,bits);
 var a=stats(bits,art,live);var prev=prior.put(e.getKey(),a);
 out.print(k+","+k/60.+","+ref+","+(id-k*.5)+","+e.getKey());
 for(double z:a)out.print(","+z);
 for(int i:new int[]{8,6})out.print(","+(prev==null||prev[i]<0||a[i]<0?"":a[i]-prev[i]));out.println();
 }
 if(k%30==0)out.flush();
 }}}
}
