package fresh;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import java.util.*;
class Compare {
 static final int W=780,H=933,N=W*H;
 static String src="../../artwork/turn-hair-imagegen-v61/",model="../../bone/v1-turn-r42/";
 static String[] parts={"bare","bangs","short","long","back"};
 static BufferedImage read(String f)throws Exception{return ImageIO.read(new File(f));}
 static int[] rgb(BufferedImage a){return a.getRGB(0,0,W,H,null,0,W);}
 static boolean hair(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return r<175&&g<165&&b>g+8&&b>r+4&&r>=g-12;}
 static boolean skin(int c){int r=c>>16&255;return r>155&&r>(c>>8&255)+17&&r>(c&255)+19;}
 static int[] flat(BufferedImage im,BufferedImage out){
 var g=out.createGraphics();g.setColor(new java.awt.Color(0xf2f6fa));g.fillRect(0,0,W,H);g.drawImage(im,0,0,null);g.dispose();return rgb(out);}
 public static void main(String[] args)throws Exception{
 Locale.setDefault(Locale.ROOT);
 var audit=Files.readAllLines(Path.of(model+"audit.csv"));
 var rows=Files.readAllLines(Path.of(src+"times.csv"));
 int[] prev=null; int[] last=new int[3];new File("live").mkdirs();new File("map").mkdirs();
 try(var log=new PrintWriter("layers.csv");var flow=new PrintWriter("flow.csv");var all=new PrintWriter("frames.csv")){
 log.println("seconds,part,side,visibleHair,skinInstead,otherInstead,missingPct");
 flow.println("frame,seconds,auditMismatch,headHairChange,lowerHairChange,costumeRGB,headDelta,lowerDelta");
 all.println("frame,seconds,type,headMissing,headExtra,skinInHair,hairOnSkin,lowerMissing,lowerExtra,shirtRGB");
 for(int f=0;f<=96;f++){
 var img=read(args[0]+"/ZoomHair"+(398+f)+".png");
 String id=audit.get(6+10*f).split(",")[2];
 var art=read("../../bone/v1-turn-r13/hair-art/"+id+"-plain.png");
 var sample=Audit.sample(art,img,null);int bad=0;
 for(int k=0;k<5;k++){
 var row=audit.get(6+10*f+k).split(",");
 if(!row[4].equals("42")||Integer.parseInt(row[0])!=f)throw new IOException("index");
 for(int p=0;p<12;p++)if(Math.abs(Double.parseDouble(row[p+6])-sample[k][p]/9.)>.00051)bad++;
 if(Math.abs(Double.parseDouble(row[18])-sample[k][12]/Math.max(1,sample[k][13]))>.00051)bad++;
 }
 if(bad!=0)throw new IOException("render "+f+" "+bad);
 var out=new BufferedImage(W,H,1);int[] b=flat(img,out);
 int[] count=new int[3];long sum=0;
 if(prev!=null)for(int j=0;j<N;j++){
 boolean h=hair(b[j]),p=hair(prev[j]);if(h!=p)count[j<445*W?0:1]++;
 if(j>=489*W&&!h&&!p){count[2]++;for(int k=0;k<=16;k+=8)sum+=Math.abs((b[j]>>k&255)-(prev[j]>>k&255));}}
 flow.printf("%d,%.4f,%d",f,f/30.,bad);
 if(f>0)flow.printf(",%d,%d,%.5f",count[0],count[1],sum/(3.*count[2]));else flow.print(",,,");
 if(f>1)flow.printf(",%d,%d",count[0]-last[0],count[1]-last[1]);else flow.print(",,");flow.println();prev=b;last=count;
 if(f%3!=0)continue;
 String file=String.format("f%03d.png",f);ImageIO.write(out,"png",new File("live/"+file));
 int[] a=rgb(read(src+"composite/"+file)),owner=new int[N];
 for(int k=4;k>0;k--){int[] l=rgb(read(src+"layers/"+parts[k]+"/"+file));for(int j=0;j<N;j++)if((l[j]>>>24)>127)owner[j]=k;}
 int[][] m=new int[10][3];int[] totals=new int[7];sum=0;
 for(int j=0;j<N;j++){
 boolean top=j<W*445,h=owner[j]!=0&&hair(a[j]),live=hair(b[j]),s=skin(b[j]),refSkin=skin(a[j]);
 int c=a[j],v=((c>>16&255)+(c>>8&255)+(c&255))/5+83;int color=v*65793;
 if(h){int[] q=m[owner[j]*2+(j%W>=390?1:0)];q[0]++;if(!live){q[s?1:2]++;totals[top?0:4]++;color=s?0xee4f25:0xe4a415;if(s)totals[2]++;}}
 else if(live&&!hair(a[j])){totals[top?1:5]++;if(refSkin)totals[3]++;color=0x007ac4;}
 if(j>=489*W&&owner[j]==0&&!live&&!hair(a[j])){totals[6]++;for(int k=0;k<=16;k+=8)sum+=Math.abs((a[j]>>k&255)-(b[j]>>k&255));}
 a[j]=color;
 }
 for(int k=2;k<10;k++){int[] q=m[k];log.printf("%.2f,%s,%s,%d,%d,%d,%.3f%n",f/30.,parts[k/2],k%2==0?"L":"R",q[0],q[1],q[2],100.*(q[1]+q[2])/Math.max(1,q[0]));}
 all.printf("%d,%.2f,%s",f,f/30.,rows.get(1+f/3).split(",")[3]);for(int i=0;i<6;i++)all.print(","+totals[i]);all.printf(",%.4f%n",sum/(3.*totals[6]));
 out.setRGB(0,0,W,H,a,0,W);ImageIO.write(out,"png",new File("map/"+file));
 }
 }
 }
}
