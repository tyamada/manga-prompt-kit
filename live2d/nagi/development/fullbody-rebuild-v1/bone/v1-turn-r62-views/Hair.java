import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import static java.lang.Math.*;
class Hair {
 static final int W=780,H=1344,N=W*H;
 static Path prior=Path.of("../v1-turn-r62"),art=Path.of("../../artwork/N0278/hair-8views-v14"),split=Path.of("../../artwork/turn-hair-imagegen-v61"),cache;
 static double[] yaw=new double[193];
 static double[][][] residual=new double[193][2][H];
 static String[] labels={"内側","中央","外側","細束","本体","枝毛"};
 static int[] palette={0x83daca,0x46b8ce,0x729fe6,0xb5a5f0,0xffbb67,0xff8467};
 static String id(int i){return (i<6?"左":"右")+labels[i%6];}
 static double clamp(double x){return max(0,min(1,x));}
 static double smooth(double x){x=clamp(x);return x*x*(3-2*x);}
 static BufferedImage read(Path p)throws Exception{return ImageIO.read(p.toFile());}
 static int[] load(Path p)throws Exception{var a=read(p);return a.getRGB(0,0,a.getWidth(),a.getHeight(),null,0,a.getWidth());}
 static int[] live(int k,int group)throws Exception{return load(cache.resolve((group==1?"back":"long62")+k+".png"));}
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
 static void fit()throws Exception{
 try(var f=new PrintWriter("bend.csv","UTF-8")){
 f.println("k,side,y,dxPx");
 for(int k=0;k<193;k++){
 int[] a=live(k,2);double c=cos(toRadians(yaw[k])),s=sin(toRadians(yaw[k]));
 for(int side=0;side<2;side++){
 double[] delta=new double[11];
 for(int j=0;j<11;j++){
 int mid=300+j*60;double sum=0,base=0;int cnt=0,bc=0;
 for(int y=mid-25;y<=mid+25;y++)for(int x=side*390;x<side*390+390;x++)if(a[y*W+x]<0){sum+=x-390;cnt++;}
 for(int p=n-1;p>=0&&ids[p]%6>=4;p--){if(ids[p]/6==side&&abs(ys[p]-mid)<=25){base+=xs[p]*c+zs[p]*s;bc++;}}
 if(cnt>0&&bc>0)delta[j]=max(-140,min(140,sum/cnt-base/bc));
 }
 for(int y=0;y<H;y++){double h=max(0,min(9.999,(y-300)/60.));int j=(int)h;
 residual[k][side][y]=(delta[j]+(delta[j+1]-delta[j])*(h-j))*smooth((y-210)/190.);}
 }}
 for(int k=0;k<193;k++)for(int side=0;side<2;side++)for(int y=0;y<H;y++){
 var d=residual[k][side];if(k!=0&&k!=192)d[y]=.25*residual[k-1][side][y]+.5*d[y]+.25*residual[k+1][side][y];
 if(y%30==0)f.printf(Locale.ROOT,"%d,%d,%d,%.4f%n",k,side,y,d[y]);}
 }}
 static double bend(int k,int i){return k<0||ids[i]%6<4?0:residual[k][ids[i]/6][ys[i]];}
 static void put(int p,int i,float z){
 bits[p]|=1<<ids[i];if(z>zbuf[p]){zbuf[p]=z;color[p]=rgb[i];owner[p]=ids[i];}}
 static void render(double angle,double elevation,int k,int which){
 Arrays.fill(zbuf,-9999);Arrays.fill(bits,0);Arrays.fill(color,0x112237);
 double c=cos(toRadians(angle)),s=sin(toRadians(angle)),ce=cos(toRadians(elevation)),se=sin(toRadians(elevation));
 double co=k<0?1:cos(toRadians(yaw[k])),si=k<0?0:sin(toRadians(yaw[k]));
 int xp=-1,yp=-1;
 for(int i=0;i<n;i++){
 int id=ids[i];if(which!=0&&(id%6<4?1:2)!=which)continue;
 double d=bend(k,i),x=xs[i]+co*d,z=zs[i]+si*d,dep=z*c-x*s;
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
 static Process encoder;static OutputStream stream;
 static void open(String name,int w,int h,int fps)throws Exception{
 encoder=new ProcessBuilder("ffmpeg","-y","-loglevel","error","-f","rawvideo","-pixel_format","bgr24","-video_size",w+"x"+h,"-framerate",""+fps,"-i","-","-c:v","libx264","-threads","4","-preset","veryfast","-crf","15","-pix_fmt","yuv420p","-movflags","+faststart",name+".mp4").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 stream=encoder.getOutputStream();}
 static void send()throws Exception{g.dispose();stream.write(((DataBufferByte)canvas.getRaster().getDataBuffer()).getData());}
 static void end()throws Exception{stream.close();if(encoder.waitFor()!=0)throw new IOException();}
 static void orbit()throws Exception{
 open("orbit",1600,960,30);
 for(int frame=0;frame<360;frame++){
 int k=frame<240?0:(int)round((frame-240)*192./119);
 double angle=frame<240?frame*1.5:yaw[k];
 start(1600,960);
 text("瀬尾 凪    /    後ろ髪と長い横髪",32,52,32,0xf0f6ff);
 text(frame<240?"待機形状を一周    "+String.format("%03.0f°",angle):String.format("顔の左右往復    %.3f 秒    %+.1f°",k/60.,angle),1030,52,25,0x82e1cd);
 for(int j=0;j<4;j++){
 int x=12+396*j;
 text(new String[]{"後ろ髪  ·  固定","長い横髪  ·  固定",frame<240?"長い横髪  ·  上から":"長い横髪  ·  変形","重なり  ·  斜め上から"}[j],x+10,110,22,j==0?0x8fddf1:j==3?0xffffff:0xffb965);
 int phase=k;
 if(frame<240&&j>=2)phase=0;
 render(angle,j==3?34:j==2&&frame<240?60:0,j<2?-1:phase,j==3?0:j==0?1:2);
 g.drawImage(tile(),x,136,390,672,null);}
 for(int i=0;i<6;i++){int x=45+255*i;g.setColor(new Color(palette[i]));g.fillOval(x,846,18,18);text((i<4?"後ろ髪 ":"横髪 ")+labels[i],x+34,867,22,0xecf3fc);}
 text("改訂62   /   初期形状と推定奥行きによる立体表示。頭・体の遮蔽を省略。",42,929,21,0xa8bcd5);
 if(frame==39||frame==285)ImageIO.write(canvas,"png",cache.resolve("view"+frame+".png").toFile());send();}
 end();}
 public static void main(String[]args)throws Exception{cache=Path.of(args[0]);setup();fit();orbit();}
}
