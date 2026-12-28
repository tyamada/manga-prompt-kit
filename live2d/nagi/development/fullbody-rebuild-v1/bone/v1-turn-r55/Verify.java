import java.io.*;
import javax.imageio.ImageIO;
class Verify {
 static int w=780;
 public static void main(String[] args)throws Exception{
 try(var rem=new PrintWriter(new File(args[0],"remaining.csv"));var csv=new PrintWriter(new File(args[0],"layers.csv"))){
 rem.println("group,k,seconds,x,y,size128,size16");
 csv.println("group,k,skin1,skin16,skin128,linkToLarger,smallAtBoth");
 for(String group:new String[]{"bang55","short55","long55","solo","side"})for(int k=0;k<=192;k++){
 var im=ImageIO.read(new File(group+k+".png"));int n=im.getHeight()*w;
 int[] p=im.getRGB(0,0,w,im.getHeight(),null,0,w),sz=new int[n],q=new int[n];
 boolean[] done=new boolean[n];int a=0,b=0,c=0,large=0,small=0;
 for(int i=0;i<n;i++){
 int r=(p[i]>>16)&255,alpha=p[i]>>>24;
 if(r>146&&r>(p[i]&255)+8){if(alpha>0)a++;if(alpha>=16)b++;if(alpha>=128)c++;}
 }
 if(group.endsWith("55"))for(int threshold:new int[]{16,128}){
 java.util.Arrays.fill(done,false);
 for(int i=0;i<n;i++)if(!done[i]&&(p[i]>>>24)>=threshold){
 int m=1;q[0]=i;done[i]=true;
 for(int j=0;j<m;j++)for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
 int z=q[j]+y*w+x;if(z>=0&&z<n&&!done[z]&&(p[z]>>>24)>=threshold){done[z]=true;q[m++]=z;}}
 if(threshold==16){for(int j=0;j<m;j++)sz[q[j]]=m;}
 else if(m<=8){if(sz[i]>8)large++;else {small++;rem.println(group+","+k+","+(k/60.)+","+(i%w)+","+(i/w)+","+m+","+sz[i]);}}
 }}
 csv.println(group+","+k+","+a+","+b+","+c+","+large+","+small);csv.flush();
 }}}
}
