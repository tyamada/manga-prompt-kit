package fresh;
import java.io.*;
import java.nio.file.*;
import java.awt.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.util.*;
import static java.lang.Math.*;
class Study extends Views{
 static int L=520,Ht=420,N=L*Ht;
 static String[] dirs="front right45 right90 right135 back left135 left90 left45".split(" ");
 static String[] jp="正面 右前45° 右側面 右後45° 背面 左後45° 左側面 左前45°".split(" ");
 static Path ar=Path.of("../../artwork/N0278/hair-8views-v14"),split=Path.of("../../artwork/turn-hair-imagegen-v61");
 static ArrayList<Mesh> all;
 static String[] ids=new String[19];
 static PrintWriter locks,stations,motion,views,over;
 static int[] tag=new int[N];static float[] near=new float[N];static int[] bits=new int[N];
 static int pos(int j){return (j/L+60)*W+130+j%L;}
 static BufferedImage read(Path p)throws Exception{return ImageIO.read(p.toFile());}
 static void render(double a,boolean multi){
 Arrays.fill(tag,0);Arrays.fill(bits,0);Arrays.fill(near,-999);
 for(int id=1;id<=(multi?18:2);id++){
 list=new ArrayList<>();for(Mesh b:all)if(multi?b.n==id:(id==1)!=b.side)list.add(b);
 for(int y=0;y<500;y++){Arrays.fill(owner,y*W,y*W+780,0);Arrays.fill(depth,y*W,y*W+780,-999);}
 view(390,255,16.51,a,0,0,false);
 for(int i=0;i<N;i++){int q=pos(i),o=owner[q];if(o==0)continue;bits[i]|=1<<(o-1);if(depth[q]>near[i]){near[i]=depth[q];tag[i]=o;}}
 }}
 static int[] group(){
 int[] r=new int[N];for(int i=0;i<N;i++)r[i]=((bits[i]&255)>0?2:0)|((bits[i]>>8)>0?1:0);return r;
 }
 static int[] mask(BufferedImage a,BufferedImage b,int dy,boolean small){
 int[] q=new int[N];for(int i=0;i<N;i++){int x=130+i%L,y=60+i/L;
 if(small){x=320+(int)floor((x-390)/3.);y=(y+90)/3;}else y-=dy;
 q[i]=((a.getRGB(x,y)>>>24)>=128?1:0)|((b.getRGB(x,y)>>>24)>=128?2:0);}
 return q;}
 static int col(int a){return new int[]{0x132438,0x51decd,0xffae59,0xf5eefb}[a];}
 static BufferedImage tile(int[] m,int[] ref){
 var im=new BufferedImage(L,Ht,1);
 for(int i=0;i<N;i++){int v=m[i],c=ref==null?col(v):v==ref[i]?(v==0?0x132438:0x8696ae):v==0?0x54daf4:ref[i]==0?0xf57080:0xeece6d;
 im.setRGB(i%L,i/L,c);}return im;}
 static int code(int[] m,int i,int p){return i<0||i>=N?0:((m[i]&p)!=0?1:0);}
 static int area(int[] a,int p){int n=0;for(int v:a)if((v&p)>0)n++;return n;}
 static int edge(int[] a,int i,int p){return code(a,i,p)==1&&(code(a,i+1,p)+code(a,i-1,p)+code(a,i+L,p)+code(a,i-L,p)<4)?1:0;}
 static double iou(int[] a,int[] b,int p){int n=0,d=0;for(int i=0;i<N;i++){if(((a[i]|b[i])&p)>0)d++;if((a[i]&p)>0&&(b[i]&p)>0)n++;}return 100.*n/max(1,d);}
 static double miss(int[] a,int[] b,int p){
 int total=0,bad=0;
 for(int i=0;i<N;i++)if(edge(a,i,p)>0){total++;boolean ok=false;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++)if(x*x+y*y<=4&&edge(b,i+y*L+x,p)>0)ok=true;if(!ok)bad++;}
 return 100.*bad/max(total,1);}
 static int overlap(int[] a){int n=0;for(int x:a)if(x==3)n++;return n;}
 static int step(int[] a,int[] b,int p){if(b==null)return 0;int n=0;for(int i=0;i<N;i++)if(code(a,i,p)!=code(b,i,p))n++;return n;}
 static void still()throws Exception{
 for(int d=0;d<8;d++){
 String name=dirs[d];render(d*45,true);var fixed=group();
 int[] art=mask(read(ar.resolve("layers/bangs/"+name+".png")),read(ar.resolve("layers/side/"+name+".png")),0,true);
 int[] back=mask(read(ar.resolve("layers/back/"+name+".png")),read(ar.resolve("bare/"+name+".png")),0,true);
 views.printf("%s,%.3f,%.3f,%d,%d%n",name,iou(fixed,art,1),iou(fixed,art,2),overlap(fixed),overlap(art));
 var panel=new BufferedImage(4*L,Ht,1);var pg=panel.createGraphics();
 var ref=read(ar.resolve("stack/"+name+".png"));
 for(int i=0;i<N;i++)panel.setRGB(i%L,i/L,ref.getRGB(320+(int)floor((i%L-260)/3.),(i/L+150)/3));
 pg.drawImage(tile(art,null),L,0,null);pg.drawImage(tile(fixed,null),2*L,0,null);pg.drawImage(tile(fixed,art),3*L,0,null);
 var map=new BufferedImage(L,Ht,1);
 for(int i=0;i<N;i++)map.setRGB(i%L,i/L,tag[i]==0?0x132438:Color.HSBtoRGB(tag[i]*.618034f%1,.62f,1));
 for(int id=1;id<=18;id++){
 int p=id<=8?2:1,bit=1<<(id-1),lo=Ht,hi=0,n=0,support=0,visible=0,other=0,behind=0;
 int[] count=new int[Ht],xsum=new int[Ht];double[] zsum=new double[Ht];int[] hit=new int[Ht];
 int[] pairs=new int[19];
 for(int i=0;i<N;i++)if((bits[i]&bit)>0){
 int y=i/L;lo=min(lo,y);hi=max(hi,y);count[y]++;xsum[y]+=i%L;n++;
 if((art[i]&p)>0){hit[y]++;support++;}else if(art[i]!=0)other++;else if((back[i]&1)>0)behind++;
 if(tag[i]==id)visible++;else pairs[tag[i]]++;
 }
 if(n==0)throw new Error(name+id);
 int front=0;
 for(int j=1;j<=18;j++)if(pairs[j]>0){over.printf("%s,%s,%s,%d%n",name,ids[id],ids[j],pairs[j]);if(pairs[j]>pairs[front])front=j;}
 locks.printf("%s,%s,%d,%d,%d,%d,%d,%d,%.2f,%.2f,%s%n",name,ids[id],lo+60,hi+60,n,support,other,behind,100.*support/n,100.*visible/n,front==0?"-":ids[front]);
 for(int j=0;j<=4;j++){
 int center=lo+(hi-lo)*j/4,c=0,s=0,hits=0,rows=0;
 for(int y=max(lo,center-4);y<=min(hi,center+4);y++)if(count[y]>0){c+=count[y];s+=xsum[y];hits+=hit[y];rows++;}
 stations.printf("%s,%s,%d,%d,%.2f,%.2f,%.2f%n",name,ids[id],j,center+60,c==0?-1:130.+1.*s/c,1.*c/max(1,rows),c==0?-1:100.*hits/c);
 }
 }
 pg.dispose();ImageIO.write(panel,"png",new File("frames/"+name+".png"));ImageIO.write(map,"png",new File("frames/"+name+"-id.png"));
 }
 }
 static void motion()throws Exception{
 var times=Files.readAllLines(split.resolve("times.csv"));var orig=Files.readAllLines(root.resolve("overall.csv"));
 int[] prev=null,prevArt=null,prevLive=null;int last=-1;int[] art=null;
 for(int k=0;k<193;k++){
 render(yaw[k],false);int[] fixed=group();int index=(k+2)/6;String key=String.format("f%03d",index*3);
 if(index!=last){art=mask(read(split.resolve("layers/bangs/"+key+".png")),read(split.resolve("layers/short/"+key+".png")),47,false);last=index;}
 var live=mask(read(cache.resolve("bang61"+k+".png")),read(cache.resolve("short61"+k+".png")),0,false);
 var row=orig.get(k+1).split(",");var original=read(Path.of("../v1-turn-r13/hair-art/"+row[1]+"-plain.png"));
 var photo=new BufferedImage(L,Ht,1);int af=0,al=0,ff=0,ll=0;
 for(int i=0;i<N;i++){int color=original.getRGB(130+i%L,13+i/L);photo.setRGB(i%L,i/L,color);
 boolean hair=(color>>>24)>120&&(color>>16&255)<132&&(color&255)>(color>>16&255)+9&&(color>>8&255)<135;
 if(fixed[i]>0){ff++;if(!hair)af++;}if(live[i]>0){ll++;if(!hair)al++;}}
 var panel=new BufferedImage(L*4,Ht,1);var pg=panel.createGraphics();pg.drawImage(photo,0,0,null);pg.drawImage(tile(art,null),L,0,null);pg.drawImage(tile(fixed,null),2*L,0,null);pg.drawImage(tile(live,null),3*L,0,null);pg.dispose();ImageIO.write(panel,"png",new File("frames/"+k+".png"));
 for(int p=1;p<=2;p++){
 motion.printf("%d,%.5f,%.4f,%s,%s,%.5f,%s,%s,%.5f,%d,%d,%d,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d,%d,%d,%d,%d,%.3f,%.3f%n",k,k/60.,yaw[k],p==1?"bang":"short",key,(index*6-k)/60.,times.get(index+1).split(",")[3],row[1],Double.parseDouble(row[2])/30.,area(art,p),area(fixed,p),area(live,p),iou(fixed,art,p),iou(live,art,p),iou(fixed,live,p),miss(fixed,art,p),miss(live,art,p),step(art,prevArt,p),step(fixed,prev,p),step(live,prevLive,p),overlap(art),overlap(fixed),overlap(live),100.*af/ff,100.*al/ll);}
 prev=fixed;prevLive=live;prevArt=art;
 }}
 static PrintWriter open(String n,String s)throws Exception{var out=new PrintWriter(n+".csv");out.println(s);return out;}
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.ROOT);cache=Path.of(args[0]);load();all=list;for(var b:list)ids[b.n]=b.id;
 if(!Arrays.equals(Files.readAllBytes(Path.of("vertices.csv")),Files.readAllBytes(Path.of("../v1-turn-r61-views/vertices.csv"))))throw new Error("geometry");
 pix=new int[W*H];
 locks=open("locks","view,lock,top,bottom,area,match,other,back,support,visible,occluder");
 stations=open("stations","view,lock,station,y,x,width,support");
 over=open("overlap","view,behind,front,pixels");
 views=open("views","view,bangIoU,sideIoU,modelOverlap,artOverlap");
 motion=open("motion","k,sec,yaw,group,split,splitOffset,type,original,originalOffset,artArea,fixedArea,liveArea,fixedIoU,liveIoU,pairIoU,fixedMiss,liveMiss,artStep,fixedStep,liveStep,artOverlap,fixedOverlap,liveOverlap,fixedOutside,liveOutside");
 try{still();System.out.println("8 views");motion();System.out.println("193 frames");}finally{for(var f:new PrintWriter[]{locks,stations,over,views,motion})f.close();}
 }}
