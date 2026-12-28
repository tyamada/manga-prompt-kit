import java.nio.file.*;
public class Box extends Lines{
 public static void main(String[] args)throws Exception{
 System.out.println("k,layer,minAlpha,translucent,noseAlpha,mouthAlpha");
 for(int k:new int[]{0,1,2,34,64,102,189,190,191,192})for(int v:new int[]{-2,-1,0,1,2,9,10,11}){
 if(v>=0&&k!=191)continue;
 var a=read(Path.of(args[v==-2?0:1],v>=0?"off"+v+"_"+k+".png":k%2==0?"ZoomHair"+(398+k/2)+".png":(v==-2?"mid67_":"mid68_")+k/2+".png"));
 int n=0,z=255;for(int y=324;y<=410;y++)for(int x=370;x<430;x++){
 int t=a[y*780+x]>>>24;z=Math.min(z,t);if(t<255)n++;}
 System.out.printf("%d,%s,%d,%d,%d,%d%n",k,v<0?""+(69+v):"off"+v,z,n,a[329*780+394]>>>24,a[386*780+376]>>>24);
 }}}
