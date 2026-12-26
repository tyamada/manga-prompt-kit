import java.awt.*;
import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.io.*;
import javax.imageio.ImageIO;
import java.util.*;
import java.util.List;
import java.nio.charset.StandardCharsets;

public class Parts {
 static final int W=640,H=1024;
 static BufferedImage img(String path)throws Exception{return ImageIO.read(new File(path));}
 static BufferedImage src,fill,hands,cloth;
 static class Layer{
  String id,rig,source,kind;int order;int x0=W,x1=0,y0=H,y1=0,count;
  Map<Integer,Integer> px=new HashMap<>();
  Layer(String id,String rig,String source,String kind,int order){
   this.id=id;this.rig=rig;this.source=source;this.kind=kind;this.order=order;
  }
  void put(int x,int y,int argb){
   if((argb>>>24)==0)return;
   if(x<0||x>=W||y<0||y>=H)throw new Error(id);
   if(px.put(y*W+x,argb)==null)count++;
   x0=Math.min(x0,x);x1=Math.max(x1,x+1);y0=Math.min(y0,y);y1=Math.max(y1,y+1);
  }
  BufferedImage raster(){
   var b=new BufferedImage(x1-x0,y1-y0,2);
   px.forEach((i,c)->b.setRGB(i%W-x0,i/W-y0,c));
   return b;
  }
 }
 static Map<String,Layer> all=new LinkedHashMap<>();
 static Layer layer(String id,String rig,String source,String kind,int order){
  var l=all.computeIfAbsent(id,s->new Layer(s,rig,source,kind,order));
  if(!l.rig.equals(rig)||!l.kind.equals(kind))throw new Error(id);
  return l;
 }
 static Layer base(String id,String rig,int order){return layer(id,rig,"idle","original",order);}
 static Layer[][] label=new Layer[H][W];
 static int x,y,c,r,g,b;static String s;static double u;
 static boolean poly(double... p){
  boolean hit=false;
  for(int i=0,j=p.length-2;i<p.length;j=i,i+=2)
   if((p[i+1]>y+.5)!=(p[j+1]>y+.5)&&x+.5<(p[j]-p[i])*(y+.5-p[i+1])/(p[j+1]-p[i+1])+p[i])hit=!hit;
  return hit;
 }
 static double at(double v,double... t){
  for(int i=2;i<t.length;i+=2)if(v<t[i])return t[i-1]+(t[i+1]-t[i-1])*(v-t[i-2])/(t[i]-t[i-2]);
  return t[t.length-1];
 }
 static Layer hair(String a,int z){
  String k=s.equals("R")?"0":"1";
  String parent=switch(a){
   case "BackInner","BackCore" -> "SwingbackHair"+k;
   case "SideBack","BackWisp" ->"SwingsideBack"+s+"0";
   case "LongSide" ->"SwinglongHair"+s+"0";
   case "Temple","ShortSide" ->"SwingshortHair"+s+"0";
   case "BangLong","BangNeedle" -> "Swingfringe1";
   case "Crown" -> "Jhead";
   default -> "Swingfringe0";};
  if(!parent.startsWith("J"))parent+="Root";
  return base("Hair_"+a+"_"+s,parent,z);
 }
 static Layer rear(){
  double edge=at(y,50,260,105,253,164,249,203,245,243,234,291,224,347,205,396,195,436,202);
  double h=(s.equals("R")?x:640-x)-edge;
  if(h<7)return hair("BackWisp",16);
  if(h<21)return hair("SideBack",14);
  return hair(h<38?"BackInner":"BackCore",12);
 }
 static Layer face(){
  s=x<323?"R":"L";
  if(y<119){
   if(y<at(Math.abs(x-322.5),0,69,16,72,32,83,48,99,68,117))return hair("Crown",190);
  }
  if(y>=139&&y<168&&(poly(265,147,269,141,273,141,275,167,267,161)||poly(371,140,377,143,378,156,370,167))&&(r>b-13||r>100&&r>b-26))return base("Ear_"+s,"Shapeear"+s,161);
  if(y>193&&x>=306&&x<339&&y>203.4-Math.abs(x-322.5)*.61)return base(y<215?"ChinShadow":"Neck","Jneck",145);
  if(y<178&&x>=272&&x<371){
   if(y>=127&&y<=138&&((x>=285&&x<314)||(x>=334&&x<360))&&
      Math.abs(y-at((x<323?x:645-x),283,134,291,132,299,131.6,306,132.2,314,135))<2.05&&
      (r>=b-14||r<46&&b<61))return base("Brow_"+s,"Shapebrow"+s,181);
   if(y>=137&&y<=157&&((x>=282&&x<=311)||(x>=333&&x<=362))){
    double q=s.equals("R")?x:644-x;
    double top=at(q,282,145,288,143,296,142,303,142,308,143,312,146);
    double low=at(q,282,146,288,150,294,154,300,155.5,305,154,309,151,313,148);
    if(y>=top-1&&y<=low+1&&q>=282&&q<312){
     if(y<=top+3.1&&r<156||q<286&&r<96)return base("LashUpper_"+s,"LidupperLid"+s,188);
     if(y>=low-.65&&r<218&&q>=286)return base("LashLower_"+s,"LidlowerLid"+s,187);
     if(q>=293&&q<=306&&y>=145&&((q-300)*(q-300)/45.+(y-148)*(y-148)/56.<1.1)&&b>r-5){
      if(r>160&&g>165&&y<152)return base("Glint_"+s,"Shapepupil"+s,186);
      return base("Iris_"+s,"Shapepupil"+s,185);
     }
     if(y>=top+2&&r<b+9&&q>=285)return base("Sclera_"+s,"Lideye"+s,183);
     if(q>=285&&q<=310&&y>=top-.5&&y<=low&&y<=top+4.3)return base("LashUpper_"+s,"LidupperLid"+s,188);
     if(q>=285&&q<=310&&y>=top+3&&y<=low+1)return base("LashLower_"+s,"LidlowerLid"+s,187);
    }
    if(y<=top&&y>=top-3.5&&q>=287&&q<=310&&r>=102)return base("LidFold_"+s,"LidupperLid"+s,184);
   }
   if(y>=161&&y<=172&&x>=321&&x<=324)return base("Nose","Shapenose",178);
  }
  if(y>=180&&y<=185&&x>=315&&x<=330)return base(y<=182?"LipUpper":"LipLower",y<=182?"Jmouth":"OpenMouth",179);
  if(x>=277&&x<=367&&y>=97&&y<=203){
   boolean skin=r>b+1||r>145&&r>b-15;
   double jaw=203.3-Math.abs(x-322.5)*.61-Math.max(0,Math.abs(x-322.5)-28)*.66;
   if(y>=174&&y<194){
    double edge=at(y,174,288,178,290,182,293,185,296.4,189,301,193,307);
    double near=x<323?x:645-x;
    if(near<edge-1.1){if(near<=at(y,174,285,195,288))return hair("LongSide",159);return rear();}
    if(near<=edge+1.5&&r<145)return base("JawLine","Shapechin",173);
   }
   if(y>=194&&Math.abs(y-jaw)<2&&r<120&&b<100)return base("JawLine","Shapechin",173);
   if(y>=105&&y<=143&&x>=286&&x<=317&&r>115&&r>b-8)return base("Face","FaceOutlineY",170);
   if(skin&&y<=jaw+2)return base(y>189?"Chin":"Face",y>189?"Shapechin":"FaceOutlineY",170);
  }
  if(y>181&&x>=306&&x<339)return base("ChinShadow","Jneck",145);
  if(y<156&&x>=285&&x<361){
   if(y>110&&y<145&&x>=at(y,110,311,130,304,145,294)&&x<=at(y,110,314,130,309,145,295))return hair("BangNeedle",213);
   if(x<314&&x<at(y,69,325,102,315,123,310,138,303,147,294,156,290))return hair(x<at(y,68,307,100,303,126,292,144,285)?"BangOuter":"BangSweep",211);

   if(x<at(y,66,330,95,339,121,338,142,333,156,326)){if(x>=333&&y>107)return hair("BangNeedle",214);s="C";return hair("BangLong",214);}
   return hair("BangOuter",210);
  }
  if(y<179&&poly(268,105,285,74,299,67,285,125,284,151,297,176,283,167,282,180,273,167))return hair(x>=281&&y>=128?"Temple":"ShortSide",205);
  if(y<179&&poly(347,68,364,94,371,133,369,162,359,180,359,166,349,176,361,151,360,118))return hair(x<363&&y>=128?"Temple":"ShortSide",205);
  if(y>=145&&y<=211&&(poly(272,146,283,162,289,193,288,211,273,211)||poly(360,162,371,148,367,211,357,211)))return hair("LongSide",159);
  if(y<145&&x>270&&x<373)return hair("BangOuter",210);
  return rear();
 }
 static Layer hand(){
  if(y<538)return base("Wrist_"+s,"Spanwrist"+s,118);
  double a=u;
  if(y<551||y<558&&a<202&&a>186)return base("HandBack_"+s,"Spanpalm"+s,119);
  String finger;
  if(a>=202.2&&y<=582)finger="thumb";
  else if(y<=586&&a<at(y,551,186,574,187.2,581,188.8,588,191))finger="little";
  else if(a<at(y,552,191,571,190.5,582,191,590,194,600,199))finger="ring";
  else if(a>at(y,552,199,570,195.4,580,195.2,590,199.4,600,201))finger="index";
  else finger="middle";
  int j=switch(finger){case "thumb"->y<563?0:y<573?1:2;case "little"->y<564?0:y<575?1:2;case "index"->y<575?0:y<585?1:2;default->y<577?0:y<588?1:2;};
  String joint=(finger.equals("thumb")?new String[]{"CMC","MCP","IP"}:new String[]{"MCP","PIP","DIP"})[j];
  return base("Finger_"+finger+"_"+joint+"_"+s,"Span"+finger+joint+s,122+j);
 }
 static Layer split(){
  s=x<320?"R":"L";u=x<320?x:639-x;
  if(y>=565&&u>=244&&(y>580||r>b+10)){
   if(y<651)return base("Thigh_"+s,"Spanhip"+s,34);
   if(y<703)return base("Knee_"+s,"Jknee"+s,35);
   if(y<742||y<759&&r>b+10)return base("Calf_"+s,"Spanknee"+s,36);
   if(y<762)return base("SockCuff_"+s,"Spanknee"+s,40);
   if(y<913||y<939&&b>r)return base(y<880?"Sock_"+s:"Ankle_"+s,(y<880?"Spanknee":"Spanankle")+s,39);
   if(y>at(u,260,961,267,968,275,971,285,974,296,973,306,970,312,962))return base("Sole_"+s,"Jfoot"+s,43);
   return base(y<947?"ShoeUpper_"+s:"ShoeToe_"+s,y<947?"Spanfoot"+s:"Jtoe"+s,44);
  }
  if(y>=385&&y<=580&&u>=at(y,385,266,402,266,424,255,463,242,511,228,563,214,600,216)&&b<155){
   double d=Math.abs(x-320);
   if(y<at(d,0,407,29,406,48,402,64,398))return base("Waistband","Belt",80);
   int i=0;
   for(double cut:new double[]{at(y,402,274,488,245,562,231),at(y,402,280,480,260,573,248),at(y,402,295,490,282,577,275),at(y,402,312,492,306,580,304),at(y,405,331,500,334,580,336),at(y,405,347,502,357,580,364),at(y,405,362,510,383,577,389),at(y,402,371,490,395,570,408)})if(x>=cut)i++;
   return base("Pleat_"+(i+1),"Swingskirt"+(i<4?"R":i>4?"L":"R")+"0Root",70+(i%2));
  }
  if(y>=521&&u<218&&(y>=527||r>b+3))return hand();
  if(y>490&&y<528&&u<225&&y>=497+(u-195)*.25)return base(y>=518+(u-193)*.23?"CuffRim_"+s:"Cuff_"+s,"Cuff"+s,115);
  if(y<206||y<225&&x>=306&&x<339&&y<=214+Math.min(x-306,338-x)*.98)return face();
  if(y<239&&poly(304,205,309,215,323,229,339,205,338,216,323,239,304,217))return base("Neck","Jneck",145);
  if(y<356&&b<165&&r<146&&(
   poly(272,197,290,197,290,248,281,299,288,325,296,341,282,330,299,356,279,345,266,319,262,287,273,230)||
   poly(356,197,369,197,371,235,383,286,382,327,357,356,351,356,363,328,350,340,363,310,355,229))){
   s=x<320?"R":"L";
   return hair("LongSide",159);
  }
  boolean ribbonEdge=y>=232&&y<=287&&x>=288&&x<=358&&r<170&&(
    poly(289,250,299,243,303,241,310,232,319,245,329,245,337,233,344,241,357,249,350,267,355,275,334,287,326,255,320,255,314,287,293,275,298,267)
    ||poly(300,244,305,239,315,241,319,247,304,248)
    ||poly(328,246,338,240,346,243,342,249));
  if(ribbonEdge||y<287&&x>=288&&x<358&&b>r+15&&g>r+13){
   s=x<323?"R":"L";
   if(x>=319&&x<=327&&y>=244&&y<=256)return base("BowKnot","Jribbon",155);
   if(y<245&&Math.abs(x-323)<21)return base("BowBand_"+s,"Jribbon",151);
   if(y<at(Math.abs(x-323),0,254,12,260,22,266,34,265))return base("BowLoop_"+s,"Swingbow"+s+"0Root",154);
   return base("BowTail_"+s,"Swingribbon"+(s.equals("R")?0:1)+"Root",153);
  }
  if(y<207||y<250&&y<at(x,180,258,232,247,245,240,276,230,290,224,304,205,338,205,357,224,370,231,393,238,405,245,460,277)&&b<164)return rear();
  if(y<253&&x>=287&&x<=357){
   s=x<323?"R":"L";
   if(y<233||Math.abs(x-323)>Math.max(6,(y-226)*.82))return base("Collar_"+s,"CollarShape",147);
  }
  if(y<390&&u>=at(y,230,229,250,235,291,254,324,256,336,260,361,267,378,262,392,274)){
   if(r<108&&g<107&&Math.abs(x-320)>42)return rear();
   if(y>=229&&y<249&&Math.abs(x-322)>35)return base("ShoulderLine_"+s,"Jclavicle"+s,102);
   if(x>=316&&x<=330&&y>=253)return base("Placket","ChestBreath",103);
   return base(y<311?"ShirtChest_"+s:"ShirtWaist_"+s,y<311?"ChestBreath":"Spanlumbar",101);
  }
  if(y>=287&&y<375&&u<221&&b<180&&r<148)return rear();
  if(y<455&&r<96&&b<151&&(u<at(y,240,237,279,226,334,224,377,219,435,207)||u>at(y,247,246,291,254,329,258,372,252,415,246,450,237)))return rear();
  if(y<282)return base("Shoulder_"+s,"Jshoulder"+s,106);
  if(y<369)return base("UpperSleeve_"+s,"Sleeve"+s,107);
  if(y<411)return base("Elbow_"+s,"Jelbow"+s,108);
  return base("Forearm_"+s,"ForearmTwist"+s,109);
 }
 static List<Layer> sorted(){
  var layers=new ArrayList<>(all.values());layers.sort(Comparator.comparingInt(v->v.order));return layers;
 }
 static BufferedImage composite(boolean complete){
  var out=new BufferedImage(W,H,2);
  for(var l:sorted())if(l.kind.equals("original")||complete&&l.kind.equals("fill"))l.px.forEach((i,v)->{
   if((v>>>24)<255&&out.getRGB(i%W,i/W)!=0)throw new Error(l.id);
   out.setRGB(i%W,i/W,v);
  });
  return out;
 }
 static void png(BufferedImage image,String name)throws Exception{ImageIO.write(image,"png",new File(name+".png"));}
 static void inspect()throws Exception{
  var ids=new BufferedImage(W,H,2);var ls=sorted();
  int used=0,alpha=0;
  for(y=0;y<H;y++)for(x=0;x<W;x++)if(label[y][x]!=null){
   used++;if((src.getRGB(x,y)>>>24)<255)alpha++;
   int i=ls.indexOf(label[y][x]);ids.setRGB(x,y,Color.HSBtoRGB((float)(i*.61803399%1),.48f,.86f));
  }
  png(ids,"preview/map");
  System.out.println("visible "+used+" soft "+alpha+" layers "+ls.size());
 }
 public static void main(String[] args)throws Exception{
  src=img("../../../nagi-fullbody-new-art-v3/art/idle.png");
  for(y=0;y<H;y++)for(x=0;x<W;x++){
   c=src.getRGB(x,y);if((c>>>24)==0)continue;
   r=c>>16&255;g=c>>8&255;b=c&255;
   var l=split();label[y][x]=l;l.put(x,y,c);
  }
  clean(); Hair.divide();
  finish();
 }
 static void clean(){
  // Assign detached fragments to the strongest neighboring region while retaining all original channels.
  boolean[][] seen=new boolean[H][W];
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   Layer l=label[j][i];if(l==null||seen[j][i])continue;
   var q=new ArrayList<Integer>();q.add(j*W+i);seen[j][i]=true;
   var candidates=new LinkedHashMap<Layer,Integer>();
   for(int k=0;k<q.size();k++){
    int p=q.get(k),x=p%W,y=p/W;
    for(int a=x-1;a<=x+1;a++)for(int b=y-1;b<=y+1;b++){
     var other=label[b][a];
     if(other==l){if(!seen[b][a]){q.add(b*W+a);seen[b][a]=true;}}
     else if(other!=null)candidates.merge(other,1,Integer::sum);
    }
   }
   if(!l.id.equals("Face")&&q.size()<Math.min(48,l.count*.05)&&!candidates.isEmpty()){
    var winner=Collections.max(candidates.entrySet(),Map.Entry.comparingByValue()).getKey();
    for(int p:q)label[p/W][p%W]=winner;
   }
  }
  all.clear();
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   var l=label[j][i];if(l==null)continue;
   label[j][i]=base(l.id,l.rig,l.order);label[j][i].put(i,j,src.getRGB(i,j));
  }
 }
 static int sample(BufferedImage im,double x,double y){return im.getRGB((int)x,(int)y);}
 static void fill(String id,String rig,String ref,int z,int x,int y,int color){
  if(label[y][x]!=null&&(color>>>24)>12)layer("Under_"+id,rig,ref,"fill",z).put(x,y,color);
 }
 static void alt(String id,String rig,String ref,int x,int y,int color){
  if((color>>>24)>15)layer("Swap_"+id,rig,ref,"swap",230).put(x,y,color);
 }
 static void underpaint()throws Exception{
  fill=img("../parts-v1/sources/fill0.png");hands=img("../parts-v1/sources/fill1.png");cloth=img("../parts-v1/sources/fill2.png");
  for(y=51;y<980;y++)for(x=175;x<466;x++){
   Layer top=label[y][x];if(top==null)continue;
   String name=top.id;
   s=x<320?"R":"L";u=x<320?x:639-x;
   int h=s.equals("R")?0:1;
   if(y<451&&u>=at(y,51,266,175,248,245,232,350,205,393,194,457,219)){
    double xx=174+(x-320)*1.12,yy=10+(y-51)*1.15;
    int col=sample(fill,xx*1774/960,yy*887/480);
    if(!name.startsWith("Hair_Back")&&!name.startsWith("Hair_SideBack"))
     fill((u<247?"SideBack_":"Back_")+s,u<247?"SwingsideBack"+s+"0Root":"SwingbackHair"+h+"Root","fill0",8,x,y,col);
   }
   if(x>=265&&x<=379&&y>=73&&y<=203){
    int col=sample(fill,(807+(x-322.5)*1.67)*1774/960,(122+(y-73)*1.76)*887/480);
    if((name.startsWith("Hair_Short")||name.startsWith("Hair_Temple"))&&y>133&&y<=173){int ix= x<323?Math.max(x,287):Math.min(x,357); col=sample(fill,(807+(ix-322.5)*1.67)*1774/960,(122+(y-73)*1.76)*887/480);}
    if(!name.matches("Face|Chin|JawLine|Ear_.*"))fill("Face","FaceOutlineY","fill0",164,x,y,col);
    if(name.startsWith("Hair_Short")||name.startsWith("Hair_Temple")){
     double temple=x<323?x:645-x;
     if(y<at(temple,269,115,276,147,282,161,286,168)&&temple>at(y,90,272,130,274,160,281,174,287))
      fill("TempleBang_"+s,"Swingfringe0Root","idle",193,x,y,src.getRGB((int)(s.equals("R")?Math.max(274,Math.min(281,temple)):645-Math.max(274,Math.min(281,temple))),Math.min(144,y)));
    }
    if(y>118&&y<163&&x>=277&&x<=367&&!name.startsWith("Brow")&&y>=130&&y<=134){
     double q=x<323?x:645-x;
     if(q>=289&&q<=310&&name.startsWith("Hair")&&Math.abs(y-at(q,289,132,299,131.4,306,132.2,311,134))<1)fill("Brow_"+s,"Shapebrow"+s,"idle",180,x,y,src.getRGB(346,131));
    }
    if(y>=142&&y<=156){
     double q=(x<323?x:644-x);
     if(Math.pow((q-298)/13.0,2)+Math.pow((y-149)/6.5,2)<=1&&!name.startsWith("Sclera"))
      fill("Sclera_"+s,"Lideye"+s,"idle",182,x,y,src.getRGB(q>298?307:292,150));
     if(q>=294&&q<=306&&y<148&&Math.hypot(q-300,y-148)<6.6&&!name.startsWith("Iris"))
      fill("Iris_"+s,"Shapepupil"+s,"idle",184,x,y,src.getRGB(x,Math.min(152,296-y)));
    }
   }
   if(x>=306&&x<339&&y>=177&&y<=238&&!name.matches("Neck|ChinShadow"))
    fill("Neck","Jneck","idle",139,x,y,src.getRGB(Math.max(309,Math.min(335,x)),211));
   if(y>=205&&y<=390&&u>=at(y,205,292,228,271,249,232,293,253,340,259,362,267,390,264)&&!name.matches("Shirt.*|Placket|ShoulderLine.*")){
    double xx=494+(x-321)*1.25,yy=97+(y-205)*1.61;
    fill("Shirt_"+s,"ChestBreath","fill0",97,x,y,sample(fill,xx*1774/960,yy*887/480));
    if(y<253&&Math.abs(x-323)<36&&!name.startsWith("Collar")){
     fill("Collar_"+s,"CollarShape","fill2",142,x,y,sample(cloth,(621+(x-323)*1.88)*1536/720,(341+(y-205)*1.87)*1024/480));
    }
   }
   if(y>=234&&y<286&&Math.abs(x-323)<35&&(!name.startsWith("Bow")||name.equals("BowKnot"))){
    fill("RibbonReverse_"+s,"Swingbow"+s+"0Root","fill2",149,x,y,sample(cloth,(591+(x-323)*1.91)*1536/720,(87+(y-234)*1.98)*1024/480));
   }
   if(y>=246&&y<=522&&u>=192&&u<=270){
    double mid=at(y,246,246,345,241,389,229,474,214,522,204);
    if(Math.abs(mid-u)<24){
     double X=(h==0?178:393)+(x-(h==0?mid:639-mid))*.95;
     double Y=12+(y-246)*.95;
     if(!name.matches("Shoulder_.*|UpperSleeve.*|Elbow.*|Forearm.*|Cuff.*"))
      fill((y<390?"UpperArm_":"Forearm_")+s,y<390?"Sleeve"+s:"ForearmTwist"+s,"fill2",104,x,y,sample(cloth,X*1536/720,Y*1024/480));
     if(y>=498&&Math.abs(u-mid)<13){
      int col=sample(cloth,((h==0?167:406)+(x-(h==0?mid:639-mid))*1.42)*1536/720,(269+(y-498)*.38)*1024/480);
      fill("CuffLining_"+s,"Cuff"+s,"fill2",110,x,y,col);
     }
    }
   }
   if(y>=386&&y<=580&&Math.abs(x-320)<102){
    if(y<417&&!name.startsWith("Pleat"))fill("SkirtTop_"+s,"Swingskirt"+s+"0Root","fill2",65,x,y,sample(cloth,(129+(x-320)*1.1)*1536/720,(315+(y-386))*1024/480));
    if(y>=546&&name.startsWith("Pleat"))fill("HemLining_"+s,"Swingskirt"+s+"0Root","fill2",63,x,y,sample(cloth,(388+(x-320)*1.24)*1536/720,(360+(y-546)*2.13)*1024/480));
    if(y>=470&&u>=at(y,470,252,579,248)&&u<316&&name.startsWith("Pleat")){
     int sx=(int)(h==0?Math.max(258,Math.min(312,u)):639-Math.max(258,Math.min(312,u)));
     fill("Thigh_"+s,"Spanhip"+s,"idle",32,x,y,src.getRGB(sx,590+(y-470)%15));
    }
   }
  }
 }
 static void swaps()throws Exception{
  BufferedImage blink=img("../../../nagi-fullbody-new-art-v3-expression-art-v2/art/blink-both.png"),
   mouth=img("../../../nagi-fullbody-new-art-v3-expression-art-v2/art/mouth-100.png");
  for(int y=139;y<160;y++)for(int x=280;x<365;x++){
   int i=(int)Math.round(260+(x-322.5)*1.85),j=(int)Math.round(203+(y-149)*1.85);
   int v=blink.getRGB(i,j);
   if(j>=198&&j<=210&&(i>=188&&i<=237||i>=282&&i<=331)&&(v>>16&255)<174){
    String s=x<323?"R":"L";alt("ClosedLid_"+s,"LidupperLid"+s,"blink-both",x,y,v);
   }
  }
  for(int y=174;y<192;y++)for(int x=311;x<335;x++){
   int i=(int)Math.round(260+(x-322.5)*1.85),j=(int)Math.round(260+(y-182)*1.85);
   int v=mouth.getRGB(i,j),red=v>>16&255,green=v>>8&255;
   if(j<249||j>273||i<244||i>276)continue;
   boolean teeth=j<=251&&i>=250&&i<=269&&green>=150;
   if(!teeth&&(green>=180||red>=238&&green>=168))continue;
   double d=Math.abs(i-260);
   String id=teeth?"Teeth":j<=250+d*.02||d>14||j>=272-d*.24?"LipOpen":j>=261&&green>88?"Tongue":"MouthInside";
   alt(id,"OpenMouth","mouth-100",x,y,v);
  }
  // Reference atlas coordinates are expressed in the 480-pixel-high inspection sheet.
  for(boolean palm:new boolean[]{true,false})for(boolean right:new boolean[]{true,false}){
   boolean leftCell=palm==right;
   String suffix=right?"R":"L",prefix=palm?"Palm_":"Dorsal_";
   int cx=right?204:436;
   for(int y=519;y<606;y++)for(int x=cx-29;x<=cx+29;x++){
    double px=(leftCell?156:369)+(x-cx)*2.49,py=(palm?256:20)+(y-519)*2.49;
    if(py>(palm?466:231))continue;
    int v=sample(hands,px*1199/480,py*1199/480);
    double a=leftCell?px:525-px,b=py-(palm?236:0);
    if((v>>>24)<72||a<91||a>201)continue;
    if(b<98||b<138&&a>=123){
     alt(prefix+"Base_"+suffix,"Spanpalm"+suffix,"fill1",x,y,v);continue;
    }
    String digit=a<123?"thumb":a<144?"index":a<163?"middle":a<182?"ring":"little";
    int q=digit.equals("thumb")?(b<123?0:b<145?1:2):digit.equals("little")?(b<159?0:b<178?1:2):(b<172?0:b<195?1:2);
    String j=(digit.equals("thumb")?new String[]{"CMC","MCP","IP"}:new String[]{"MCP","PIP","DIP"})[q];
    alt(prefix+digit+"_"+j+"_"+suffix,"Span"+digit+j+suffix,"fill1",x,y,v);
   }
  }
 }
 static void seams(){
  // Extend only across functional seams. Original pixels stay on their own layer.
  for(Layer l:sorted()){
   if(!l.kind.equals("original"))continue;
   String id=l.id;
   int radius=id.matches("Finger_.*|CuffRim.*")?2:id.matches("Hair_.*|Pleat_.*|Bow.*")?3:
    id.matches("(UpperSleeve|Elbow|Forearm|Shoulder|Calf|Thigh|Knee|HandBack|Wrist|ShoeUpper|Sock|Ankle|ShirtChest|ShirtWaist|Cuff)_.*")?6:0;
   if(radius==0)continue;
   for(int i=l.x0-radius;i<l.x1+radius;i++)for(int j=l.y0-radius;j<l.y1+radius;j++){
    var cover=label[j][i];if(cover==null||cover==l)continue;
    if(id.startsWith("Hair_")&&!cover.id.startsWith("Hair_"))continue;
    if(id.matches("UpperSleeve.*|Elbow.*|Forearm.*|Shoulder_.*|Cuff.*")&&!cover.id.matches("UpperSleeve.*|Elbow.*|Shoulder_.*|Forearm.*|Cuff.*"))continue;
    if(id.matches("Wrist.*|HandBack.*|Finger.*")&&!cover.id.matches("Finger.*|Wrist.*|HandBack.*|Cuff.*"))continue;
    if(id.matches("Pleat.*")&&!cover.id.startsWith("Pleat"))continue;
    if(id.matches("Bow.*")&&!cover.id.startsWith("Bow"))continue;
    if(id.matches("Shirt.*")&&!cover.id.matches("Shirt.*|Placket|Waistband|ShoulderLine.*"))continue;
    if(id.matches("Thigh.*|Calf.*|Sock.*|Ankle.*|Knee.*|Shoe.*")&&!cover.id.matches("Thigh.*|Calf.*|Sock.*|Ankle.*|Knee.*|Shoe.*"))continue;
    int near=0,best=radius*radius+1;
    for(int yy=j-radius;yy<=j+radius;yy++)for(int xx=i-radius;xx<=i+radius;xx++){
     int dist=(xx-i)*(xx-i)+(yy-j)*(yy-j);
     if(label[yy][xx]==l&&dist<best&&(src.getRGB(xx,yy)>>>24)>190){near=src.getRGB(xx,yy);best=dist;}
    }
    if(near!=0)fill("Edge_"+id,l.rig,"idle",l.order-1,i,j,near);
   }
  }
 }
 static void finish()throws Exception{
  underpaint();seams();Hair.hidden();swaps();
  all.values().removeIf(l->l.kind.equals("fill")&&l.count<4);
  inspect();
  List<Layer> layers=sorted();
  layers.sort(Comparator.comparingInt(l->l.kind.equals("fill")?0:l.kind.equals("original")?1:2));
  try(var log=new PrintWriter("manifest.csv","UTF-8")){
   log.println("stackBottomUp,name,type,source,target,x,y,width,height,nonzero");
   int j=0;
   for(var l:layers){
    log.println(++j+","+l.id+","+l.kind+","+l.source+","+l.rig+","+l.x0+","+l.y0+","+(l.x1-l.x0)+","+(l.y1-l.y0)+","+l.count);
    Files.createDirectories(Path.of("parts/"+l.kind));
    png(l.raster(),"parts/"+l.kind+"/"+l.id);
   }
  }
  png(composite(false),"preview/reassembled");
  proof(layers);panel();psd(layers,"Nagi-Parts-v2.psd");
  psd(layers.stream().filter(l->l.kind.equals("original")).toList(),"Nagi-Original-v2.psd");
 }
 static void proof(List<Layer> layers)throws Exception{
  String[] match={"Hair_(Back|SideBack).*","Hair_(Crown|Bang).*","Hair_(Short|Temple|Long).*","Face|Chin|JawLine|Ear.*|Nose|Lip.*|Brow.*|Lash.*|Sclera.*|Lid.*|Iris.*|Glint.*","(ShoulderLine|Shirt|Placket|Neck|ChinShadow|Collar|Bow).*","(Shoulder_|UpperSleeve|Elbow|Forearm|Wrist|Cuff|Hand|Finger).*","Pleat.*|Waistband","(Thigh|Knee|Calf|Sock|Shoe|Sole|Ankle).*"};
  for(int i=0;i<match.length;i++){
   var im=new BufferedImage(W,H,2);
   for(var l:layers)if(l.id.matches(match[i]))l.px.forEach((idx,v)->im.setRGB(idx%W,idx/W,v));
   png(im,"preview/set"+i);
  }
 }
 static void panel()throws Exception{
  var sheet=new BufferedImage(1200,1110,BufferedImage.TYPE_INT_RGB);
  var g=sheet.createGraphics();
  g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  g.setColor(new Color(0xf2f5fb));g.fillRect(0,0,1200,1110);
  g.setColor(new Color(0x203455));g.fillRect(0,0,1200,62);
  g.setColor(Color.WHITE);g.setFont(new Font("Meiryo",Font.BOLD,24));
  g.drawString("瀬尾 凪    ／    待機姿のパーツ分割  v2",32,40);
  g.setFont(new Font("Meiryo",Font.PLAIN,17));g.drawString("640 × 1024 px      154 層     ＋     補完 165 層     ＋     差し替え 70 層",604,39);
  String[] headings={"01    全身原画 v3","02    原画レイヤーの再合成","03    パーツの分割境界"};
  var images=new BufferedImage[]{src,img("preview/reassembled.png"),img("preview/map.png")};
  for(int k=0;k<3;k++){
   int ox=400*k;
   g.setColor(Color.WHITE);g.fillRoundRect(ox+9,77,382,1016,20,20);
   g.setColor(new Color(0x185775));g.setFont(new Font("Meiryo",Font.BOLD,20));
   g.drawString(headings[k],ox+32,112);
   g.setClip(ox+10,118,380,966);g.drawImage(images[k],ox-120,85,null);g.setClip(null);
  }
  g.dispose();png(sheet,"preview/comparison");
 }
 static void ascii(DataOutputStream o,String txt)throws IOException{o.write(txt.getBytes(StandardCharsets.US_ASCII));}
 static void size(DataOutputStream d,int w,int h)throws IOException{d.writeInt(h);d.writeInt(w);}
 static void rect(DataOutputStream d,Layer l)throws IOException{size(d,l.x0,l.y0);size(d,l.x1,l.y1);}
 static void psd(List<Layer> list,String filename)throws Exception{
  // PSD v1, RGB 8-bit, straight-alpha layer channels and a white-matted merged image.
  try(var file=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(filename)))){
   ascii(file,"8BPS");file.writeShort(1);file.write(new byte[6]);file.writeShort(4);
   size(file,W,H);file.writeShort(8);file.writeShort(3);file.writeInt(0);
   file.writeInt(28);ascii(file,"8BIM");file.writeShort(1005);file.writeShort(0);file.writeInt(16);
   for(int axis=0;axis<2;axis++){file.writeInt(72<<16);file.writeShort(1);file.writeShort(1);}
   var records=new ByteArrayOutputStream();var channels=new ByteArrayOutputStream();
   var rec=new DataOutputStream(records);var pix=new DataOutputStream(channels);
   rec.writeShort(-list.size());
   for(var l:list){
    boolean mask=l.kind.equals("fill");
    rect(rec,l);rec.writeShort(mask?5:4);
    for(int band:new int[]{-1,0,1,2,-2}){
     if(band==-2&&!mask)continue;
     rec.writeShort(band);rec.writeInt(2+(l.x1-l.x0)*(l.y1-l.y0));pix.writeShort(0);
     for(int j=l.y0;j<l.y1;j++)for(int i=l.x0;i<l.x1;i++){
      int v=l.px.getOrDefault(j*W+i,0);
      pix.writeByte(band==-2?((src.getRGB(i,j)>>>24)==255?255:0):v>>>(band==-1?24:16-8*band));
     }
    }
    ascii(rec,"8BIMnorm");rec.writeByte(255);rec.writeByte(0);rec.writeByte(l.kind.equals("swap")?10:8);rec.writeByte(0);
    var extra=new ByteArrayOutputStream();var ex=new DataOutputStream(extra);
    ex.writeInt(mask?20:0);
    if(mask){rect(ex,l);ex.writeByte(0);ex.writeByte(0);ex.writeShort(0);}
    ex.writeInt(0);
    ex.writeByte(l.id.length());ascii(ex,l.id);while(extra.size()%4!=0)ex.writeByte(0);
    rec.writeInt(extra.size());extra.writeTo(rec);
   }
   int length=records.size()+channels.size();int even=length+(length%2);
   file.writeInt(even+8);file.writeInt(even);records.writeTo(file);channels.writeTo(file);
   if(length!=even)file.writeByte(0);
   file.writeInt(0);file.writeShort(0);
   BufferedImage merged=composite(false);
   for(int shift:new int[]{16,8,0,24})for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    int argb=merged.getRGB(i,j),alpha=argb>>>24;
    int ch=(argb>>>shift)&255;
    file.writeByte(shift==24?alpha:255-((255-ch)*alpha+127)/255);
   }
  }
 }
}
