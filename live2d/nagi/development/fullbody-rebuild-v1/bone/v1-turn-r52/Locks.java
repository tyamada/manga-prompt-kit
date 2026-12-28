package fresh;
import java.util.*;
import java.nio.file.*;
import java.awt.image.*;
import java.io.*;
import javax.imageio.*;
import static java.lang.Math.*;
class Locks extends Baseline {
 static double lum(int v){return .2126*(v>>16&255)+.7152*(v>>8&255)+.0722*(v&255);}
 static int[] vertical(int[] pix){
 var a=new int[pix.length];for(int j=W;j<a.length-W;j++){
 int l=pix[j-W],r=pix[j+W];if(!hair(l)&&!hair(r))continue;
 int g=((r>>>8)&255)-((l>>>8)&255);
 if(hair(l)!=hair(r))a[j]=hair(l)?2:-2;else if(abs(g)>=21)a[j]=g>0?1:-1;}
 return a;}
 static double[] extra(BitSet mask,int[] a,int[] b,int[] v,int[] w){
 double n=0,u=0,err=0,den=0,diff=0,rows=0,area=0,sx=0;
 int prev=-1;
 for(int j=mask.nextSetBit(0);j>=0;j=mask.nextSetBit(j+1)){
 if(j/W!=prev){rows++;prev=j/W;}area++;sx+=j%W;
 if(hair(a[j])||hair(b[j]))den++;if(hair(a[j])!=hair(b[j]))diff++;
 if(j<14*W||j>=(H-14)*W||w[j]==0)continue;
 n++;int d=0;while(d<=12&&v[j-d*W]!=w[j]&&v[j+d*W]!=w[j])d++;if(d>12)u++;err+=d;
 }
 return new double[]{n,u,n==0?-1:err/n,den==0?-1:diff/den,rows==0?-1:area/rows,area==0?-1:sx/area};}
 public static void main(String[]args)throws Exception{
 Path dir=Path.of(args[0]);var m=Probe.load(dir);Motion.load(dir);
 tex=ImageIO.read(dir.resolve("viewer/atlas.png").toFile()).getRGB(0,0,W0,W0,null,0,W0);
 var groups=new LinkedHashMap<String,List<com.live2d.sdk.cubism.core.CubismDrawableView>>();var refs=Files.readAllLines(dir.resolve("frames.csv"));
 for(var line:Files.readAllLines(dir.resolve("rig.csv")).subList(1,213)){var f=line.split(",");groups.computeIfAbsent(f[2],z->new ArrayList<>()).add(m.findDrawableView(f[0]));}
 var prior=new HashMap<String,double[]>();
 var brightness=new HashMap<String,double[]>();try(var light=new PrintWriter(dir.resolve("brightness.csv").toFile());var out=new PrintWriter(dir.resolve("locks.csv").toFile());var log=new PrintWriter(dir.resolve("overall.csv").toFile())){
 light.println("half,ref,offset,lock,pixels,lumaRef,luma51,luma52,changeRef,change51,change52");log.println("half,ref,offset,areaArt,area51,area52,xor51,xor52,hairStepArt,hairStep51,hairStep52,changedHair,opaqueToClear");
 out.println("half,seconds,ref,offset,lock,area,samples,unmatched,edgeError,shift,pairs,width,artWidth,x,vertical,missY,errorY,shapeDiff,projectedWidth,center,step,widthStep,edgeStep,widthErrorStep");
 int[] last=null,lastOld=null,lastRef=null;BitSet bits=new BitSet();
 for(int k=0;k<=192;k++){
 int id=0;for(int z=1;z<=96;z++)if(refs.get(z+1).endsWith(",0")&&abs(2*z-k)<abs(2*id-k))id=z;
 String ref=refs.get(id+1).split(",")[2];
 var ar=read(dir.resolve("../v1-turn-r13/hair-art/"+ref+"-plain.png").toFile());var li=read(new File(file(k).replace("mid51","mid52")));var old=read(new File(System.getProperty("prior"),file(k)));
 var art=edges(ar);var live=edges(li);var av=vertical(ar);var lv=vertical(li);
 int[] cnt=new int[10];for(int j=0;j<ar.length;j++){
 boolean a=hair(ar[j]),b=hair(old[j]),c=hair(li[j]);if(a)cnt[0]++;if(b)cnt[1]++;if(c)cnt[2]++;if(a!=b)cnt[3]++;if(a!=c)cnt[4]++;
 if(k>0){if(a!=hair(lastRef[j]))cnt[5]++;if(b!=hair(lastOld[j]))cnt[6]++;if(c!=hair(last[j]))cnt[7]++;}
 if(b!=c)cnt[8]++;if((old[j]>>>24)>240&&(li[j]>>>24)<30)cnt[9]++;}
 log.print(k+","+ref+","+(id-k*.5));for(int z:cnt)log.print(","+z);log.println();last=li;lastOld=old;lastRef=ar;
 Motion.apply(398+k*.5f,(key,val)->m.findParameterView(key).setValue(val));m.findParameterView("ParamBoneFrame").setValue(398+k*.5f);m.update();
 for(var e:groups.entrySet()){
 bits.clear();for(var v:e.getValue())mask(v,bits);
 double[] values=new double[3];int np=0;
for(int j=bits.nextSetBit(0);j>=0;j=bits.nextSetBit(j+1)){
 if(!hair(ar[j])||!hair(old[j])||!hair(li[j]))continue;
 values[0]+=lum(ar[j]);values[1]+=lum(old[j]);values[2]+=lum(li[j]);np++;
}
light.print(k+","+ref+","+(id-k*.5)+","+e.getKey()+","+np);
double[] past=brightness.get(e.getKey());
for(int h=0;h<3;h++){values[h]/=np;light.print(","+(np==0?"":values[h]));}
for(int h=0;h<3;h++)light.print(","+(np==0||past==null||Double.isNaN(past[h])?"":values[h]-past[h]));
brightness.put(e.getKey(),values);light.println();var a=stats(bits,art,live);var b=extra(bits,ar,li,av,lv);
 var vec=new double[]{b[5],b[4],a[3],a[6]<0?Double.NaN:a[6]-a[7]};var prev=prior.put(e.getKey(),vec);
 out.print(k+","+k/60.+","+ref+","+(id-k*.5)+","+e.getKey());
 for(double z:a)out.print(","+z);for(double z:b)out.print(","+z);
 for(int i=0;i<4;i++)out.print(","+(prev==null||!Double.isFinite(vec[i]+prev[i])||i<3&&min(prev[i],vec[i])<0?"":vec[i]-prev[i]));out.println();
 }
 if(k%30==0)out.flush();
 }}}
}
