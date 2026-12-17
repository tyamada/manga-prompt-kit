import java.io.*;
import java.util.Arrays;
// Orthographic, two-sided, 3x supersampling. Depth test after texture alpha.
class Draw {
 static final int W=1200,H=1080;
 static int[] tex=new int[14]; static byte[][] rgba=new byte[14][];
 static byte[] pixels=new byte[W*H*3];static float[] z=new float[W*H];
 static void triangle(int m,float[] a){
  float x=a[0],y=a[1],u=a[6]-x,v=a[7]-y,r=a[12]-x,s=a[13]-y,d=u*s-v*r;
  if(Math.abs(d)<.00001)return;
  int x0=Math.max(0,(int)Math.min(x,Math.min(a[6],a[12]))),x1=Math.min(W-1,(int)Math.max(x,Math.max(a[6],a[12])));
  int y0=Math.max(0,(int)Math.min(y,Math.min(a[7],a[13]))),y1=Math.min(H-1,(int)Math.max(y,Math.max(a[7],a[13])));
  int w=tex[m],h=rgba[m].length/4/w;
  for(int j=y0;j<=y1;j++) for(int i=x0;i<=x1;i++){
   float b=((i-x)*s-(j-y)*r)/d,c=((j-y)*u-(i-x)*v)/d,l=1-b-c;
   if(l<0||b<0||c<0)continue;
   int k=j*W+i;
   float depth=l*a[2]+b*a[8]+c*a[14];
   if(depth>z[k])continue;
   int tx=(int)((l*a[3]+b*a[9]+c*a[15])*w),ty=(int)((l*a[4]+b*a[10]+c*a[16])*h);
   int p=4*(Math.floorMod(tx,w)+w*Math.floorMod(ty,h));
   if((rgba[m][p+3]&255)<110)continue;
   z[k]=depth;
   float light=l*a[5]+b*a[11]+c*a[17];
   for(int q=0;q<3;q++)pixels[k*3+q]=(byte)Math.min(255,light*(rgba[m][p+q]&255));
  }
 }
 public static void main(String[] args)throws Exception{
  var f=new DataInputStream(new BufferedInputStream(System.in,1<<20));
  for(int m=0;m<14;m++){tex[m]=f.readInt();rgba[m]=f.readNBytes(f.readInt());}
  float[] a=new float[18];
  for(int n=0;n<Integer.parseInt(args[0]);n++){
   Arrays.fill(z,Float.MAX_VALUE);Arrays.fill(pixels,(byte)244);
   for(int m=f.readInt();m>=0;m=f.readInt()){
    for(int t=f.readInt();t>0;t--){
     for(int i=0;i<18;i++)a[i]=f.readFloat();
     triangle(m,a);
    }
   }
   System.out.write(pixels);System.out.flush();
  }
 }
}
