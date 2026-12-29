import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Profile64 {
 static final int W=780,H=1344,N=W*H;
 static Path prior=Path.of("../v1-turn-r64"),art=Path.of("../../artwork/N0278/hair-8views-v14"),split=Path.of("../../artwork/turn-hair-imagegen-v61"),cache;
 static double[] yaw=new double[193];
 static double[][][] residual=new double[193][2][H];
 static String[] labels={"内側","中央","外側","細束","本体","枝毛"};
 static int[] palette={0x83daca,0x46b8ce,0x729fe6,0xb5a5f0,0xffbb67,0xff8467};
 static String id(int i){return (i<6?"左":"右")+labels[i%6];}
 static double clamp(double x){return max(0,min(1,x));}
 static double smooth(double x){x=clamp(x);return x*x*(3-2*x);}
 static BufferedImage read(Path p)throws Exception{return ImageIO.read(p.toFile());}
 static int[] load(Path p)throws Exception{var a=read(p);return a.getRGB(0,0,a.getWidth(),a.getHeight(),null,0,a.getWidth());}
 static int[] live(int k,int group)throws Exception{return load(cache.resolve((group==1?"back":"long64")+k+".png"));}
 static double[][] profile={{108,-12},{153,-24},{228,-30},{300,-18},{369,18},{423,18},{510,40},{660,94},{818,139},{956,108}};
 static double depth(int x,int y,boolean side){
 double dx=abs(x-390);
 if(side){int i=1;while(i<profile.length-1&&profile[i][0]<y)i++;var a=profile[i-1];var b=profile[i];
 var prev=profile[max(0,i-2)];var next=profile[min(profile.length-1,i+1)];double h=b[0]-a[0],u=clamp((y-a[0])/h),p=(b[1]-prev[1])/(b[0]-prev[0]),q=(next[1]-a[1])/(next[0]-a[0]);return a[1]+smooth(u)*(b[1]-a[1])+h*u*(1-u)*(p*(1-u)-q*u)-(dx-130)*.29*smooth((y-108)/95.);}
 double t=smooth((y-220)/540.),radius=186+172*t;
 double z=-(214+46*t)*sqrt(max(.015,1-pow(dx/radius,2)))-12*t;
 return z*sqrt(clamp(1-pow(min(0,y-240)/171.,2)))+9*sin(dx/20.)*t;}
 static int[] color=new int[N],owner=new int[N],bits=new int[N];static float[] zbuf=new float[N];
 static int[] xs=new int[N],ys=new int[N],ids=new int[N],rgb=new int[N];static double[] zs=new double[N];static int n;
 static int blend(int a,int b,double t){int s=0;for(int j=0;j<=16;j+=8)s|=(int)((a>>j&255)*(1-t)+(b>>j&255)*t)<<j;return s;}
 static void setup()throws Exception{
 var angles=Files.readAllLines(Path.of("../../skeleton/turn-v3/angles.csv"));
 for(int i=0;i<97;i++){yaw[2*i]=Double.parseDouble(angles.get(i+1).split(",")[3]);if(i>0)yaw[2*i-1]=(yaw[2*i]+yaw[2*i-2])/2;}
 for(int group=1;group<=2;group++){
 int[] a=live(0,group);
 for(int y=0;y<H;y++)for(int side=0;side<2;side++){
 int l=999,r=-999;for(int x=side*390;x<side*390+390;x++)if(a[y*W+x]<0){l=min(l,x);r=max(r,x);}
 for(int x=l;x<=r;x++){if(a[y*W+x]>=0)continue;
 double u=(x-l+.5)/(r-l+1);if(side==0)u=1-u;
 int id=side*6+(group==2?(u<.26?5:4):u<.29?0:u<.60?1:u<.86?2:3);
 xs[n]=x-390;ys[n]=y;ids[n]=id;zs[n]=depth(x,y,group==2);
 rgb[n]=blend(a[y*W+x],palette[id%6],.68);n++;
 }}}
 }
 static void put(int p,int i,float z){
 bits[p]|=1<<ids[i];if(z>zbuf[p]){zbuf[p]=z;color[p]=rgb[i];owner[p]=ids[i];}}
 static void render(double angle,double elevation,int k,int which){
 Arrays.fill(zbuf,-9999);Arrays.fill(bits,0);Arrays.fill(color,0x112237);
 double c=cos(toRadians(angle)),s=sin(toRadians(angle)),ce=cos(toRadians(elevation)),se=sin(toRadians(elevation));
 double co=k<0?1:cos(toRadians(yaw[k])),si=k<0?0:sin(toRadians(yaw[k]));
 int xp=-1,yp=-1;
 for(int i=0;i<n;i++){
 int id=ids[i];if(which!=0&&(id%6<4?1:2)!=which)continue;
 double d=0,x=xs[i]+co*d,z=zs[i]+si*d,dep=z*c-x*s;
 int u=(int)round(390+x*c+z*s),v=(int)round(672+(ys[i]-672)*ce+dep*se);
 float zz=(float)(dep*ce-(ys[i]-672)*se);
 if(u<0||u>=W||v<0||v>=H){xp=-1;continue;}
 put(v*W+u,i,zz);
 if(xp>=0&&xs[i]==xs[i-1]+1&&ys[i]==ys[i-1]){
 int m=max(abs(u-xp),abs(v-yp));if(m<=24)for(int j=1;j<m;j++)put((yp+round((v-yp)*j/(float)m))*W+xp+round((u-xp)*j/(float)m),i,zz);}
 xp=u;yp=v;
 }}
 static BufferedImage tile(){
 var a=new BufferedImage(W,H,1);a.setRGB(0,0,W,H,color,0,W);return a;}
 static BufferedImage canvas;static Graphics2D g;
 static void start(int width,int height){
 canvas=new BufferedImage(width,height,BufferedImage.TYPE_3BYTE_BGR);g=canvas.createGraphics();
 g.setColor(new Color(0x081525));g.fillRect(0,0,width,height);
 g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);}
 static void text(String s,int x,int y,int size,int col){
 g.setFont(new Font("Meiryo",Font.BOLD,size));g.setColor(new Color(col));g.drawString(s,x,y);}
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
}
class Volume64 extends Profile64 {
 static void project(double angle){
 Arrays.fill(zbuf,-9999);Arrays.fill(bits,0);Arrays.fill(color,0x112237);
 double c=cos(toRadians(angle)),s=sin(toRadians(angle));
 for(int i=0;i<n;i++){
 double x=xs[i],z=zs[i];int y=ys[i];boolean isLong=ids[i]%6>=4;
 double t=smooth((y-195)/175.)*(1-smooth((y-735)/420.));
 double shoulder=exp(-pow((y-542)/214.,2));
 double tube=isLong?12*smooth((y-160)/180.)*(1-smooth((y-785)/165.)):(6+27*shoulder)*t;
 double shift=isLong?0:26*t*shoulder*smooth((abs(x)-90)/75.);
 double middle=smooth((y-395)/160.), ends=smooth((y-635)/175.);
 if(!isLong)shift+=t*(60*middle-70*ends+10*ends*x/300.);
 double center=390+x*c+(z+shift)*s;
 int l=max(0,(int)round(center-abs(s)*tube)),r=min(W-1,(int)round(center+abs(s)*tube));
 for(int u=l;u<=r;u++)put(y*W+u,i,(float)((z+shift)*c-x*s+tube*abs(c)));
 }}
 public static void main(String[] args)throws Exception{
 cache=Path.of(args[0]);setup();
 int[] initial=mask(live(0,1),live(0,2),0);
 render(0,0,-1,0);if(!Arrays.equals(initial,groups()))throw new Error("neutral mismatch");
 Files.createDirectories(Path.of("views"));
 try(var f=file("audit/views","view,projection,group,art,area,xor,iou,edgeMissPct,dx,overlap,step");var l=file("audit/locks","view,lock,area,layerHit,oldHit,frontmost,crossGroup,overlap,anyHair");var p=file("audit/pairs","view,front,behind,pixels")){
 for(int j=0;j<8;j++){
 String v=dirs[j];var ref=mask(load(art.resolve("layers/back/"+v+".png")),load(art.resolve("layers/side/"+v+".png")),2);
 render(j*45,0,-1,0);var old=groups();project(j*45);var now=groups();
 score(f,v+",surface",ref,old,null,4,H-4);score(f,v+",volume",ref,now,null,4,H-4);
 inspect(l,p,v,ref,old,0,H);
 start(1920,900);text("待機姿の投影比較   /   "+jp[j]+"     ·     改訂64",20,56,32,0xe5eefe);
 row(0,"待機原画",read(art.resolve("stack/"+v+".png")),2);
 row(1,"分割原画",paint(ref),0);row(2,"厚みなし",paint(old),0);row(3,"厚みを加えた推定",paint(now),0);row(4,"推定の前後順",tile(),0);
 text("● 後ろ髪",18,831,23,0x4cb8bf);text("● 横髪（原画には短い束も含む）",220,831,23,0xffad53);text("● 重なり",730,831,23,0xfff2ce);
 text("改訂64の待機形状に推定奥行きを適用。頭・首・衣装の遮蔽を省略。360度の実動作とは異なります。",18,873,21,0xc9d9ef);
 g.dispose();ImageIO.write(canvas,"png",new File("views/"+v+".png"));
 }}}
}
