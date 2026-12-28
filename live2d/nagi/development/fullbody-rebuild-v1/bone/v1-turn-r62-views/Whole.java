import java.nio.file.*;
import java.util.*;
import java.io.*;
import static java.lang.Math.*;
class Whole extends Audit{
 public static void main(String[]args)throws Exception{
 cache=Path.of(args[0]);setup();fit();
 try(var out=file("whole","k,model,group,liveArea,area,xor,iou,edgeMissPct,dx,overlap,step");var f=file("tips","k,model,side,y,refX,projectedX,liveX,shift,depthCm")){
 int[][] last=new int[2][];int[] ref=null;int prev=-1;
 for(int k=0;k<193;k++){
 int[] live=mask(live(k,1),live(k,2),0);int j=(k+2)/6;
 if(prev!=j){ref=mask(new int[W*933],load(split.resolve("layers/long/"+String.format("f%03d.png",j*3))),1);prev=j;}
 for(int b=0;b<2;b++){
 String name=b==0?"fixed":"bend";render(yaw[k],0,b==0?-1:k,0);var model=groups();
 score(out,k+","+name,live,model,last[b],4,H-4);last[b]=model;
 for(int side=0;side<2;side++)for(int y:new int[]{135,250,420,600,760,880,925}){
 double z=0,sx=0;int n=0;int[] sum=new int[2],num=new int[2];
 for(int i=(y-10)*W;i<(y+11)*W;i++){
 int x=i%W;if(x/390==side){if((ref[i]&2)!=0){num[0]++;sum[0]+=x;}if((live[i]&2)!=0){num[1]++;sum[1]+=x;}}
 if((bits[i]&(48<<side*6))!=0){sx+=x;n++;if(owner[i]%6>=4)z+=zbuf[i];}}
 double depth=0;int nz=0;
 for(int m=Hair.n-1;m>=0&&ids[m]%6>=4;m--)if(ids[m]/6==side&&abs(ys[m]-y)<=10){
 depth+=zs[m]*cos(toRadians(yaw[k]))-xs[m]*sin(toRadians(yaw[k]));nz++;}
 f.println(k+","+name+","+side+","+y+","+(num[0]==0?"":sum[0]/(double)num[0])+","+(n==0?"":sx/n)+","+(num[1]==0?"":sum[1]/(double)num[1])+","+(b==0?0:residual[k][side][y])+","+(nz==0?"":depth/nz/16.51));}
 }}}}}
