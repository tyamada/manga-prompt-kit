import java.io.*;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.util.*;
import static java.lang.Math.*;
class Plates {
 static final int W=780,H=933,N=W*H;
 static final String[] parts={"full","bare","bangs","short","long","back"};
 static final Path bone=Path.of("../../bone");
 static BufferedImage base,shirt;
 static TreeMap<Integer,Pose> poses=new TreeMap<>();
 static String[] ids=new String[97];
 static double[][] model=new double[97][3];
 static class Pose {
   double l,r,c,apex,yaw,eye;
   Pose(double l,double r,double c,double apex,double eye){
    this.l=l;this.r=r;this.c=c;this.apex=apex;this.eye=eye;
    yaw=min(1,max(-1,(l+r-796)/159.));
   }
 }
 static double clamp(double x){return max(0,min(1,x));}
 static double ease(double x){x=clamp(x);return x*x*(3-2*x);}
 static double mix(double x,double y,double k){return x+(y-x)*k;}
 static int rgb(int r,int g,int b){return 0xff000000|(r<<16)|(g<<8)|b;}
 static int blend(int a,int b,double t){
  if(t<=0)return a;if(t>=1)return b;
  return rgb((int)round(mix(a>>16&255,b>>16&255,t)),(int)round(mix(a>>8&255,b>>8&255,t)),(int)round(mix(a&255,b&255,t)));}
 static int sample(BufferedImage im,double x,double y){
  x=max(0,min(im.getWidth()-1.001,x));y=max(0,min(im.getHeight()-1.001,y));
  int u=(int)x,v=(int)y;
  return blend(blend(im.getRGB(u,v),im.getRGB(u+1,v),x-u),blend(im.getRGB(u,v+1),im.getRGB(u+1,v+1),x-u),y-v);}
 static void load() throws Exception{
  base=ImageIO.read(new File("underpainting.png"));shirt=ImageIO.read(new File("../N0278/hair-8views-v14/bare/front.png"));
  var frames=Files.readAllLines(bone.resolve("v1-turn-r42/frames.csv"));
  var crown=Files.readAllLines(bone.resolve("v1-turn-r42/parting.csv"));
  var front=Files.readAllLines(bone.resolve("v1-turn-r42/forehead.csv"));
  double[][] bounds=new double[97][2];
  for(String line:Files.readAllLines(bone.resolve("v1-turn-r42/sections.csv"))){
   var a=line.split(",");if(!a[4].startsWith("short"))continue;
   int j=Integer.parseInt(a[0]),side=a[4].endsWith("L")?0:1;
   bounds[j][side]=390+3*Double.parseDouble(a[6]);model[j][side]=390+3*Double.parseDouble(a[8]);}
  int[] eyes={294,288,283,284,285,284,302,287,286,288,287,291,289,287,289,286,287,289,288,288,287,287,291,287,287,286,287,285,291,287,286,289,288,289,294};
  int n=0;
  for(int i=0;i<97;i++){
   var row=frames.get(i+1).split(",");ids[i]=row[2];
   model[i][2]=Double.parseDouble(front.get(3*i+3).split(",")[3]);
   if(row[3].equals("0"))poses.put(i,new Pose(bounds[i][0],bounds[i][1],Double.parseDouble(crown.get(3*i+1).split(",")[5]),Double.parseDouble(front.get(3*i+1).split(",")[3]),eyes[n++]));}
 }
 static Pose dest(int t,int a,int b,int ref){
  if(a==b)return poses.get(a);
  var p=poses.get(a);var q=poses.get(b);double f=(t-a)/(double)(b-a);
  double[] vr=new double[3];
  for(int k=0;k<3;k++)vr[k]=max(-4,min(4,model[t][k]-mix(model[a][k],model[b][k],f)));
  return new Pose(mix(p.l,q.l,f)+vr[0]*.4,mix(p.r,q.r,f)+vr[1]*.4,mix(p.c,q.c,f),mix(p.apex,q.apex,f)+vr[2]*.35,mix(p.eye,q.eye,f));}
 static int[] project(int ref,Pose p,Pose q)throws Exception{
  var im=ImageIO.read(bone.resolve("v1-turn-r13/hair-art/"+ids[ref]+"-plain.png").toFile());
  if(p==q)return im.getRGB(0,0,W,H,null,0,W);
  int[] dst=new int[N];
  for(int y=0;y<H;y++){
   double f=ease((y-30)/200.),drop=1-ease((y-350)/175.);
   for(int x=0;x<W;x++){
    double dx=mix(q.l-p.l,q.r-p.r,ease((x-q.l)/(q.r-q.l)));
    dx=mix(q.c-p.c,mix(q.apex-p.apex,dx,ease((y-125)/122.)),f);
    double s=drop*ease((x-112)/136.)*ease((671-x)/126.);
    dst[y*W+x]=sample(im,x-s*dx,y-s*f*(q.eye-p.eye));}}
  return dst;}
 static boolean ink(int v){int r=v>>16&255,g=v>>8&255,b=v&255;return r<164&&g<160&&b>r+5&&b>g+7||max(r,max(g,b))<100;}
 static int[] mask(int[] a,Pose p){
  int[] m=new int[N];int[] queue=new int[N];
  for(int j=0;j<N;j++){
   int x=j%W,y=j/W,c=a[j],r=c>>16&255,g=c>>8&255,b=c&255;
   if(y>500&&x>307&&x<488)continue;
   if(y>520&&b<g+14)continue;
   if(y>530&&r>130&&g>125)continue;
   if(y>520&&abs(x-395)>190&&abs(x-395)<267&&r>104)continue;
   if(!ink(c))continue;
   if(y>=216&&y<325&&x>p.l-5&&x<p.r+5){
     int above=0;
     for(int v=1;v<=19;v++)if(ink(a[j-W*v]))above++;
     if(above<11)continue;
   }
   if(y>255&&y<315&&x>p.l&&x<p.r&&b>r+42&&r>86)continue;
   if(y>325&&x>p.l+48&&x<p.r-48&&y<414)continue;
   m[j]=-1;
  }
  // Reject detached features such as eye lines and buttons.
  for(int j=0;j<N;j++)if(m[j]==-1){
    int n=1;queue[0]=j;m[j]=0;
    for(int z=0;z<n;z++){int v=queue[z];for(int k:new int[]{v-W,v+W,v-1,v+1})if(k>=0&&k<N&&m[k]==-1){m[k]=0;queue[n++]=k;}}
    if(n>=180)for(int k=0;k<n;k++)m[queue[k]]=1;}
  for(int j=W;j<N-W;j++)if(m[j]==0){
   int c=a[j],r=c>>16&255,g=c>>8&255,b=c&255;
   if(r<181&&b>g+4&&(m[j-1]==1||m[j+1]==1||m[j+W]==1||m[j-W]==1))m[j]=2;}
  return m;}
 static int group(int x,int y,Pose p){
   int side=x<395?-1:1;
   double edge=side<0?p.l:p.r;
   double center=side<0?268:520;
   double u=side*(x-edge);
   double crown=mix(393,p.c,.70);
   // Follow the sides of the crown and taper each temple root.
   double arc=sqrt(max(0,1-pow((y-165)/177.,2)));
   double outer=mix(crown+side*156*arc,edge+side*38,ease((y-65)/182.));
   double start=105+min(103,abs(x-outer)*1.62);
   if(y<307&&side*(x-outer)<=0&&y<start+42)return 2;
   double hairline=mix(outer-side*9,edge-side*4,ease((y-119)/134.));
   if(y<310&&side*(x-hairline)<=0)return 2;
   double cutoff=420-2.85*abs(u-6);
   if(y>310&&u<0&&u> -49&&y<380+.5*u)return 3;
   if(y>96&&y<cutoff&&side*(x-outer)<0&&u> -53)return 3;
   double line=center+p.yaw*14*(1-ease((y-340)/235));
   double extent=mix(6,31,ease((y-260)/198.))+23*ease((y-590)/138.);
   if(y>245&&abs(x-line)<extent&&y>265+1.3*abs(x-line))return 4;
   return 5;}
 static double lerp3(double x,double l,double c,double r){return mix(c,x<0?l:r,abs(x));}
 static int under(int x,int y,Pose p,int bg){
   double turn=p.yaw;int q=turn<-.60?0:turn>.60?2:1;
   double cen=395+turn*14;
   double[] anchor={307,884,1467};
   double delta=turn-(q-1);
   double center=cen+delta*58*ease((y-90)/167.)*(1-ease((y-296)/138.))*(.30+.7*ease((157-abs(x-cen))/110.));
   center+=delta*26*ease((y-280)/147.)*(1-ease((y-423)/60.));
   center=mix(center,393,ease((y-380)/102.));
   double u=anchor[q]+(x-center)*(q==1?1.185:1.25);
   double v=mix(52,new double[]{361,378,358}[q],(y-22)/(p.eye-22));
   if(y>p.eye)v=mix(new double[]{361,378,358}[q],new double[]{566,582,566}[q],(y-p.eye)/(449-p.eye));
   if(y<482){
     u=mix(u,anchor[q]+(x-392)*1.41,ease((y-420)/60.));
     if(y>446&&abs(x-392)<48)v=min(v,594);
     if(abs(u-anchor[q])>258)return bg;
     int col=sample(base,u,v);
     if(y>445&&abs(x-392)<48)col=blend(col,0xfff8d0bd,ease((y-445)/37.));
     if(y>=464&&abs(x-392)>48){
      int cc=sample(shirt,320+(x-390)/3.,51+y/3.);
      if((shirt.getRGB((int)(320+(x-390)/3.),51+y/3)>>>24)>150)col=blend(col,cc,ease((y-464)/15.));}
     if((col>>16&255)>249&&(col>>8&255)>249)return bg;
     return col;
   }
   int col=sample(shirt,320+(x-390)/3.,51+y/3.);
   if(y<533&&abs(x-390)<49)col=blend(0xfff8d0bd,col,ease((y-482)/44.));
   if((shirt.getRGB((int)(320+(x-390)/3.),51+y/3)>>>24)<150)return bg;
   return col;
 }
 static int[] solo(int[] bg,int[] raw,int[] group,int k,Pose p){
   int[] result=bg.clone();
   for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    int j=y*W+x,side=x<395?-1:1;
    double edge=side<0?p.l:p.r,dist=side*(x-edge);
    int c=raw[j];boolean vacant=bg[j]==0xfff2f6fa;
    if(k==5){
     if(!vacant)continue;
     // Rear sheet extends behind the head and the shoulders.
     double span=185+ease((y-290)/290.)*48;
     if(y>35&&y<586&&abs(x-390)<span*sqrt(max(0,1-pow(min(0,y-195)/160.,2)))){
      int tone=(int)(8*cos((x-390)*.053+y*.003));
      result[j]=rgb(46+tone,44+tone,72+tone);}
     if(group[j]!=0&&y<580&&abs(x-390)>133||group[j]==5&&y>=580)result[j]=c;
     if(y<183&&abs(x-390)>205*sqrt(max(0,1-pow((y-183)/165.,2))))result[j]=bg[j];
    }
    if(k==4){
     if(y<510){
      double cx=mix(side<0?239:551,(side<0?271:519)+p.yaw*13,ease((y-310)/200.));
      cx-=side*23*(1-ease((y-232)/178.));
      double w=28*ease((y-209)/172.);
      if(y<265||abs(x-cx)>w||(!vacant&&y<487))continue;
      int a=(side<0?269:521)+(int)round((x-cx)*.82);
      int color=raw[W*532+a];
      if(!ink(color))color=0xff37364f;
      result[j]=blend(color,raw[j],ink(raw[j])?ease((y-409)/91.):0);
     }else if(group[j]==4&&abs(x-395)>85)result[j]=raw[j];
    }
    if(k==3){
     if(y<103||y>423)continue;
     double z=clamp((y-115)/300.);
     double path=edge+side*(30-24*z*z);
     double root=clamp((y-107)/153.);
     path=mix(max(260,min(528,edge-side*29)),path,1-pow(1-root,2.4));
     double w=(19+4*abs(p.yaw))*sqrt(ease((y-103)/131.))*(1-ease((y-291)/133.));
     boolean stem=abs(x-path)<w;
     double s=ease((y-273)/110.);
     double small=mix(15,-34,pow(clamp((y-278)/96.),1.90));
     boolean tip=y>273&&y<374&&abs(dist-small)<(1-s)*9;
     if(!stem&&!tip)continue;
     if(!ink(c)||((c&255)<(c>>16&255)+11)){
      if(!stem&&!tip)continue;
      c=raw[W*202+(int)(edge+side*21)];
      if(!ink(c)||(c&255)<(c>>16&255)+11)c=0xff393852;
     }
     if(stem&&abs(x-path)>w-1||tip&&!stem&&abs(dist-small)>(1-s)*9-1)c=0xff272339;
     result[j]=c;
    }
    if(k==2&&group[j]==2){
     if(y>217){
      int n=0;for(int v=1;v<=13;v++)if(ink(raw[j-v*W]))n++;
      if(n<9)continue;}
     result[j]=raw[j];
    }
   }
   return result;
 }
 static BufferedImage image(int[] a){
  var im=new BufferedImage(W,H,2);im.setRGB(0,0,W,H,a,0,W);return im;}
 static void save(String group,String name,int[] a)throws Exception{
  Files.createDirectories(Path.of(group));ImageIO.write(image(a),"png",Path.of(group,name+".png").toFile());}
 public static void main(String[] args)throws Exception{
  load();boolean test=args.length>0;
  try(var log=new PrintWriter("times.csv")){
  log.println("frame,seconds,file,source,previous,next,weight,type,bangs,short,long,back,diff");
  for(int t=0;t<=96;t+=3){
   if(test&&!java.util.Set.of(0,15,24,36,48,60,66,72,81,93).contains(t))continue;
   int a=poses.floorKey(t),b=poses.ceilingKey(t),ref=t-a<=b-t?a:b;
   var p=dest(t,a,b,ref);var full=project(ref,poses.get(ref),p);int[] labels=mask(full,p);
   String name=String.format(Locale.ROOT,"f%03d",t);
   int[][] layers=new int[6][N];layers[0]=full;
   int[] counts=new int[6],groups=new int[N];
   for(int j=0;j<N;j++){
    layers[1][j]=under(j%W,j/W,p,0xfff2f6fa);if(labels[j]==0)continue;
    int x=j%W,y=j/W;int k=group(x,y,p);
    layers[k][j]=full[j];counts[k]++;groups[j]=k;
    }
   int[] visible=full.clone();for(int j=0;j<N;j++)if(labels[j]!=0)visible[j]=0; save("layers/visible",name,visible);save("full",name,full);save("bare",name,layers[1]);
   for(int k=2;k<=5;k++){
    save("layers/"+parts[k],name,layers[k]);
    int[] solo=solo(layers[1],full,groups,k,p);
    save(parts[k],name,solo);}
   int diff=0;int[] stack=new int[N];for(int j=0;j<N;j++){
    stack[j]=visible[j];for(int k=5;k>=2;k--)if(layers[k][j]!=0)stack[j]=layers[k][j];
    if(stack[j]!=full[j])diff++;}
   log.printf(Locale.ROOT,"%d,%.2f,%s,%s,%d,%d,%.5f,%s,%d,%d,%d,%d,%d%n",t,t/30.,name,ids[ref],a,b,a==b?0:(double)(t-a)/(b-a),a==b?"original":"interpolated",counts[2],counts[3],counts[4],counts[5],diff);log.flush();
   System.out.println(name);
  }}
 }
}
