import java.io.*;
import javax.imageio.ImageIO;
import java.util.*;
class Islands61 {
 static int[] metrics(File f)throws Exception{
 int W=780,H=510;int[] im=ImageIO.read(f).getRGB(0,0,W,H,null,0,W);
 int[] q=new int[W*H];List<Integer> parts=new ArrayList<>();
 for(int i=0;i<im.length;i++){
 if((im[i]>>>24)<128)continue;
 int n=1;q[0]=i;im[i]=0;
 for(int k=0;k<n;k++)for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){
 int u=q[k]+dy*W+dx;if(u<0||u>=im.length||Math.abs(u%W-q[k]%W)>1||(im[u]>>>24)<128)continue;
 im[u]=0;q[n++]=u;
 }
 parts.add(n);
 }
 parts.sort(Comparator.reverseOrder());
 return new int[]{parts.size(),parts.stream().skip(2).mapToInt(i->i).sum(),parts.stream().filter(i->i<9).mapToInt(i->i).sum()};
 }
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"audit/connectivity.csv"))){
 out.println("k,clusters60,clusters61,outsideTwo60,outsideTwo61,tiny60,tiny61");
 for(int k=0;k<=192;k++){
 int[] a=metrics(new File(System.getProperty("prior"),"short60"+k+".png")),b=metrics(new File("short61"+k+".png"));
 out.println(k+","+a[0]+","+b[0]+","+a[1]+","+b[1]+","+a[2]+","+b[2]);
 }}}
}
