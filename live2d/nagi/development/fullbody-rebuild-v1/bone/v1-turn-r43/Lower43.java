package fresh;
import java.io.*;
class Lower43 extends Compare43{
 public static void main(String[] args)throws Exception{
 try(var out=new PrintWriter(new File(args[0],"lower-motion.csv"))){
 out.println("frame,at42,at43,delta42,delta43");int[][] p=new int[2][];int[] last=new int[2];
 for(int i=0;i<97;i++){
 int[] n={0,0};for(int k=0;k<2;k++){int[] v=flat(new File(k==0?System.getProperty("prior"):".","ZoomHair"+(398+i)+".png"));
 if(i>0)for(int j=445*W;j<v.length;j++)if(dark(v[j])!=dark(p[k][j]))n[k]++;p[k]=v;}
 if(i>0)out.println(i+","+n[0]+","+n[1]+","+(i==1?"":n[0]-last[0])+","+(i==1?"":n[1]-last[1]));last=n;}}}}
