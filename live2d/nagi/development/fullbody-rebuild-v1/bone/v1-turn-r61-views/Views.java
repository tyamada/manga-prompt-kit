package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.util.*;
import static java.lang.Math.*;
class Views {
 static final int W=1600,H=900;
 static Path root=Path.of("../v1-turn-r61"), cache;
 static double[] yaw=new double[193];
 static int[] pix,owner=new int[W*H]; static float[] depth=new float[W*H];
 static Color pale=new Color(0xe6edf6),soft=new Color(0xabbdd2),mint=new Color(0x59e0cf),gold=new Color(0xffb668);
 static Graphics2D g;
 static class Mesh{
 String id;double[] xy,uv,z;int[] tex;short[] ix;int n;boolean side;
 }
 static ArrayList<Mesh> list=new ArrayList<>();
 static void load()throws Exception{
 var angles=Files.readAllLines(Path.of("../../skeleton/turn-v3/angles.csv"));
 for(int i=0;i<=96;i++){yaw[2*i]=Double.parseDouble(angles.get(i+1).split(",")[3]);if(i>0)yaw[2*i-1]=(yaw[2*i]+yaw[2*i-2])*.5;}
 var map=new LinkedHashMap<String,double[]>();
 for(String line:Files.readAllLines(Path.of("../v1-turn-r38/bones.csv"))){
 var a=line.split(",");if(a[0].matches("Hair_(Bang|Short|Temple).*")&&a[1].equals("48"))map.put(a[0],new double[]{Double.parseDouble(a[4]),Double.parseDouble(a[7]),Double.parseDouble(a[10])});}
 var m=Probe.load(root);Motion.load(root);Motion.apply(446,(k,v)->m.findParameterView(k).setValue(v));m.findParameterView("ParamBoneFrame").setValue(446);m.update();
 int[][] tex=new int[4][];
 try(var out=new PrintWriter("vertices.csv")){
 out.println("mesh,vertex,x_cm,y_cm,z_est_cm,u,v");
 for(var entry:map.entrySet()){
 String id=entry.getKey();
 double top=999,bottom=-999,xmin=999,xmax=-999;
 for(String key:new String[]{id,"Tip_"+id}){var q=m.findDrawableView(key);var v=q.getVertexPositions();for(int i=1;i<v.length;i+=2){double y=1446-v[i]*1536;xmin=min(xmin,v[i-1]*1536/16.51);xmax=max(xmax,v[i-1]*1536/16.51);top=min(top,y);bottom=max(bottom,y);}}
 for(String key:new String[]{id,"Tip_"+id}){
 var q=m.findDrawableView(key);var v=q.getVertexPositions();var u=q.getVertexUvs();
 Mesh b=new Mesh();b.id=id;b.n=map.keySet().stream().toList().indexOf(id)+1;b.side=!id.contains("Bang");b.xy=new double[v.length];b.uv=new double[u.length];b.z=new double[v.length/2];b.ix=q.getIndices();
 int t=q.getTextureIndex();if(tex[t]==null){var im=ImageIO.read(root.resolve("viewer/"+new String[]{"atlas","detail","face","inner"}[t]+".png").toFile());tex[t]=im.getRGB(0,0,4096,4096,null,0,4096);}
 b.tex=tex[t];
 for(int i=0;i<v.length;i+=2){
 double x=390+1536*v[i],y=1446-1536*v[i+1],a=(y-top)/(bottom-top)*2;
 int j=a<1?0:1;double[] z=entry.getValue();
 double X=(x-390)/16.51,Y=(255-y)/16.51,Z=z[j]+(z[j+1]-z[j])*(a-j);
 double axis=(xmin+xmax)/2;
 Z-=.042*(X*X-axis*axis);
 b.xy[i]=X;b.xy[i+1]=Y;b.z[i/2]=Z;b.uv[i]=u[i];b.uv[i+1]=1-u[i+1];
 out.printf(Locale.ROOT,"%s,%d,%.5f,%.5f,%.5f,%.7f,%.7f%n",key,i/2,X,Y,Z,u[i],1-u[i+1]);
 }
 list.add(b);
 }}
 }System.err.println("bundles="+map.size()+" meshes="+list.size());
 if(list.size()!=36)throw new Error();
 }
 static int mix(int a,int b,double f){
 return 0xff000000|((int)((a>>16&255)*(1-f)+(b>>16&255)*f)<<16)|((int)((a>>8&255)*(1-f)+(b>>8&255)*f)<<8)|(int)((a&255)*(1-f)+(b&255)*f);
 }
 static void view(int cx,int cy,double s,double angle,double elev,int group,boolean guide){
 double c=cos(toRadians(angle)),r=sin(toRadians(angle)),p=cos(toRadians(elev)),h=sin(toRadians(elev));
 int span=(int)(14*s),x0=max(1,cx-span),x1=min(W-1,cx+span),y0=max(1,cy-span),y1=min(H-1,cy+span);
 if(guide){
 g.setStroke(new BasicStroke(1.2f));g.setColor(new Color(0x31465e));
 for(int i=-8;i<=8;i+=4){g.drawOval(cx-(int)(s*sqrt(81-i*i)),cy+(int)(s*i*p)-(int)(s*sqrt(81-i*i)*h),2*(int)(s*sqrt(81-i*i)),max(1,2*(int)(s*sqrt(81-i*i)*h)));}
 g.setColor(new Color(0x526880));g.drawOval(cx-(int)(9*s),cy-(int)(9*s),(int)(18*s),(int)(18*s));}
 for(Mesh b:list){
 if(group==1&&b.side||group==2&&!b.side)continue;
 int n=b.z.length;double[] x=new double[n],y=new double[n],z=new double[n];
 for(int i=0;i<n;i++){
 double X=b.xy[2*i],Y=b.xy[2*i+1],Z=b.z[i],d=c*Z-r*X;
 x[i]=cx+s*(c*X+r*Z);y[i]=cy-s*(p*Y-h*d);z[i]=d*p+h*Y;}
 for(int k=0;k<b.ix.length;k+=3){
 int i=b.ix[k]&65535,j=b.ix[k+1]&65535,l=b.ix[k+2]&65535;
 double a=x[i],d=y[i],u=x[j]-a,v=y[j]-d,w=x[l]-a,t=y[l]-d,det=u*t-v*w;
 if(abs(det)<.00001)continue;
 int xl=(int)max(1,min(a,min(x[j],x[l]))),xr=(int)min(W-2,max(a,max(x[j],x[l]))),yt=(int)max(1,min(d,min(y[j],y[l]))),yb=(int)min(H-2,max(d,max(y[j],y[l])));
 for(int yy=yt;yy<=yb;yy++)for(int xx=xl;xx<=xr;xx++){
 double m=((xx-a)*t-(yy-d)*w)/det,o=((yy-d)*u-(xx-a)*v)/det,f=1-m-o;if(m<0||o<0||f<0)continue;
 int q=yy*W+xx;float D=(float)(z[i]*f+z[j]*m+z[l]*o);if(D<depth[q])continue;
 int tx=(int)(4096*(f*b.uv[2*i]+m*b.uv[2*j]+o*b.uv[2*l])),ty=(int)(4096*(f*b.uv[2*i+1]+m*b.uv[2*j+1]+o*b.uv[2*l+1]));
 int color=b.tex[ty*4096+tx];if((color>>>24)<80)continue;
 int accent=b.side?0xffad52:0x42e0d4;
 int col=mix(color,accent,.42+.045*(b.n%4));pix[q]=mix(col,0x071427,max(0,.13-.013*D));depth[q]=D;owner[q]=b.n;
 }}}
 for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
 int q=y*W+x,id=owner[q];if(id==0)continue;
 if(owner[q+1]!=id||owner[q-1]!=id||owner[q-W]!=id||owner[q+W]!=id)pix[q]=id<=8?0xffffc986:0xff89f8e7;
 }
 }
 static void label(String a,int x,int y,int size,Color c){
 g.setColor(c);g.setFont(new Font("Meiryo",Font.BOLD,size));g.drawString(a,x,y);}
 static void card(int x,int y,int w,int h){g.setColor(new Color(0x132438));g.fillRoundRect(x,y,w,h,24,24);}
 static BufferedImage frame(int k,boolean sync)throws Exception{
 var im=new BufferedImage(W,H,BufferedImage.TYPE_3BYTE_BGR);
 var buf=new BufferedImage(W,H,BufferedImage.TYPE_INT_RGB);pix=((DataBufferInt)buf.getRaster().getDataBuffer()).getData();
 Arrays.fill(pix,0x091524);Arrays.fill(depth,-100);Arrays.fill(owner,0);
 g=buf.createGraphics();g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 int chapter=sync?0:k/360;double time=(k%360)/359.;
 double deg=sync?yaw[k]:-100*sin(2*PI*time),tilt=sync?0:24*pow(sin(2*PI*time),2);
 if(abs(deg)<.0001)deg=0;
 label("瀬尾 凪    /    "+(sync?"顔の左右往復　　固定形状と Live2D":"髪の立体構造　　"+new String[]{"全18束","前髪  10束","短い横髪  8束"}[chapter]),46,64,34,Color.WHITE);
 label("●  前髪",1125,62,25,mint);label("●  短い横髪",1320,62,25,gold);
 if(!sync){
 card(36,100,949,710);card(1002,100,562,346);card(1002,462,562,348);
 label("回転表示",65,147,24,soft);label(String.format(Locale.ROOT,"水平 %+.0f°    俯角 %.0f°",deg,tilt),682,147,23,pale);
 label("真上から",1027,142,21,soft);label("側面から",1027,504,21,soft);
 view(510,456,26.5,deg,tilt,chapter,true);
 view(1280,276,12.6,deg,90,chapter,true);
 view(1280,641,12.8,deg+90,0,chapter,true);
 label("推定 3D    /    形状は固定　・　円は頭部の位置の目安　・　補完層を除く",46,864,21,soft);
 }else{
 card(36,100,754,710);card(810,100,754,710);
 label("推定 3D   /   本体と毛先を固定",65,150,25,pale);label("改訂61   /   単独表示を重ねた参考像",843,150,25,pale);
 view(416,444,25.25,deg,0,0,true);
 for(String name:new String[]{"bang","short"}){
 var a=ImageIO.read(cache.resolve(name+"61"+k+".png").toFile()).getSubimage(154,70,472,406);
 int[] colors=a.getRGB(0,0,472,406,null,0,472);
 for(int i=0;i<colors.length;i++){int v=colors[i];colors[i]=v&0xff000000|mix(v,name.equals("bang")?0x42e0d4:0xffad52,.51)&0xffffff;}
 a.setRGB(0,0,472,406,colors,0,472);
 g.drawImage(a,826,161,722,621,null);}
 label(String.format(Locale.ROOT,"原尺  %.3f 秒     /     推定角度  %+.1f°",k/60.,deg),50,866,24,Color.WHITE);
 label("1/4 速     ・     右は補完を含む     ・     短い横髪を手前に表示",815,865,21,soft);}
 g.setColor(mint);g.fillRect(0,891,(int)(W*(k+1.)/(sync?193:1080)),9);g.dispose();
 var gg=im.createGraphics();gg.drawImage(buf,0,0,null);gg.dispose();return im;
 }
 public static void main(String[] args)throws Exception{
 cache=Path.of(args[0]);load();
 if(args.length==1){for(int k:new int[]{0,45,90,480,805})ImageIO.write(frame(k,false),"png",cache.resolve("views/test"+k+".png").toFile());ImageIO.write(frame(46,true),"png",cache.resolve("views/testlive.png").toFile());return;}
 boolean sync=args[1].equals("sync");
 var proc=new ProcessBuilder("ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1600x900","-r",sync?"15":"60","-i","pipe:0","-c:v","libx264","-threads","5","-crf","15","-pix_fmt","yuv420p","-movflags","+faststart",sync?"compare.mp4":"orbit.mp4").redirectError(ProcessBuilder.Redirect.INHERIT).start();
 try(var pipe=proc.getOutputStream()){
 for(int k=0;k<(sync?193:1080);k++){var im=frame(k,sync);pipe.write(((DataBufferByte)im.getRaster().getDataBuffer()).getData());}}
 if(proc.waitFor()!=0)throw new IOException();
 }
}
