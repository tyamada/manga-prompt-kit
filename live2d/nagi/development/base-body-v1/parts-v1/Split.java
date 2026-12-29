import java.awt.image.*;import javax.imageio.*;import java.io.*;import java.util.*;import java.nio.file.*;
class Split{
 static final int W=992,H=1586;
 static int[] src;static String[] owner=new String[W*H];
 static int a(int x,int y){return x<0||y<0||x>=W||y>=H?0:src[y*W+x]>>>24;}
 static double curve(double t,int... p){
 for(int i=2;i<p.length;i+=2)if(t<=p[i])return p[i-1]+(p[i+1]-p[i-1])*Math.max(0,t-p[i-2])/(p[i]-p[i-2]);
 return p[p.length-1];
 }
 static double sq(double x){return x*x;}
 static boolean oval(double x,double y,double w,double h){return sq(x/w)+sq(y/h)<=1;}
 static Map<String,String> target=new TreeMap<>();
 static Map<String,Integer> order=new TreeMap<>();
 static String part(String key,String warp,int z){
 target.put(key,"Warp"+warp);order.put(key,z);return key;
 }
 static String id(int x,int y,int c){
 int r=c>>16&255,g=c>>8&255,b=c&255;
 boolean right=x<496;
 String s=right?"R":"L";int u=right?x:991-x;
 if(y<=370&&u>391){
 double v=right?x:994-x;
 if(y>=203&&y<=277&&v<curve(y,204,418,218,421,232,426,246,432,261,439,278,445))return part("Ear"+s,"Ear"+s,205);
 if(y<318&&y<curve(v,435,261,443,275,451,287,463,296,482,308,497,315)){
 if(y>202&&v<curve(y,204,418,218,421,232,426,246,432,261,439,278,445))
 return part("Ear"+s,"Ear"+s,205);
 if(y>=196&&y<216&&v>=425&&v<=486&&y<curve(v,425,211,456,211,485,216)&&r<238)
 return part("Brow"+s,"Eye"+s,285);
 if(v>=428&&v<=486&&y>=214&&y<=245){
 double cx=right?462:458.5,dx=v-cx,top=curve(v,428,218,442,220,458,220,470,221,485,226);
 double bottom=curve(v,428,222,438,227,446,237,456,242,466,243,476,239,485,228);
 if(y<top-1&&y>=214&&v>441&&r<237)return part("LidFold"+s,"Lid"+s,269);
 if(y<=top+5&&y>=top-3&&(r<211||b>r))return part("UpperLash"+s,"Lid"+s,280);
 if(y<=bottom+1&&y>=top-2){
 if(y>=bottom-1&&y>=231&&r<215)return part("LowerLash"+s,"Lid"+s,276);
 if(oval(dx,y-229,11.2,13.1)){
 if(y>=225&&y<=237&&Math.abs(dx)<9&&r>155&&g>150&&b>170)return part("Glint"+s,"Eye"+s,275);
 if(oval(dx,y-229,3.65,6.25)&&r<90)return part("Pupil"+s,"Eye"+s,273);
 return part("Iris"+s,"Eye"+s,272);
 }
 if(b>=r-8||r<168)return part("Sclera"+s,"Lid"+s,265);
 }
 }
 if(oval(x-497,y-260,4,9))return part("Nose","Nose",260);
 if(oval(x-498,y-281,14,5))return part(y<=280?"LipUpper":"LipLower","Lips",262);
 if(y<curve(v,414,187,440,178,480,173,497,173))return part("Cranium","Crown",220);
 if(y>curve(v,420,253,451,265,479,287,497,291))return part("Jaw","Chin",219);
 return part("Face","Head",221);
 }
 if(y<curve(v,447,340,458,349,469,360,480,366,497,369)){
 if(y<curve(v,463,308,482,324,497,333))return part("NeckShadow","Neck",199);
 return part("Neck","Neck",195);
 }
 }
 if(y<660){
 double edge=curve(y,370,376,400,387,428,396,456,400,478,398,495,401,518,407,552,402,601,400,656,384);
 if(y>=362&&u<edge){
 if(y<=curve(u,336,509,351,514,378,519,406,521)){
 if(y>curve(u,334,493,358,501,382,506,407,507))return part("SleeveHem"+s,"Elbow"+s,177);
 return part("Sleeve"+s,"Elbow"+s,176);
 }
 if(y<605+(u-360)*.18)return part("UpperArm"+s,"Elbow"+s,150);
 return part("Forearm"+s,"Wrist"+s,149);
 }
 }
 if(y>=660&&y<945&&u<curve(y,660,381,714,366,767,351,809,345,849,348,945,350)){
 if(y<808+(u-311)*.21)return part("Forearm"+s,"Wrist"+s,149);
 if(y<curve(u,276,865,285,867,297,870,306,865,311,855,322,858,336,865))return part("Palm"+s,"Palm"+s,155);
 if(u>curve(y,854,309,865,311,878,312,894,310,901,311,908,319)&&y<=905){
 return part(y<879?"ThumbProx"+s:"ThumbDist"+s,(y<879?"ThumbMid":"ThumbTip")+s,173);
 }
 if(u<curve(y,865,284,888,286,903,286,913,293,921,306)&&y<911)
 return part(y<889?"LittleProx"+s:y<901?"LittleMid"+s:"LittleDist"+s,(y<889?"LittleMid":y<901?"LittleEnd":"LittleTip")+s,157);
 if(u<curve(y,870,301,884,298,901,298,912,304,921,311,935,310))
 return part(y<898?"MiddleProx"+s:y<917?"MiddleMid"+s:"MiddleDist"+s,(y<898?"MiddleMid":y<917?"MiddleEnd":"MiddleTip")+s,165);
 if(u>curve(y,873,300,888,302,900,310,910,316,917,321)&&y<917)
 return part(y<892?"IndexProx"+s:y<905?"IndexMid"+s:"IndexDist"+s,(y<892?"IndexMid":y<905?"IndexEnd":"IndexTip")+s,161);
 return part(y<898?"RingProx"+s:y<914?"RingMid"+s:"RingDist"+s,(y<898?"RingMid":y<914?"RingEnd":"RingTip")+s,162);
 }
 if(y<curve(u,401,654,429,662,463,668,496,670)){
 if(y<curve(u,435,349,446,354,458,369,472,377,496,381))return part("Collar","Collar",182);
 if(y>curve(u,401,637,430,647,465,653,496,655))return part("ShirtHem","Lumbar",175);
 if(y<curve(u,390,493,415,517,443,530,496,534))return part("ShirtChest","Collar",171);
 return part("ShirtWaist","Chest",170);
 }
 if(y<curve(u,370,743,398,754,426,766,450,779,469,791,487,805,496,806))
 return part("Waistband","Pelvis",120);
 if(y<curve(u,396,1043,414,1049,434,1052,455,1051,474,1045))return part("Thigh"+s,"Knee"+s,110);
 if(y<curve(u,416,1407,428,1411,441,1412,459,1408))return part("Shin"+s,"Ankle"+s,100);
 if(y<1424)return part("Ankle"+s,"Heel"+s,92);
 if(y<1498+(u-435)*-.12)return part("Foot"+s,"Ball"+s,93);
 int toe=u<curve(y,1499,418,1513,415,1527,417)?5:u<curve(y,1499,428,1514,425,1531,426)?4:u<curve(y,1499,438,1514,436,1531,436)?3:u<curve(y,1499,450,1514,446,1531,446)?2:1;
 String warp=toe==3?"Toe":("Toe"+toe+(y<1507?"Base":"Tip"));
 return part("Toe"+toe+(toe==3?"":y<1507?"Prox":"Dist")+s,warp+s,94);
 }
 public static void main(String[]args)throws Exception{
 var im=ImageIO.read(new File("../front-v1/idle.png"));src=im.getRGB(0,0,W,H,null,0,W);
 var map=new BufferedImage(W,H,2);var ids=new LinkedHashSet<String>();
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int i=y*W+x;if(src[i]==0)continue;
 boolean stray=a(x,y)<22;
 if(stray)outer:for(int v=-4;v<=4;v++)for(int u=-4;u<=4;u++)if(a(x+u,y+v)>=22){stray=false;break outer;}
 String name=stray?part("SourceFringe","Pelvis",1):id(x,y,src[i]);
 owner[i]=name;ids.add(name);
 }
 var list=new ArrayList<>(ids);list.sort(Comparator.comparingInt(order::get).reversed());
 Files.createDirectories(Path.of("layers"));
 var csv=new PrintWriter("layers.csv");csv.println("layer,target,x,y,width,height,count,order");
 int index=0;
 for(String name:list){
 int x0=W,x1=0,y0=H,y1=0,n=0;
 int color=java.awt.Color.HSBtoRGB((float)(index++*.618034%1),.62f,.89f);
 for(int i=0;i<src.length;i++)if(name.equals(owner[i])){
 int x=i%W,y=i/W;x0=Math.min(x,x0);y0=Math.min(y,y0);x1=Math.max(x,x1);y1=Math.max(y,y1);n++;
 map.setRGB(x,y,color&0xffffff|src[i]&0xff000000);
 }
 int w=x1-x0+1,h=y1-y0+1;
 var b=new BufferedImage(w,h,2);
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)if(name.equals(owner[y*W+x]))b.setRGB(x-x0,y-y0,src[y*W+x]);
 ImageIO.write(b,"png",new File("layers/"+name+".png"));
 csv.println(name+","+(name.equals("SourceFringe")?"RotBase":target.get(name))+","+x0+","+y0+","+w+","+h+","+n+","+order.get(name));
 }
 csv.close();ImageIO.write(map,"png",new File("regions.png"));System.out.println(ids.size());
 }}
