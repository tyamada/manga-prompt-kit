import java.nio.file.*;
import java.util.*;
import java.io.*;
import static java.lang.Math.*;
import com.live2d.sdk.cubism.core.*;
class Pieces extends Audit {
 public static void main(String[] args)throws Exception{
 cache=Path.of(args[0]);setup();
 var obj=fresh.Neutral.load(prior);
 var meshes=new ArrayList<CubismDrawableView>();
 for(var m:obj.getDrawableViews())if(m.getId().matches("(Tip_)?Hair_(BackInner|BackCore|SideBack|SideBackLow|BackWisp|BackWispLow|LongRoot|LongSide|LongFork)_[RL]|Inner60_R62_Long_[RL]"))meshes.add(m);
 if(meshes.size()!=38)throw new Error();

 var atlas=new int[4][];var refs=new int[8][];
 for(int d=0;d<8;d++)refs[d]=mask(load(art.resolve("layers/back/"+dirs[d]+".png")),load(art.resolve("layers/side/"+dirs[d]+".png")),2);
 try(var f=file("pieces","view,mesh,section,sourceSamples,x,y,zCm,widthPx,layerHit,otherHairHit,coveredByOtherGroup")){
 for(int d=0;d<8;d++){
 double c=cos(d*PI/4),s=sin(d*PI/4);render(45*d,0,-1,0);
 for(var m:meshes){
 String id=m.getId();boolean isLong=id.contains("Long");int t=m.getTextureIndex();
 if(atlas[t]==null)atlas[t]=load(prior.resolve("viewer/"+new String[]{"atlas","detail","face","inner"}[t]+".png"));
 float[] uv=m.getVertexUvs();short[] ix=m.getIndices();double ul=1,ur=0,vt=1,vb=0;
 for(int i=0;i<uv.length;i+=2){ul=min(ul,uv[i]);ur=max(ur,uv[i]);vt=min(vt,1-uv[i+1]);vb=max(vb,1-uv[i+1]);}
 var xy=m.getVertexPositions();
int left=(int)round(ul*4096),right=(int)round(ur*4096),top=(int)round(vt*4096),bot=(int)round(vb*4096);
int stride=right-left;double[] Xs=new double[stride*(bot-top)],Ys=Xs.clone();
for(int a=0;a<ix.length;a+=3){
 int p=2*(ix[a]&65535),q=2*(ix[a+1]&65535),r=2*(ix[a+2]&65535);
 double U=4096*uv[p],V=4096*(1-uv[p+1]),A=4096*uv[q]-U,B=4096*(1-uv[q+1])-V,C=4096*uv[r]-U,D=4096*(1-uv[r+1])-V,det=A*D-B*C;
 if(abs(det)<1e-7)continue;
 for(int y=max(top,(int)(V+min(0,min(B,D))));y<min(bot,ceil(V+max(0,max(B,D))));y++)
 for(int x=max(left,(int)(U+min(0,min(A,C))));x<min(right,ceil(U+max(0,max(A,C))));x++){
 double u=((x+.5-U)*D-(y+.5-V)*C)/det,v=((y+.5-V)*A-(x+.5-U)*B)/det;
 if(u<0||v<0||u+v>1)continue;
 int index=(y-top)*stride+x-left;
 Xs[index]=390+1536*((1-u-v)*xy[p]+u*xy[q]+v*xy[r]);Ys[index]=1446-1536*((1-u-v)*xy[p+1]+u*xy[q+1]+v*xy[r+1]);}}
for(int j=0;j<5;j++){
 double l=1e6,r=-1e6,X=0,Y=0,Z=0;int cnt=0,hit=0,other=0,hidden=0;
 for(int v=(int)round((vt+(vb-vt)*j/5)*4096);v<round((vt+(vb-vt)*(j+1)/5)*4096);v++)for(int u=(int)round(ul*4096);u<round(ur*4096);u++){
 if(atlas[t][v*4096+u]>=0)continue;
 int pos=(v-top)*stride+u-left;double x=Xs[pos],y=Ys[pos];if(y==0)continue;
 double z=depth((int)x,(int)y,isLong),a=390+(x-390)*c+z*s,h=z*c-(x-390)*s;
 if(a<0||a>=W||y<0||y>=H)continue;
 int i=(int)y*W+(int)a;cnt++;X+=a;Y+=y;Z+=h;l=min(l,a);r=max(r,a);
 if((refs[d][i]&(isLong?2:1))!=0)hit++;if((refs[d][i]&(isLong?1:2))!=0)other++;
 if(bits[i]!=0&&(owner[i]%6<4)==isLong&&zbuf[i]>h)hidden++;}
 f.print(dirs[d]+","+id+","+j+","+cnt);
 if(cnt==0)f.println(",,,,,,,");else f.printf(Locale.ROOT,",%.2f,%.2f,%.2f,%.2f,%d,%d,%d%n",320+(X/cnt-390)/3,(Y/cnt+90)/3,Z/cnt/16.51,(r-l+1)/3,hit,other,hidden);
 }}}}
 }}
