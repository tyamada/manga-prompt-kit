package fresh;
import java.util.*;
import java.io.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Pair extends Study{
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.ROOT);load();all=list;pix=new int[W*H];
 for(var b:all)ids[b.n]=b.id;
 try(var out=open("depth","lock,station,x,y,z_cm,front,right45,right90,right135,back,left135,left90,left45")){
 int[][] masks=new int[8][];
 for(int j=0;j<8;j++)masks[j]=mask(read(ar.resolve("layers/bangs/"+dirs[j]+".png")),read(ar.resolve("layers/side/"+dirs[j]+".png")),0,true);
 for(int n=1;n<=18;n++){
 list=new ArrayList<>();for(var b:all)if(b.n==n)list.add(b);
 Arrays.fill(owner,0);Arrays.fill(depth,-999);view(390,255,16.51,0,0,0,false);
 int low=Ht,high=0;for(int i=0;i<N;i++)if(owner[pos(i)]>0){low=min(low,i/L);high=max(high,i/L);}
 for(int j=0;j<=4;j++){
 int y=low+(high-low)*j/4;double sx=0,sy=0,z=0;int count=0;
 for(int i=0;i<N;i++)if(owner[pos(i)]>0&&abs(i/L-y)<=4){sx+=i%L;sy+=i/L;z+=depth[pos(i)];count++;}
 if(count==0)throw new Error(ids[n]);sx/=count;sy/=count;z/=count;
 out.printf("%s,%d,%.2f,%.2f,%.3f",ids[n],j,sx+130,sy+60,z);
 for(int d=0;d<8;d++){double a=d*PI/4,x=260+cos(a)*(sx-260)+16.51*z*sin(a),dx=999;
 for(int u=0;u<L;u++)if((masks[d][(int)round(sy)*L+u]&(n<=8?2:1))!=0&&abs(u-x)<abs(dx))dx=u-x;
 out.printf(",%s",dx==999?"":String.format("%.2f",dx));}out.println();
 }}}
 var m=Probe.load(root);Motion.load(root);
 try(var paths=open("paths","k,lock,minOpacity,fixedArea,liveArea,dx,dy,shapeIoU,alignedIoU");var out=open("paired","k,group,alphaMin,alphaMax,shapeIoU,centerDx,centerDy,fixedArea,liveMeshArea")){
 for(int k=0;k<=192;k++){
 render(yaw[k],false);int[] f=group();
 var moving=new ArrayList<Mesh>();var op=new double[19];Arrays.fill(op,1);
 float t=398+k*.5f;Motion.apply(t,(id,v)->m.findParameterView(id).setValue(v));m.findParameterView("ParamBoneFrame").setValue(t);m.update();
 for(int p=1;p<=2;p++){
 list=new ArrayList<>();double amin=1,amax=0;
 for(int j=0;j<all.size();j++){
 var b=all.get(j);if(b.side!=(p==2))continue;
 var q=m.findDrawableView((j%2==0?"":"Tip_")+b.id);
 amin=min(amin,q.getOpacity());amax=max(amax,q.getOpacity());
 var v=q.getVertexPositions();var a=new Mesh();a.n=b.n;a.side=b.side;a.ix=b.ix;a.tex=b.tex;a.uv=b.uv;a.xy=new double[v.length];a.z=new double[v.length/2];
 for(int h=0;h<v.length;h+=2){a.xy[h]=v[h]*1536/16.51;a.xy[h+1]=(v[h+1]*1536-1191)/16.51;}
 list.add(a);moving.add(a);op[a.n]=min(op[a.n],q.getOpacity());}
 Arrays.fill(owner,0);Arrays.fill(depth,-999);view(390,255,16.51,0,0,0,false);
 int[] b=new int[N];double xf=0,yf=0,xb=0,yb=0;int nf=0,nb=0;
 for(int i=0;i<N;i++){if((f[i]&p)>0){nf++;xf+=i%L;yf+=i/L;}if(owner[pos(i)]!=0){b[i]=p;nb++;xb+=i%L;yb+=i/L;}}
 out.printf("%d,%s,%.3f,%.3f,%.2f,%.2f,%.2f,%d,%d%n",k,p==1?"bang":"short",amin,amax,iou(f,b,p),xb/nb-xf/nf,yb/nb-yf/nf,nf,nb);
 }
 var base=new BitSet[19];for(int i=1;i<=18;i++)base[i]=new BitSet(N);
 for(int pass=0;pass<2;pass++)for(int id=1;id<=18;id++){
 list=new ArrayList<>();for(var b:pass==0?all:moving)if(b.n==id)list.add(b);
 for(int y=60;y<480;y++){Arrays.fill(owner,y*W+130,y*W+650,0);Arrays.fill(depth,y*W+130,y*W+650,-999);}
 view(390,255,16.51,pass==0?yaw[k]:0,0,0,false);
 var b=new BitSet(N);for(int i=0;i<N;i++)if(owner[pos(i)]>0)b.set(i);
 if(pass==0){base[id]=b;continue;}
 var a=base[id];int ac=a.cardinality(),bc=b.cardinality();double dx=0,dy=0;
 for(int i=a.nextSetBit(0);i>=0;i=a.nextSetBit(i+1)){dx-=1.*(i%L)/ac;dy-=1.*(i/L)/ac;}
 for(int i=b.nextSetBit(0);i>=0;i=b.nextSetBit(i+1)){dx+=1.*(i%L)/bc;dy+=1.*(i/L)/bc;}
 int same=0,aligned=0;for(int i=a.nextSetBit(0);i>=0;i=a.nextSetBit(i+1)){if(b.get(i))same++;int j=i+(int)round(dx)+L*(int)round(dy);if(j>=0&&j<N&&b.get(j))aligned++;}
 int sum=a.cardinality()+b.cardinality();
 paths.printf("%d,%s,%.3f,%d,%d,%.2f,%.2f,%.3f,%.3f%n",k,ids[id],op[id],a.cardinality(),b.cardinality(),dx,dy,100.*same/(sum-same),100.*aligned/(sum-aligned));
 }
 }}}
}
