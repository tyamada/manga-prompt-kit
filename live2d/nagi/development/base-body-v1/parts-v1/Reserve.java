import java.io.*;import java.awt.image.*;import java.nio.file.*;import javax.imageio.*;import java.util.*;
class Reserve{
 static final int W=992,H=1586;
 static String[] labels=new String[W*H];
 static Map<String,String> targets=new HashMap<>();
 static boolean[] used=new boolean[W*H];static int[] src;static PrintWriter log;
 static void patch(String name,String from,String to,int dx,int dy)throws Exception{
 var points=new ArrayList<Integer>();int l=W,r=0,t=H,b=0;
 for(int i=0;i<labels.length;i++){
 int x=i%W+dx,y=i/W+dy;
 if(!from.equals(labels[i])||x<0||x>=W||y<0||y>=H||(src[i]>>>24)<200)continue;
 int q=y*W+x;
 if(labels[q]==null||!labels[q].matches(to)||(src[q]>>>24)<200)continue;
 if(used[q])continue;used[q]=true;points.add(q);l=Math.min(x,l);r=Math.max(x,r);t=Math.min(y,t);b=Math.max(y,b);
 }
 if(points.isEmpty())return;
 var a=new BufferedImage(r-l+1,b-t+1,2);
 for(int i:points)a.setRGB(i%W-l,i/W-t,src[i-dy*W-dx]);
 ImageIO.write(a,"png",new File("reserve/"+name+".png"));
 log.println(name+","+targets.get(from)+","+l+","+t+","+a.getWidth()+","+a.getHeight()+","+points.size()+","+from+","+dx+","+dy);
 }
 public static void main(String[]args)throws Exception{
 Files.createDirectories(Path.of("reserve"));log=new PrintWriter("reserve.csv");log.println("layer,target,x,y,width,height,count,source,dx,dy");
 src=ImageIO.read(new File("../front-v1/idle.png")).getRGB(0,0,W,H,null,0,W);
 for(String row:Files.readAllLines(Path.of("layers.csv"))){
 String[] s=row.split(",");if(s[0].equals("layer"))continue;
 targets.put(s[0],s[1]);var a=ImageIO.read(new File("layers/"+s[0]+".png"));
 for(int y=0;y<a.getHeight();y++)for(int x=0;x<a.getWidth();x++)if(a.getRGB(x,y)!=0)labels[(Integer.parseInt(s[3])+y)*W+x+Integer.parseInt(s[2])]=s[0];
 }
 for(String s:new String[]{"R","L"}){
 int k=s.equals("R")?1:-1;
 patch("Shoulder"+s,"ShirtChest","Sleeve"+s,-12*k,0);
 patch("InsideSleeve"+s,"UpperArm"+s,"Sleeve.*"+s,2*k,-16);
 patch("Elbow"+s,"UpperArm"+s,"Forearm"+s,-2*k,13);
 patch("Wrist"+s,"Forearm"+s,"Palm"+s,-2*k,10);
 patch("Knuckles"+s,"Palm"+s,".*Prox"+s,0,7);
 patch("Hip"+s,"Thigh"+s,"Waistband",0,-15);
 patch("Knee"+s,"Thigh"+s,"Shin"+s,0,14);
 patch("Heel"+s,"Ankle"+s,"Shin"+s,0,-9);
 patch("ToeRoot"+s,"Foot"+s,"Toe.*"+s,0,7);
 patch("Temple"+s,"Face","Ear"+s,-10*k,0);
 for(String f:new String[]{"Index","Middle","Ring","Little","Thumb"}){
 boolean thumb=f.equals("Thumb");
 if(!thumb)patch(f+"Joint1"+s,f+"Prox"+s,f+"Mid"+s,0,4);
 patch(f+"Joint2"+s,f+(thumb?"Prox":"Mid")+s,f+"Dist"+s,f.equals("Index")?5*k:0,4);
 }
 }
 patch("UnderChin","NeckShadow","Jaw",0,-13);
 patch("BehindCollar","Neck","Collar",0,8);
 patch("Torso","ShirtChest","ShirtWaist",0,15);
 patch("UnderHem","Waistband","ShirtHem",0,-12);
 patch("BehindBrows","Face","Brow.*",0,19);
 patch("BehindEyes","Face","(UpperLash|LowerLash|Iris|Sclera|Pupil|Glint|LidFold).*",0,-31);
 patch("BehindLips","Face","Lip.*",19,0);
 patch("BehindLips2","Face","Lip.*",-21,0);
 patch("BehindEyes2","Face","(UpperLash|LowerLash|Iris|Sclera|Pupil|Glint|LidFold).*",0,38);
 patch("BehindNose","Face","Nose",10,0);
 log.close();
 }}
