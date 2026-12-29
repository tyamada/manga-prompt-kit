import java.nio.file.*;
import java.io.*;
import java.util.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Audit extends Hair {
 static int rear=15|(15<<6),side=48|(48<<6);
 static String[] dirs="front right45 right90 right135 back left135 left90 left45".split(" ");
 static String[] jp="正面 右前45° 右側面 右後ろ45° 後ろ 左後ろ45° 左側面 左前45°".split(" ");
 static int[] mask(int[] b,int[] l,int mode){
 int[] o=new int[N];
 for(int i=0;i<N;i++){int x=i%W,y=i/W;
 int j=mode==0?i:mode==1?(y-47)*W+x:((y+90)/3)*640+320+Math.floorDiv(x-390,3);
 if(j>=0&&j<b.length)o[i]=(b[j]<0?1:0)|(l[j]<0?2:0);}
 return o;}
 static int[] groups(){
 int[] o=new int[N];for(int i=0;i<N;i++)o[i]=((bits[i]&rear)!=0?1:0)|((bits[i]&side)!=0?2:0);return o;}
 static BufferedImage paint(int[] m){
 var a=new BufferedImage(W,H,1);int[] p=((DataBufferInt)a.getRaster().getDataBuffer()).getData();
 int[] ink={0x112237,0x4cb8bf,0xffad53,0xfff2ce};
 for(int i=0;i<N;i++)p[i]=ink[m[i]];return a;}
 static void row(int j,String label,BufferedImage im,int mode){
 int x=j*384+6;
 text(label,x+4,115,23,j==0?0xf4f7ff:j==3?0xffbc6a:0x87dcd4);
 g.setColor(new java.awt.Color(mode==0?0x112237:0xe8eef6));g.fillRect(x,141,372,641);
 if(mode==0)g.drawImage(im,x,141,372,641,null);
 if(mode==1)g.drawImage(im,x,163,372,445,null);
 if(mode==2)g.drawImage(im,x,141,x+372,782,190,30,450,478,null);}
 static void panel(String title,BufferedImage photo,int mode,int[] art,int[] fixed,int[] flex,int[] live){
 start(1920,900);text(title,18,54,30,0xf3f7ff);
 row(0,mode==1?"正面原画":"待機原画",photo,mode);row(1,"分割原画",paint(art),0);row(2,"形状固定で回転",paint(fixed),0);
 row(3,mode==1?"長い横髪のみ変形":"投影した毛束と前後順",mode==1?paint(flex):tile(),0);
 if(mode==1)row(4,"Live2D  改訂62",paint(live),0);
 else{int[] diff=new int[N];for(int i=0;i<N;i++)diff[i]=(art[i]!=0?1:0)|(fixed[i]!=0?2:0);row(4,"分割と投影の一致",paint(diff),0);}
 text("● 後ろ髪",18,836,23,0x4cb8bf);text(mode==1?"● 長い横髪":"● 横髪（原画は長短一体）",190,836,23,0xffad53);
 text("● 重なり",600,836,23,0xfff2ce);
 text(mode==1?"比較範囲は分割原画の上下端まで。固定・変形・Live2Dは隠れた面も表示。":"右端は水色が原画のみ、橙が投影のみ、白が共通。人物による遮蔽を省略。",18,879,21,0xb2c7e0);}
 static PrintWriter file(String name,String head)throws Exception{var f=new PrintWriter(name+".csv","UTF-8");f.println(head);return f;}
 static boolean edge(int[] a,int i,int b){return (a[i]&b)!=0&&((a[i-1]&a[i+1]&a[i-W]&a[i+W]&b)==0);}
 static void score(PrintWriter out,String key,int[] target,int[] test,int[] prev,int lo,int hi){
 for(int b=1;b<=2;b++){
 int hit=0,a=0,c=0,over=0,step=0,ne=0,miss=0;double ax=0,bx=0;
 for(int i=lo*W+1;i<hi*W-1;i++){
 if((target[i]&b)!=0){a++;ax+=i%W;if((test[i]&b)!=0)hit++;
 if(edge(target,i,b)){ne++;boolean near=false;
 for(int dy=-2;dy<=2&&!near;dy++)for(int dx=-2;dx<=2;dx++)if(dx*dx+dy*dy<=4&&edge(test,i+dy*W+dx,b)){near=true;break;}
 if(!near)miss++;}}
 if((test[i]&b)!=0){c++;bx+=i%W;}
 if(test[i]==3)over++;
 if(prev!=null&&((prev[i]^test[i])&b)!=0)step++;}
 out.printf(Locale.ROOT,"%s,%s,%d,%d,%d,%.3f,%.3f,%.3f,%d,%d%n",key,b==1?"back":"long",a,c,a+c-2*hit,100.*hit/max(1,a+c-hit),100.*miss/max(1,ne),bx/max(1,c)-ax/max(1,a),over,step);
 }}
 static void inspect(PrintWriter o,PrintWriter pairs,String key,int[] ref,int[] live,int low,int high){
 int[][] counts=new int[12][7];int[][] cross=new int[12][12];
 for(int i=low*W;i<high*W;i++){
 int mask=bits[i];if(mask==0)continue;
 for(int m=mask;m!=0;m&=m-1){int id=Integer.numberOfTrailingZeros(m),b=id%6<4?1:2;
 int[] v=counts[id];v[0]++;if((ref[i]&b)!=0)v[1]++;if((live[i]&b)!=0)v[2]++;
 if(owner[i]==id)v[3]++;if((mask&(b==1?side:rear))!=0)v[4]++;
 if((mask&(mask-1))!=0)v[5]++;if((ref[i]&3)!=0)v[6]++;
 if(owner[i]!=id)cross[owner[i]][id]++;}}
 for(int j=0;j<12;j++){
 o.print(key+","+id(j));for(int n:counts[j])o.print(","+n);o.println();
 for(int i=0;i<12;i++)if(cross[j][i]>0)pairs.println(key+","+id(j)+","+id(i)+","+cross[j][i]);}}
 static void still()throws Exception{
 Files.createDirectories(Path.of("views"));
 try(var o=file("stills","view,group,art,projection,xor,iou,edgeMissPct,dx,overlap,step");var st=file("stations","view,lock,station,x,y,zCm,widthPx,sameLayer,anyLayer");var sum=file("locks","view,lock,area,sameLayer,anyLayer,frontmost,crossGroup,overlap,anyLayerCheck");var p=file("order","view,front,behind,pixels")){
 for(int d=0;d<8;d++){
 String name=dirs[d];var ref=mask(load(art.resolve("layers/back/"+name+".png")),load(art.resolve("layers/side/"+name+".png")),2);
 render(45*d,0,-1,0);int[] fixed=groups();score(o,name,ref,fixed,null,4,H-4);
 int[] any=ref.clone();for(int i=0;i<N;i++)if(any[i]!=0)any[i]=3;
 inspect(sum,p,name,ref,any,0,H);
 double c=cos(PI*d/4),s=sin(PI*d/4);
 for(int j=0;j<12;j++){
 int top=H,end=0;for(int i=0;i<n;i++)if(ids[i]==j){top=min(top,ys[i]);end=max(end,ys[i]);}
 for(int a=0;a<=10;a++){
 int h=top+(end-top)*a/10;double u=0,z=0,l=1e6,r=-1e6;int count=0,match=0,hit=0;
 for(int i=0;i<n;i++)if(ids[i]==j&&abs(ys[i]-h)<=2){
 double x=390+xs[i]*c+zs[i]*s;u+=x;z+=zs[i]*c-xs[i]*s;l=min(l,x);r=max(r,x);count++;
 if(x>=0&&x<W){int v=ref[ys[i]*W+(int)x];if((v&(j%6<4?1:2))!=0)match++;if(v!=0)hit++;}}
 if(count>0)st.printf(Locale.ROOT,"%s,%s,%d,%.2f,%.2f,%.2f,%.2f,%.3f,%.3f%n",name,id(j),a,320+(u/count-390)/3,(h+90)/3.,z/count/16.51,(r-l+1)/3,match/(double)count,hit/(double)count);
 else st.println(name+","+id(j)+","+a+",,,,,,");}}
 panel("待機姿   /   "+jp[d]+"      ·      改訂62から推定した立体形状",read(art.resolve("stack/"+name+".png")),2,ref,fixed,null,null);
 g.dispose();ImageIO.write(canvas,"png",new File("views/"+name+".png"));
 }}}
 static void motion()throws Exception{
 var times=Files.readAllLines(split.resolve("times.csv"));var rows=Files.readAllLines(prior.resolve("overall.csv"));
 int[][] last=new int[4][];int[] ref=null;int old=-1;
 open("compare",1920,900,60);
 try(var out=file("motion","k,seconds,yaw,split,offset,type,full,fullOffset,model,group,art,area,xor,iou,edgeMissPct,dx,overlap,step");var l=file("paths","k,model,lock,area,artHit,liveHit,frontmost,crossGroup,overlap,anyArt");var p=file("pairs","k,model,front,behind,pixels")){
 for(int k=0;k<193;k++){
 int j=(k+2)/6;String f=String.format("f%03d.png",j*3);
 if(j!=old){ref=mask(load(split.resolve("layers/back/"+f)),load(split.resolve("layers/long/"+f)),1);old=j;}
 var row=rows.get(k+1).split(",");var photo=read(Path.of("../v1-turn-r13/hair-art/"+row[1]+"-plain.png"));
 int[] live=mask(live(k,1),live(k,2),0);
 render(yaw[k],0,-1,0);var fixed=groups();inspect(l,p,k+",fixed",ref,live,47,980);
 render(yaw[k],0,k,0);var flex=groups();inspect(l,p,k+",bend",ref,live,47,980);
 String key=String.format(Locale.ROOT,"%d,%.5f,%.4f,%d,%.5f,%s,%s,%.5f,",k,k/60.,yaw[k],j*3,(6*j-k)/60.,times.get(j+1).split(",")[3],row[1],Double.parseDouble(row[2])/30.);
 int[][] arr={ref,fixed,flex,live};
 for(int a=0;a<4;a++)score(out,key+new String[]{"art","fixed","bend","live"}[a],ref,arr[a],last[a],47,980);
 last=arr;
 panel(String.format(Locale.ROOT,"顔の左右往復    %05.3f 秒    /    %+.1f°      ·      正面 %s   %.3f 秒      ·      分割 %.2f 秒",k/60.,yaw[k],row[1],k/60.+Double.parseDouble(row[2])/30.,j*.1),photo,1,ref,fixed,flex,live);
 if(k==46||k==144)ImageIO.write(canvas,"png",new File("views/k"+k+".png"));
 send();if(k%30==0)System.out.println(k);
 }}end();}
 public static void main(String[]args)throws Exception{cache=Path.of(args[0]);setup();fit();still();motion();}
}
