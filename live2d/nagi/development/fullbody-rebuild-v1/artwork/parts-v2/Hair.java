import java.io.*;
import java.util.*;
class Hair extends Parts {
 static String part(String n,int x,int y){
  boolean right=n.endsWith("_R");
  double u=right?x:645-x;
  if(n.startsWith("Hair_ShortSide")){
   if(y<114+(u-277)*.45)return n.replace("Side","Root");
   if(u<(right?0:2.3)+at(y,110,275,137,276,156,277,176,278))return n.replace("Side","Ear");
  }
  if(n.startsWith("Hair_BangOuter")){
   if(right?x<at(y,73,301,91,294,111,290,144,284):x>=at(y,71,339,88,354,100,357,114,359,145,370))
    return n.replace("Outer","Temple");
  }
  if(n.equals("Hair_BangLong_C")){
   if(x<at(y,70,319,110,318,134,318,147,313))return "Hair_BangFine_R";
   if(x>=at(y,70,326,92,333,111,331,134,328,153,317))return "Hair_BangFine_L";
  }
  if(n.startsWith("Hair_LongSide")){
   if(y<211+(u-280)*.42)return n.replace("Side","Root");
   if(y>(right?290:283)&&u>=at(y,283,283,302,278,315,279,324,282,338,289,352,296))return n.replace("Side","Fork");
  }
  if(y>=275&&n.startsWith("Hair_SideBack"))return n.replace("SideBack","SideBackLow");
  if(y>=275&&n.startsWith("Hair_BackWisp"))return n.replace("Wisp","WispLow");
  if(n.startsWith("Hair_Crown")&&u>at(y,51,317,60,309,75,295,106,275,118,270))return n.replace("Crown","CrownTop");
  return n;
 }
 static void divide(){
  all.clear();
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   var l=label[j][i];if(l==null)continue;
   var p=base(part(l.id,i,j),l.rig,l.order);
   label[j][i]=p;p.put(i,j,src.getRGB(i,j));
  }
  if(all.size()!=154)throw new Error("count "+all.size());
 }
 static void hidden()throws Exception{
  for(boolean right:new boolean[]{true,false}){
   String side=right?"R":"L",ref=right?"N0172":"N0157";
   var art=img("../../bone/v1-turn-r13/hair-art/"+ref+"-plain.png");
   for(int j=0;j<30;j++)for(int i=0;i<20;i++){
    // Visible ear bowl and rim, from the corresponding turn. Anchor at the idle outer rim.
    int a=right?264+3*i:518-3*i,b=(right?269:272)+3*j;
    int col=art.getRGB(a,b);
    double radius=(i-10.)*(i-10.)/105+(j-14.)*(j-14.)/223;
    if(radius<=1&&!(i==0&&j<12)&&!(right&&i==15&&j==2)&&(col>>16&255)>115&&(col>>16&255)>(col&255)+9)
     fill("EarBowl_"+side,"Shapeear"+side,ref,180,right?266+i:377-i,139+j,col);
   }
   for(int j=0;j<47;j++)for(int i=0;i<21;i++){
    int xx=right?269+i:375-i,yy=123+j;
    if(i>=3+Math.abs(j-24)*.26&&i<20-Math.max(0,j-36)*.6)
     fill("TempleSkin_"+side,"FaceOutlineY","idle",165,xx,yy,src.getRGB(right?297:348,158+j/4));
    if(j<20&&i<17-j*.52){
     int col=art.getRGB(right?278+i*2:504-i*2,210+j*3);
     if((col&255)>(col>>16&255)+6)
      fill("EarHairline_"+side,"Jhead",ref,175,xx,yy,col);
    }
    if(j>6&&i>=4+j*.08&&i<18-j*.09)
     fill("ShortReverse_"+side,"SwingshortHair"+side+"0Root","idle",183,xx,yy,src.getRGB((right?274:369)+(right?1:-1)*((i-4)*5/14),yy));
   }
   for(int j=92;j<157;j++){
    int mid=(int)at(j,92,280,116,282,147,285,157,288);
    for(int i=-3;i<=3;i++){
     int col=src.getRGB(right?278+i:366-i,Math.min(121,j+8));
     if((col&255)>(col>>16&255)+6)
      fill("BangBridge_"+side,"Swingfringe0Root","idle",184,right?mid+i:645-mid-i,j,col);
    }
   }
   for(int j=127;j<=197;j++){
    int mid=(int)at(j,127,269,155,271,181,278,197,281);
    for(int i=-5;i<=5;i++){
     int xx=right?mid+i:645-mid-i;
     int col=src.getRGB(right?281+i:364-i,190+(j-127)%16);
     if((col&255)>(col>>16&255)+6)
      fill("LongBehindEar_"+side,"SwinglongHair"+side+"0Root","idle",42,xx,j,col);
    }
   }
   for(int j=225;j<=347;j++){
    double edge=at(j,225,239,244,234,280,226,308,218,345,206);
    for(int i=0;i<21;i++){
     int xx=right?(int)edge+i:640-(int)edge-i;
     int col=src.getRGB(right?242+i:398-i,216+(j-225)%7);
     if((col&255)>(col>>16&255)+6)
      fill((i<7?"WispSleeve_":"SideSleeve_")+side,"SwingsideBack"+side+"0Root","idle",11,xx,j,col);
    }
   }
  }
 }
}
