import java.io.*;
import java.nio.file.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.util.*;
import static java.lang.Math.*;
class Stack extends Plates{
 static String v1="../turn-hair-imagegen-v1/";
 static BufferedImage head,turns,near,rear;
 static double[][] f=new double[33][7];
 static double[] mid=new double[33];
 static Audit.Pic[][] masks=new Audit.Pic[33][7];
 static int[] baseLayer(int i){
  double[] d=f[i];double yaw=(mid[i]-238.5)/51;
  int key=yaw<-.7?0:yaw>.72?2:1;
  double[] cx={390,1085,1781},ex={313,1086,1860},ey={254,256,252},width={98,124,105};
  var original=masks[i][2];var uniform=masks[0][2];
  boolean useKey=abs(yaw)>.85||abs(yaw)<.09;
  int[] a=new int[N];
  for(int j=0;j<N;j++){
   int x=j%W,y=j/W;
   double u=x*.6,v=y*561./H;
   double amount=ease((v-45)/90)*ease((273-v)/58);
   double offset=(u-mid[i])*width[key]/(d[1]-d[0]);
   double sx=mix(cx[key]+(u-236)*1.49,ex[key]+offset,amount);
   double sy=v<=d[2]?mix(21,ey[key],(v-12)/(d[2]-12)):mix(ey[key],394,(v-d[2])/(267-d[2]));
   int c=sample(head,sx,sy);
   if(!useKey){
    double factor=(original.R.x()-original.L.x())/(d[1]-d[0]);
    double slide=original.mid()-mid[i]+(u-mid[i])*(factor-1)*ease((107-abs(u-mid[i]))/55);
    double q=(original.L.y()+original.R.y())*.5-d[2];
    c=sample(original.im,u+slide*amount,v+amount*q);
   }
   if((i==6||i==22)&&v<278){
    boolean left=i==6;
    double center=left?361:1272.5;
    double ex2=left?296.5:290.0;
    double scale=(left?134.:133.)/(d[1]-d[0]);
    double tx=center+(u-mid[i])*scale;
    double gx=mix((left?424:1194)+(u-237)*1.79,tx,ease((v-54)/86));
    gx=mix(gx,(left?437:1186)+(u-238)*1.86,ease((v-211)/65));
    double gy=v<d[2]?mix(33,ex2,(v-12)/(d[2]-12)):mix(ex2,left?485:480,(v-d[2])/((left?273:264)-d[2]));
    c=sample(turns,gx,gy);
   }
   if((i==12||i==27)&&v<279){
    boolean left=i==12;
    double center=left?411.5:1231.5;
    double scale=(left?134.:125.)/(d[1]-d[0]);
    double eyeY=left?275:276;
    double gx=mix((left?440:1174)+(u-236)*1.7,center+(u-mid[i])*scale,ease((v-61)/78));
    gx=mix(gx,(left?442:1184)+(u-237)*1.84,ease((v-213)/65));
    double gy=v<d[2]?mix(27,eyeY,(v-12)/(d[2]-12)):mix(eyeY,left?452:449,(v-d[2])/((left?269:271)-d[2]));
    double sideL=ease((mid[i]-u-43)/32);
    if(left){
     gx+=19*sideL*ease((v-118)/45)*ease((212-v)/27);
     gx-=8*ease((u-277)/30)*ease((v-151)/32)*ease((225-v)/24);
    }else{
     gx-=14*sideL*ease((v-100)/53)*ease((268-v)/51);
     gx-=9*ease((u-275)/34)*ease((v-191)/47)+18*ease((u-244)/37)*ease((v-242)/26);
    }
    c=sample(near,gx,gy);
   }
   if(v>265){
    double su=u+uniform.rib.x()-d[3],sv=max(278,v+uniform.rib.y()-d[4]);
    int blouse=sample(uniform.im,su,min(553,sv));
    c=blend(c,blouse,ease((v-265)/16));
   }
   if(green(c)>230&&((c>>16)&255)<250)c=0xfff2f6fa;
   a[j]=c;
  }return a;}
 static int green(int c){return c>>8&255;}
 static boolean at(int i,int k,double x,double y){
  int u=(int)round(x),v=(int)round(y);
  return u>=0&&u<468&&v>=0&&v<561&&masks[i][k].m[v*468+u];}
 static double vote(int i,int k,double x,double y){
  double sum=0;
  for(int n=max(0,i-1);n<=min(32,i+1);n++){
   double dx=k==3||k==4?masks[n][k].mid()-mid[i]:masks[n][k].rib.x()-f[i][3];
   double dy=k==3||k==4?(masks[n][k].L.y()+masks[n][k].R.y())*.5-f[i][2]:masks[n][k].rib.y()-f[i][4];
   if(at(n,k,x+dx,y+dy))sum+=n==i?2:1;
  }return sum;}
 static int group2(int i,double x,double y){
  double yaw=(mid[i]-238.5)/51;int s=x<mid[i]?-1:1;
  double eye=s<0?f[i][0]:f[i][1];
  double eased=(mid[max(i-1,0)]+2*mid[i]+mid[min(i+1,32)])/4.;
  if(i>=9&&i<=14){
   double[] arcX={192.6,199.6,209.8,218.0,225.3,230.0};
   eased=arcX[i-9];
  }
  if(i>=24&&i<=30){
   double[] arcX={289.0,286.0,278.0,267.6,258.0,251.4,248.5};
   eased=arcX[i-24];
  }
  double lock=236+s*81+.67*(eased-238.5)+s*5*sin((y-81)/51.);
  double tip=eye+s*(30-11*max(0,s*yaw));
  if(i>=10&&i<=13||i>=25&&i<=29)tip+=.65*(eased-mid[i]);
  lock=mix(lock,tip,ease((y-126)/105));
  double dist=s*(x-lock);
  double crown=236+yaw*18;
  double arc=sqrt(max(0,1-pow((y-96)/102,2)));
  double outer=mix(crown+s*99*arc,lock-s*9,ease((y-21)/129));
  double wide=(i>=10&&i<=13||i>=25&&i<=29?18:16)*sqrt(ease((y-48)/76))*sqrt(ease((246-y)/66));
  if(y<246&&y>48&&dist>=-wide&&dist<=wide&&abs(x-eye)>15)return 3;
  if(y<185&&s*(x-outer)<0)return 2;
  if(y<233&&y>139&&dist<0&&dist> -39&&s*(x-eye)>10&&vote(i,4,x,y)>=2)return 3;
  double line=x<235?152:321;
  double radius=15+16*ease((y-298)/90);
  if(y>175&&y<550&&abs(x-line)<radius+6&&vote(i,5,x,y)>=2&&y>182+abs(x-line)*1.45)return 4;
  if(y>198&&y<545&&abs(x-line)<radius*ease((y-198)/64))return 4;
  return 5;}
 static int region(int n,int j,int[] a,int[] base,boolean visible){
  double x=j%W*.6,y=j/W*561./H;
  int c=a[j];
  if(y>310&&abs(x-238)<55)return 0;
  if(y>250&&y<=310&&abs(x-238)<60)return Audit.hair(c)&&green(c)<117&&!Audit.skin(c)?5:0;
  if(y>127&&y<198&&x>f[n][0]-24&&x<f[n][1]+24){
   double dx=min(abs(x-f[n][0]),abs(x-f[n][1]));
   if(dx<21&&y>f[n][2]-13&&y<f[n][2]+11&&(!at(n,0,x,y)||dx<15))return 0;
   if(y<f[n][2]-5&&at(n,3,x,y)&&Audit.hair(c)&&at(n,0,x,y))return 2;
  }
  if(y>206&&y<269&&abs(x-mid[n])<35&&green(c)<40)return 0;
  if(visible)return 0;
  return group2(n,x,y);}
 static void render(int n,int[] a,int[] bare,int[] part,int[][] layers){
  boolean[] ext=new boolean[N];
  for(int y=0;y<H;y++)for(int dir:new int[]{1,-1}){
   int x=dir==1?0:W-1;
   while(x>=0&&x<W&&green(bare[y*W+x])>=224){ext[y*W+x]=true;x+=dir;}
  }
  int[] nearby=part.clone(),srcIndex=new int[N];
  for(int j=0;j<N;j++)srcIndex[j]=j;
  for(int step=0;step<41;step++){
   int[] next=nearby.clone();
   for(int j=W;j<N-W;j++)if(nearby[j]==0&&ext[j]&&green(a[j])<225){
    int s=nearby[j-W]!=0?j-W:nearby[j+W]!=0?j+W:nearby[j-1]!=0?j-1:nearby[j+1]!=0?j+1:-1;
    if(s>=0){next[j]=nearby[s];srcIndex[j]=srcIndex[s];}
   }
   nearby=next;
  }
  for(int j=0;j<N;j++){
   int k=part[j],x=j%W,y=j/W;double u=x*.6,v=y*561./H;
      if(v<275&&green(a[j])>=224&&(a[j]&255)>=227)continue;
   if(v<275){
    int guide=masks[n][0].a[(int)v*468+(int)u];
        if(green(guide)>=229&&(guide&255)>=232)continue;
    int ix=(int)round((x+.5)*468/W-.5),iy=(int)round((y+.5)*561/H-.5);
    int target=masks[n][0].a[iy*468+ix];
    if(green(target)>=229&&(target&255)>=232)continue;
   }
   if((n==6||n==22||n==12&&u>284||n==27&&v>253)&&v>138&&v<278&&ext[j]&&Audit.skin(a[j])){
    bare[j]=a[j];continue;
   }
   if(n>=29&&n<=31&&v>60&&v<275&&k==0&&Audit.hair(a[j])&&at(n,0,u,v)&&Audit.skin(bare[j])){
    double gap=min(abs(u-f[n][0]),abs(u-f[n][1]));
    if(v<148||v>194||gap>20)k=v<150?2:3;
   }
   if(n==12&&v>303){
    if(v>490&&abs(u-238)>64&&k!=0&&!at(n,0,u,v)&&green(a[j])>97)continue;
    if(k==0&&at(n,0,u,v)&&Audit.hair(a[j])&&abs(u-238)>56)k=abs(u-238)<115?4:5;
    if(!at(n,0,u,v)&&!Audit.hair(a[j])&&ext[j])continue;
   }
   if(k==0){
    if(nearby[j]!=0&&v>105&&v<396&&ext[j]&&green(a[j])<225)     {
      int c=a[srcIndex[j]];
      layers[5][j]=Audit.hair(c)&&green(c)<94?blend(c,0xff353249,.64):0xff353249;
     }
    continue;
   }
   layers[k][j]=a[j];
   if(k==4&&v>170&&v<329&&Audit.skin(bare[j])){layers[k][j]=0;layers[5][j]=a[j];}
      if(v>99&&v<344&&k!=5&&ext[j])layers[5][j]=a[j];
   if(k==5&&v>115&&v<270&&!ext[j]&&!(n==12&&v>225&&at(n,0,u,v)&&Audit.hair(a[j]))&&!(n>=29&&n<=31&&v>225&&at(n,0,u,v)&&Audit.hair(a[j]))){
    if(!at(n,0,u,v)||abs(u-mid[n])<53)layers[5][j]=0;
    else if(abs(u-mid[n])<96&&v<239){layers[5][j]=0;layers[3][j]=a[j];}
   }
         if(v>181&&v<351&&ext[j]&&abs(u-236)>55){
    double line=u<236?152:321;

    double drift=(mid[n]-238)*.19*ease((326-v)/122);
    double width=16*sqrt(ease((v-181)/40));
    if(abs(u-line-drift)<width&&green(a[j])<162)layers[4][j]=a[j];
   }
      if(k==3&&v<180){
    double yaw=(mid[n]-238.5)/51;
    double width=100-39*ease((v-38)/118);
    if(abs(u-236-yaw*mix(12,33,ease((v-20)/110)))<width)layers[2][j]=a[j];
   }
   if(n>=29&&n<=31&&v>224&&v<275&&at(n,0,u,v)&&Audit.hair(a[j])&&Audit.skin(bare[j]))layers[5][j]=a[j];
   if(k==3&&v<152&&ext[j])layers[5][j]=a[j];
   if(k==3&&v>171&&v<220&&abs(u-mid[n])>87&&!ext[j]&&abs(u-236)>81&&!at(n,0,u,v))layers[3][j]=0;
  }
 }
 static void roots(int n,int[] a,int[] bare,int[][] layers){
  // Return detached fragments under the ear to the back layer.
  boolean[] seen=new boolean[N];int[] todo=new int[N];
  for(int j=0;j<N;j++)if(!seen[j]&&layers[3][j]!=0){
   int z=1;todo[0]=j;seen[j]=true;
   for(int b=0;b<z;b++)for(int d:new int[]{1,-1,W,-W}){
    int a0=todo[b]+d;
    if(a0>=0&&a0<N&&!seen[a0]&&layers[3][a0]!=0){seen[a0]=true;todo[z++]=a0;}
   }
   if(z<750&&j/W>255)for(int b=0;b<z;b++){
    int p=todo[b];layers[5][p]=layers[3][p];layers[3][p]=0;
   }
  }
  for(int side:new int[]{-1,1}){
   double dest=side<0?152:321;
   int top=332;
   int anchor=side<0?1:W-2;
   while(anchor>0&&anchor<W-1&&green(bare[top*W+anchor])>=224)anchor-=side;
   double root=anchor*.6+side*4;
   for(int y=300;y<477;y++){
    double v=y*561./H;
    int edge=side<0?1:W-2;
    while(edge>0&&edge<W-1&&green(bare[y*W+edge])>=224)edge-=side;
    double line=mix(root,dest,ease((v-192)/43));
    double radius=10*sqrt(ease((v-183)/20))*(1-ease((v-208)/39));
    for(int x=max(0,(int)((dest-66)/.6));x<min(W,(int)((dest+66)/.6));x++){
     int j=y*W+x;
     double u=x*.6;
     boolean inside=abs(u-line)<radius&&(side*(x-edge)>=0||v>270);
     if(!inside&&v>221&&v<299&&abs(u-dest)<14&&side*(x-edge)>=0&&layers[5][j]!=0&&green(layers[5][j])<135)inside=true;
     if(!inside)continue;
     if(layers[5][j]!=0&&green(layers[5][j])<152)layers[4][j]=layers[5][j];
     else if(layers[3][j]!=0&&green(layers[3][j])<144)layers[4][j]=layers[3][j];
    }
   }
  }
 }
 static void soften(int[] bare,int[][] layers){
  // Keep the visible union and smooth only the allocation between long and rear hair.
  for(int s:new int[]{-1,1}){
   int[] inner=new int[600],outer=new int[600];
   for(int y=278;y<565;y++){
    inner[y]=400;
    for(int z=30;z<221;z++)if(layers[4][y*W+394+s*z]!=0){
     inner[y]=min(inner[y],z);outer[y]=z;
    }
   }
   for(int y=294;y<546;y++){
    double lo=0,hi=0,wt=0;
    for(int b=-16;b<=16;b++){
     double w=17-abs(b);
     if(outer[y+b]>0){lo+=w*inner[y+b];hi+=w*outer[y+b];wt+=w;}

    }
    if(wt==0||hi==0||outer[y]==0)continue;
    lo/=wt;hi/=wt;
    int edge=s<0?1:W-2;
    while(edge>0&&edge<W-1&&green(bare[y*W+edge])>=224)edge-=s;
    for(int z=35;z<204;z++){
     int x=394+s*z,j=y*W+x;
     if(x<0||x>=W)continue;
     boolean contact=abs(x-edge)<=2&&y<375;
     if(layers[4][j]!=0&&(z<lo||z>hi)&&!contact){
      layers[5][j]=layers[4][j];layers[4][j]=0;
     }else if(z>=lo&&z<=hi&&layers[4][j]==0&&layers[5][j]!=0&&s*(x-edge)>=0){
      layers[4][j]=layers[5][j];
     }
    }
   }
  }
 }
 static void retouch(int n,int[] a,int[] bare,int[][] L)throws Exception{
  if(n<25||n>29)return;

    if(n==26){
   int[] original=bare.clone();
   for(int x=0;x<W;x++){
    double u=(x+.5)*468/W;
    if(abs(u-236)<58||abs(u-236)>157)continue;
    int y=480;
    while(y<603&&green(original[y*W+x])>=224)y++;
    if(y>=603)continue;
    double r=abs(u-236); int top=y-(int)round(9*min(1.,min((r-58)/27,(157-r)/19))); if(top==y)continue;
    for(int b=top;b<y+26;b++){
     int j=b*W+x;
     bare[j]=original[(y+(b-top)*26/(y+26-top))*W+x];
     if(b<=y+2&&green(a[j])>115&&r>75)L[5][j]=0;
    }
   }
  }
  String prefix="../turn-hair-imagegen-v4/layers/back/";
  int[] prev=ImageIO.read(new File(prefix+String.format("f%03d.png",3*(n-1)))).getRGB(0,0,W,H,null,0,W);
  int[] next=ImageIO.read(new File(prefix+String.format("f%03d.png",3*(n+1)))).getRGB(0,0,W,H,null,0,W);
  for(int j=0;j<N;j++){
   double u=(j%W+.5)*468/W,v=(j/W+.5)*561/H;
   int c=a[j],q=(int)v*468+(int)u;
   boolean guide=masks[n][0].m[q];
   int ref=masks[n][0].a[q];
   if(v<276&&((green(c)>=224&&(c&255)>=227)||(green(ref)>=229&&(ref&255)>=232)))continue;
   boolean other=L[2][j]!=0||L[3][j]!=0||L[4][j]!=0;
   if((n==26||n==27)&&v>309&&!other&&abs(u-238)<70&&Audit.bow(c)){L[5][j]=0;continue;}
   if(n==26&&v>302&&!other){
    if(!guide&&!Audit.hair(c)&&green(c)>135&&green(bare[j])<222)L[5][j]=0;
    if(guide&&Audit.hair(c)&&abs(u-238)>116&&v<413)L[5][j]=c;
   }
   if(n==27&&v>105&&v<275&&guide&&Audit.hair(c)&&Audit.skin(bare[j])&&!other&&L[5][j]==0){
    if(v>205||v<125)L[5][j]=c;
   }
   if(n==27&&v>300&&v<420&&!other&&green(bare[j])<222&&green(c)>150&&!guide&&!Audit.hair(c))L[5][j]=0;
   // Extend only behind an opaque strand, keeping the visible silhouette fixed.
   if(!other||!guide||!Audit.hair(c)||v<24||v>331||v>113&&v<210&&abs(u-mid[n])<65)continue;
   boolean before=prev[j]!=0,after=next[j]!=0;
   if(before&&after||((n==27||n==28)&&(before||after))){
    int ink=sample(rear,u*rear.getWidth()/468.,v*rear.getHeight()/561.);
    if(L[5][j]==0)L[5][j]=Audit.hair(ink)?blend(c,ink,.6):c;
   }
  }
 }
 static void align(int n,int[] a,int[] bare,int[][] L)throws Exception{
  if(n==22||n==7||n==0||n==30||n==31){rightSleeve(n,a,bare,L);return;}
  if(!Set.of(1,2,3,4,5,8,9,29,11,21,10,20,26,13,14,15,16,17,18,19,23,24,25,27,28).contains(n))return;
  var neck=ImageIO.read(new File((n>=23&&n<=26)?"neck-turn.png":(n==11||n==21)?"chin-left.png":(n==10||n==9)?"neck-left.png":n==1?"neck-start.png":n==29?"neck-final.png":n==28?"neck-return.png":"neck.png"));
  int[] prev=bare.clone();
  for(int x=0;x<W;x++){
   double u=(x+.5)*468/W,r=abs(u-236);
   if(n!=3&&n!=4&&n!=5&&n!=2&&n!=8&&n!=26&&r>58&&r<160){
    int y=480;
    while(y<615&&green(prev[y*W+x])>=224)y++;
    int shift=(int)round((n==27?10:n==24?8:n==16?7:n==15?7:n==17?5:n==11?8:n==21?6:n==10?6:n==29?6:n==1?3:n==9?4:n==28?3:n==25?8:n==23?6:3)*min(1.,min((r-58)/27,(160-r)/19)));
    if(y<615&&shift>0){
     for(int b=y-shift;b<y+32;b++){
      int j=b*W+x;
      bare[j]=prev[(y+(b-y+shift)*32/(32+shift))*W+x];
      if(b<=y+3&&green(a[j])>115&&r>74)L[5][j]=0;
     }
    }
   }
   for(int y=0;y<H;y++){
    int j=y*W+x,c=a[j];double v=(y+.5)*561/H;
    if(n==16&&x>=325&&x<=467&&y>=414&&y<491){
     double w=min(1.,min((491-y)/17.,(y-414)/12.));
     if(y>444-abs(x-395)*.54+3){
      int nc=sample(neck,x*neck.getWidth()/(double)W,y*neck.getHeight()/(double)H);
      bare[j]=blend(bare[j],nc,w);
     }
    }
    if(n>=23&&n<=26&&x>=318&&x<=470&&y>=386&&y<505&&y>409+.4*(x-370)){
     double w=min(1.,min((505-y)/24.,(y-409-.4*(x-370))/12.));
     if(y<472||abs(x-394)<57)
      bare[j]=blend(bare[j],sample(neck,(x+(n>=23&&n<=26?3*min(1.,max(0.,(393-x)/50.)):0))*neck.getWidth()/(double)W,y*neck.getHeight()/(double)H),w);
    }
    if((n>=13&&n<=20||n==1||n==28||n==29)&&n!=16&&x>=318&&x<=470&&y>450-.44*abs(x-395)&&y<471){
     double w=min(1.,min((471-y)/9.,(y-450+.44*abs(x-395))/12.));
     bare[j]=blend(bare[j],sample(neck,(x+(n>=23&&n<=26?3*min(1.,max(0.,(393-x)/50.)):0))*neck.getWidth()/(double)W,y*neck.getHeight()/(double)H),w);
    }
    if((n==10||n==9&&x>=337&&x<455&&Audit.skin(bare[j]))&&x>=319&&x<483&&y>444-.36*(x-340)&&y<483){
     double w=min(1.,min((483-y)/12.,(y-444+.36*(x-340))/12.));
     bare[j]=blend(bare[j],sample(neck,x*neck.getWidth()/(double)W,y*neck.getHeight()/(double)H),w);
    }
    if((n==11||n==21)&&x>=225&&x<=550&&y>=352&&y<486){
     double w=ease((y-352.)/23)*ease((486.-y)/15);
     bare[j]=blend(bare[j],sample(neck,(n==21?W-x+7:x)*neck.getWidth()/(double)W,(n==21?y-3:y-6)*neck.getHeight()/(double)H),w);
    }
    if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
    if((n==11||n==21)&&x>231&&x<540&&y>373&&y<478){
     if(Audit.skin(c)&&Audit.skin(bare[j]))L[5][j]=0;
     if(green(bare[j])>222&&Audit.hair(c))L[5][j]=c;
    }
    if((n==25||n==26)&&v>277&&v<360&&r>40&&Audit.hair(c)&&green(c)<114&&!at(n==25?26:25,0,u,v))L[5][j]=c;

    if(n==26&&v>245&&v<295&&r<58&&Audit.skin(c)&&Audit.skin(bare[j]))L[5][j]=0;
    if((n==26||n==27)&&v>300&&v<402&&r>80&&!Audit.hair(c)&&green(c)>141&&green(bare[j])<222)L[5][j]=0;
    if(n==10&&v>275&&v<324&&r>25&&r<76&&Audit.hair(c)&&green(c)<120)L[5][j]=c;
    if((n>=23&&n<=26||(n>=13&&n<=20||n==1||n==28||n==29)&&n!=16)&&x>=318&&x<=466&&y>415&&y<469){
     // Preserve the visible neck up to the ink contour, behind the front locks.

     if(green(bare[j])>218&&green(c)<228&&(!Audit.skin(c)||n<23||n>26)){
      int dir=x<390?-1:1;
      for(int d=0;d<=18;d++){
       int edge=a[j+d*dir];
       if(Audit.hair(edge)&&green(edge)<103){L[5][j]=edge;break;}
      }
     }
    }
    if(n>=23&&n<=26&&x>319&&x<340&&y>409&&y<467&&Audit.skin(c)&&green(bare[j])>221)bare[j]=c;
    if((n==15||n==17||n>=23&&n<=26||n==18||n==14||n==13||n==19||n==20||n==10||n==1||n==28||n==29)&&v>231&&v<282&&r<43){
     if(Audit.hair(c)&&green(c)<128)L[5][j]=c;
     if(Audit.skin(c)&&Audit.skin(bare[j]))L[5][j]=0;
    }
    if(n>=23&&n<=25&&x>=442&&x<=518&&y>421&&y<468){
     // Back hair starts immediately behind the lower edge of the jaw.
     if(x<464&&y>437&&y>438+.26*(x-450)&&Audit.skin(c)){bare[j]=blend(bare[j],c,min(1.,(x-442)/9.));L[5][j]=0;}
     if(green(bare[j])>140&&!Audit.skin(bare[j])){
      for(int d=0;d<=15;d++){
       int ink=a[j+d*W+min(d,7)];
       if(Audit.hair(ink)&&green(ink)<107){L[5][j]=ink;break;}
      }
     }
    }
    if(n==21&&x>411&&x<455&&y>426&&y<459&&Audit.skin(bare[j]))L[5][j]=0;
    if((n==25||n==26)&&v>265&&v<370&&r>38&&!Audit.hair(c)&&green(c)>146&&at(n==25?26:25,0,u,v)&&L[5][j]!=0){
     if(green(bare[j])<222)L[5][j]=0;
    }
    if((n==21||n==26)&&y>=414&&y<473&&x>424&&x<523&&!Audit.skin(bare[j])&&green(bare[j])>176){
     for(int d=0;d<=22;d++){
      int ink=a[j+d*W+min(d,10)];
      if(Audit.hair(ink)&&green(ink)<112){L[5][j]=ink;break;}
     }
    }
    if(n==26&&x>434&&x<466&&y>437&&y<468&&Audit.skin(c)){
     bare[j]=blend(bare[j],c,ease((x-434)/13.));L[5][j]=0;
    }
    if((n==25||n==26)&&v>115&&v<551&&r>77){
     boolean here=at(n,0,u,v),then=at(51-n,0,u,v);
     if(here&&!then&&Audit.hair(c)&&green(c)<131&&green(bare[j])>=221)L[5][j]=c;
     if(!here&&green(c)>=226&&green(bare[j])>224&&v>275)L[5][j]=0;
    }
    if((n==25||n==26)&&u>285&&v>118&&v<275){
     if(Audit.skin(c)&&Audit.skin(bare[j]))L[5][j]=0;
     if(Audit.hair(c)&&green(c)<115&&at(n,0,u,v)&&!at(51-n,0,u,v))L[5][j]=c;
    }

    if((n==24||n==25||n==26||n==29||n==1||n==9||n==28)&&(x>98&&x<183&&y>279&&y<563||x>586&&x<666&&y>361&&y<547)&&green(bare[j])>=224){
     if(green(c)<220&&(c&255)>green(c)+7)L[5][j]=c;
     if(green(c)>228)L[5][j]=0;
    }
    if((n==25||n==26)&&y>=465&&y<=610&&x>=145&&x<=332&&(x>=296||y>540)){
     if(Audit.hair(c)&&green(c)<135)L[5][j]=c;
     if(!Audit.hair(c)&&green(c)>139&&green(c)<225){
      if(green(bare[j])<222)L[5][j]=0;
     }
    }
    if(n==9&&x>275&&x<340&&y>422&&y<470&&green(bare[j])>207&&!Audit.skin(bare[j])){
     for(int d=0;d<12;d++)if(Audit.hair(a[j+d*(W-1)])){L[5][j]=a[j+d*(W-1)];break;}
    }
    if(n==16&&v>235&&v<278&&r<42&&Audit.hair(c)&&green(c)<128)L[5][j]=c;

   }
  }
  if(n==27||n==24){
   int[] shirt=bare.clone();
   for(int y=576;y<H;y++){
    int x=0;
    while(x<170&&green(shirt[y*W+x])>=224)x++;
    if(x>=170)continue;
    int dx=(int)round((n==24?.58:1)*(10+6*ease((y-610)/120.)-12*ease((y-735)/163.))*ease((y-576)/37.));
    for(int b=x-dx;b<x+65;b++){
     int j=y*W+b;
     bare[j]=shirt[y*W+x+(b-x+dx)*65/(65+dx)];
     if(b<=x+4&&y<665&&!Audit.hair(a[j]))L[5][j]=0;
    }
   }

  }
  rightSleeve(n,a,bare,L);
 }
 static void rightSleeve(int n,int[] a,int[] bare,int[][] L){
  // Isolate the rear strand visible between sleeve and torso from the long side lock.
  if(n>=17&&n<=22||n==7||n==0||n==25||n==26||n==30||n==31||n==1||n==24||n==2||n==23||n==3||n==4||n==5||n==14||n==15||n==16||n==8||n==10||n==9||n==28||n==29){
   for(int y=814;y<H;y++){
    int lo=590,hi=540;
    int start=544;
    for(int x=544;x<=588;x++){
     if(x<588&&(n==8||n==9?green(a[y*W+x])<120:Audit.hair(a[y*W+x])&&green(a[y*W+x])<135))continue;
     if(x>start&&x-start>hi-lo+1&&x>558){lo=start;hi=x-1;}
     start=x+1;
    }
    for(int x=530;x<629;x++){
     int j=y*W+x;
     double limit=(n>=17&&n<=22||n==7||n==0||n==25||n==26||n==30||n==31||n==1||n==24||n==2||n==23||n==3||n==4||n==5)?max(533,560-(y-832)*.42):568-(y-832)*.35; if(n>=17&&n<=22)limit+=7; if(x<limit)continue;
     L[4][j]=0;
     boolean ink=y>=844&&x>=lo&&x<=hi;
     L[5][j]=ink?a[j]:0;
     if(ink){bare[j]=(x==lo||x==hi)?a[j]:0xfff1f6fa;}else{
      double w=ease((y-814)/22.)*ease((629-x)/30.)*ease((x-limit)/8.);
      if(green(bare[j])>222||x>lo-6&&x<hi+6&&y>844)w=1;
      bare[j]=blend(bare[j],a[j],w);
     }
    }
   }
  }
 }
  static void finish(int n,int[] a,int[] bare,int[][] L)throws Exception{
  if(!Set.of(1,2,4,5,8,9,10,14,15,16,28,29).contains(n))return;
  var plate=ImageIO.read(new File("neck-collar.png"));
  for(int j=0;j<N;j++){
   int x=j%W,y=j/W;
   if(n==9&&x>=310&&x<488&&y>=388&&y<540){
    double w=ease((y-442+.42*(x-327))/11.)*ease((540.-y)/10)*ease((x-310.)/19)*ease((488.-x)/19);
    bare[j]=blend(bare[j],sample(plate,x*plate.getWidth()/(double)W,y*plate.getHeight()/(double)H),w);
    if(w>.8&&x>329&&x<465&&y<475){
     if(Audit.skin(bare[j])&&Audit.skin(a[j]))L[5][j]=0;
     else if(Audit.hair(a[j])&&green(a[j])<117&&y>418)L[5][j]=a[j];
    }
   }
   if(y>695&&(x<114||x>683)&&green(bare[j])>196&&L[4][j]==0){
    if(green(a[j])<148&&Audit.hair(a[j])){L[5][j]=a[j];if(n!=4&&n!=5&&n!=14&&n!=9&&n!=10&&n!=15&&n!=16)bare[j]=0xfff1f6fa;}
    if(green(a[j])>=229&&green(bare[j])>222)L[5][j]=0;
   }
   if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0)continue;
   double d=abs(x-400);
   if((n>=28||n==16||n==15||n==14)&&y>695&&d<85+max(0,y-829)*(n==14||n==15||n==16?.19:.39)){
    double w=ease((y-695.)/15)*ease((85+max(0,y-829)*(n==14||n==15||n==16?.19:.39)-d)/11);
    bare[j]=blend(bare[j],a[j],w);
   }
   if((n>=28||n==16)&&y>712&&d>316){
    double w=ease((y-712.)/22)*ease((d-316.)/24);
    bare[j]=blend(bare[j],a[j],w);
   }
  }
 }
  static void hem(int n,int[] a,int[] bare,int[][] L){
  if(n!=8&&(n<17||n>22)&&n!=7&&n!=0&&n!=25&&n!=26&&n!=30&&n!=31&&n!=1&&n!=24&&n!=2&&n!=23&&n!=3&&n!=4&&n!=9&&n!=10&&n!=5&&n!=14)return;
  // Separate the dark rear lock between the left sleeve and bodice.
  for(int y=805;y<H;y++){
   int mid=212+(y-850)/26;
   int left=mid,right=mid;
   while(left>188&&green(a[y*W+left])<127)left--;
   while(right<237&&green(a[y*W+right])<127)right++;
   for(int x=165;x<236;x++){
    int j=y*W+x;
    if(x>217+(y-802)*.20)continue;
    boolean ink=y>=835&&x>left&&x<right&&right-left>4;
    L[4][j]=0;
    L[5][j]=ink?a[j]:0;
    double w=ease((y-805)/23.)*ease((x-165)/19.)*ease((217+(y-802)*.20-x)/6.);
    if(ink)bare[j]=0xfff1f6fa;
    else bare[j]=blend(bare[j],a[j],green(bare[j])>222?1:w);
   }
  }
 }
  static void refine(int n,int[] a,int[] bare,int[][] L){
  if(n!=5&&n!=7&&n!=23&&n!=6&&n!=14&&n!=15)return;
  for(int y=560;y<H;y++)for(int x=0;x<W;x++){
   int j=y*W+x,c=a[j];
   if(n==6){
        double l=218+max(0,y-835)*.11,r=570-max(0,y-835)*.11;
    boolean side=x<l||x>r;
        if(y<645)continue;
    if(y>708&&y<915&&abs(x-395)<64)
     bare[j]=blend(bare[j],c,ease((y-708)/24.)*ease((64-abs(x-395))/14.));
    if(y>=915){L[4][j]=L[5][j]=0;bare[j]=c;continue;}
    if(x>=213&&x<312||x>=480&&x<=586){
     if((y<835||x>227&&x<559)&&(y>=735||abs(x-395)>112)){
      if(green(c)<158&&Audit.hair(c)){L[4][j]=c;L[5][j]=0;continue;}
      if(y>=675&&green(c)>157){L[4][j]=0;continue;} if(y>=675&&x>563&&x<=586&&y<835)continue;
     }
    }
    if(side){
     boolean dark=green(c)<130&&Audit.hair(c);
     boolean outer=(x<113||x>685)&&y>710;
     boolean inner=y>850&&(x>188&&x<225||x>562&&x<591);

          boolean back=(dark||green(c)<179&&outer)&&(outer||inner);
     if(outer&&(x>=83&&x<113||x>685&&x<700)&&green(c)<95&&!Audit.hair(c))back=false;
     double w=ease((y-645.)/44);
     if(x>150&&x<290)w*=ease((l-x)/10.);
     if(x>530&&x<630)w*=ease((x-r)/10.);
     if(inner&&green(bare[j])>222)w=1;
          if(outer&&y>730)w=1;
     if(y>735&&(x<82||x>702)&&green(c)<215)back=true;
     if(inner&&green(c)<110&&x>198&&x<218)back=true;
     if(back)w=1;
     if(w==0)continue;
     L[4][j]=0;L[5][j]=back?c:0;
     bare[j]=back?0xfff1f6fa:blend(bare[j],c,w);
    }else if(L[4][j]==0&&L[5][j]==0&&abs(x-395)<85){
     bare[j]=blend(bare[j],c,ease((y-790)/22.)*ease((85.-abs(x-395))/16));
    }
   }
      if((n==5||n==7||n==14||n==15)&&y>=670&&L[4][j]==0&&L[5][j]==0){
    double r=abs(x-394);
    if(r>229&&r<286)bare[j]=blend(bare[j],c,ease((y-670)/41.)*ease((r-229)/14.)*ease((286-r)/13.));
   }
   if((n==14||n==15)&&y>=740&&y<=919&&(x>=239&&x<=322||x>=476&&x<=544)&&L[5][j]==0){
    boolean strand=green(c)<124&&Audit.hair(c);
    if(strand)L[4][j]=c;
    else if(green(c)>158&&L[4][j]!=0){L[4][j]=0;bare[j]=c;}
   }
  }
 }
  static void sleeveDetail(int n,int[] a,int[] bare,int[][] L){
  if(n!=25&&n!=27)return;
  for(int y=740;y<H;y++)for(int x=0;x<W;x++){
   int j=y*W+x,c=a[j];
   if(n==25){
    if(x>=594&&x<629&&y>=805&&y<902&&green(c)>=229&&(c&255)>=232&&Audit.hair(bare[j])&&L[4][j]==0&&L[5][j]==0){
     bare[j]=c;
    }
    continue;
   }
      if(y>=915){bare[j]=c;L[4][j]=0;L[5][j]=0;continue;}
      if(x<145||x>=650){
    if(y>740&&(x>=76&&x<117||x>=672&&x<710)){
     double w=ease((y-740.)/24.)*ease((x<145?117-x:x-672)/18.);
     if((x>84&&x<692)||green(c)>=220){
      L[5][j]=0;bare[j]=blend(bare[j],c,w);
     }else {L[5][j]=c; if(x<80||x>696)bare[j]=0xfff1f6fa;}
    }
    continue;
   }
      // The long side lock crosses the sleeve mask before curving back inwards.
   boolean lock=x>=551&&x<584&&y<845&&green(c)<144&&Audit.hair(c);
   boolean left=x<230;
   if(!left&&x<550)continue;
   double edge=left?212+Math.max(0,y-824)*.18:574-Math.max(0,y-824)*.22;
   double d=left?edge-x:x-edge;
   if(d<0){if(lock)L[4][j]=c;continue;}
   double w=ease((y-740.)/44)*ease(d/10.)*ease((left?x-145.:650.-x)/22);
   boolean rear=y>855&&y<915&&green(c)<134&&Audit.hair(c)&&((x>192&&x<222)||(x>557&&x<590));
   if(rear){L[4][j]=0;L[5][j]=c;bare[j]=0xfff1f6fa;}
   else if(w>0){
    if(y>865&&(L[5][j]!=0||green(bare[j])>223))w=1;
    L[4][j]=0;L[5][j]=0;bare[j]=blend(bare[j],c,w);
   }
   if(lock)L[4][j]=c;
  }
 }
  static boolean alignedShoulder(int n){return n==9||n==10||n>=19&&n<=21||n==23||n==24||n==28||n==31||n==25||n==29||n==26||n==30||n==16||n==27||n==17||n==18||n==0;}
  static void registerEdges(int n,int[] a,int[] bare,int[][] L){
  if(n==5||n==6||n>=2&&n<=4||n==7||n==8||n==12||n==13||alignedShoulder(n)){
   int[] old=bare.clone();
   for(int x=88;x<=682;x++){
    if(x>289&&x<493)continue;
    for(int y=475;y<709;y++){
     if((n==23||n==0||n>=2&&n<=4)&&(y>=635||y>590&&green(a[y*W+x])>=229))continue;
     int j=y*W+x,c=a[j];
     if(x>=564&&x<=586&&y>=680)continue;
     double taper=ease((x<300?289-x:x-493)/55.)*ease((x<300?x-118:661-x)/96.);
     double lift=(n==5?10:n==6?17:0)*taper*ease((y-524.)/32)*ease((674.-y)/44);
     int dy=(int)lift;
     bare[j]=blend(old[j+dy*W],old[j+(dy+1)*W],lift-dy);
     if(L[4][j]!=0)continue;
     double w=ease((y-475.)/34)*ease((709.-y)/29)*ease((x<300?245-x:x-535)/14.);
     if(w<=0)continue;
     if(n==23||n==0||n>=2&&n<=4)w*=ease((635.-y)/43);
     if((n>=2&&n<=4||n==7||n==8||n==12||n==13||alignedShoulder(n))&&y>=510&&green(c)>150){
     L[5][j]=0;
     bare[j]=blend(old[j],c,w*ease((y-510.)/16));
     continue;
    }
    if((n>=2&&n<=4||n==7||n==8||n==12||n==13||alignedShoulder(n))&&y<579&&green(c)<=150&&Audit.hair(c)){L[5][j]=c;continue;}
     if((Audit.hair(c)&&green(c)<145||green(c)<221&&green(old[j])>227&&y<560)&&y<612){
      L[5][j]=c;

     }else if(green(c)>165||y>=612){
      L[5][j]=0;
      if(y>=535&&green(c)<226)bare[j]=blend(bare[j],c,w*ease((y-535.)/20));
      if(y>=612&&green(c)>=226&&green(bare[j])>225)bare[j]=blend(bare[j],c,w*ease((y-612.)/24)*ease((x<300?x-88:682-x)/18.));
     }
    }
   }
  }
    if(n==22){
   for(int y=475;y<H;y++)for(int x=14;x<=766;x++){
    if(x>253&&x<532)continue;
    int j=y*W+x,c=a[j];
    boolean left=x<300;
    double inside=left?x:780-x;
    boolean between=y>=840&&((x>=193&&x<237)||(x>=555&&x<591));
    boolean outer=inside<109&&y>=678;
    boolean above=y<626&&inside<243;
    if(L[4][j]!=0&&!between&&!outer)continue;
    if(inside>218&&!between&&y>620&&y<835&&green(c)<125&&Audit.hair(c)){
     L[4][j]=c;L[5][j]=0;continue;
    }
    double w=ease((y-475.)/34)*ease((left?254-x:x-531)/18.);
    if(w<=0)continue;
    boolean rear=(between||outer||above)&&(Audit.hair(c)&&green(c)<144||green(c)<218&&green(bare[j])>224||inside<86&&green(c)<225);
    if(rear){
     L[4][j]=0;L[5][j]=c;
     if(between||outer||green(bare[j])>215)bare[j]=0xfff1f6fa;
    }else if(y>534||green(c)>215){
     if(between||outer)L[4][j]=0;
     L[5][j]=0;
     if(inside>220&&!between&&y>621)w*=ease((242.-inside)/18.);
     if((above||outer)&&green(c)>225&&green(bare[j])>225)continue;
     if(inside>218&&y<835&&green(c)<145)continue;
     bare[j]=blend(bare[j],c,w);
    }
   }
  }
  if(n==0||n>=23&&n<=29||n>=5&&n<=8||n==12||n==13||alignedShoulder(n)){
   for(int y=490;y<810;y++)for(int x=286;x<=512;x++){
    int j=y*W+x,c=a[j];
    if(L[4][j]!=0||L[5][j]!=0)continue;
    if((n==22||n==0||n>=5&&n<=8||n==12||n==13||alignedShoulder(n)||n==23||n==24||n==25||n==29)&&Audit.hair(c)&&green(c)<130&&y<562&&(x<324||x>474))continue;
    double w=ease((y-490.)/14)*ease((810.-y)/38)*ease((x-286.)/12)*ease((512.-x)/12);
    bare[j]=blend(bare[j],c,w);
   }
  }
 }
  static void recoverShirt(int n,int[] a,int[] bare,int[][] L)throws Exception {
  var shirt=ImageIO.read(new File(String.format("../turn-hair-imagegen-v21/bare/f%03d.png",n*3)));
  for(int y=475;y<(n==5?709:H);y++)for(int x=0;x<W;x++){
   if(x>289&&x<493)continue;
   int j=y*W+x;
   boolean left=x<300;
   double d=left?x:780-x;
   double shoulder=ease((d-101.)/47)*ease((left?285.-x:x-495.)/48);
   double lift=(n==5?13:10)*shoulder*ease((y-491.)/38)*ease((670.-y)/56);
   double side=ease((153.-d)/42.)*ease((y-573.)/86);
   double dx=(n==5?(left?-2.:4.):(left?1.:0.))*side;
   double w=max(ease((139.-d)/21.),ease((657.-y)/43.));
   if(d>213&&y<834)w=max(w,ease((d-213)/13.)*ease((834.-y)/30));
   w*=ease((left?287.-x:x-495.)/30.);
   if(w<=0)continue;
   int src=sample(shirt,max(0.,min(W-1.01,x+dx)),min(H-1.01,y+lift));
      if(n==22&&left&&d<140&&y>580&&green(a[j])<165&&L[5][j]==0&&L[4][j]==0&&green(bare[j])<227)L[5][j]=bare[j];
   if(L[5][j]==0&&L[4][j]==0){
    if(green(a[j])>=229&&(a[j]&255)>=232){
     if(green(bare[j])<210&&d<190)bare[j]=a[j];
     continue;
    }
    if((n==5&&d<165&&green(a[j])<180&&(green(bare[j])<225||green(src)<180))||(n==22&&green(src)>226&&green(bare[j])<210&&d<155&&y<670&&green(a[j])<150)){
     L[5][j]=bare[j];
    }else continue;
   }
   bare[j]=blend(bare[j],src,w);
  }
 }
  static void sleeveUnderHair(int[] a,int[] bare,int[][] L){
   int[] old=bare.clone();
   for(int y=535;y<910;y++)for(int x=55;x<W-55;x++){
    int d=min(x,W-1-x),j=y*W+x;
    if(d>=(y<615?230:145))continue;
    int ink=0,deep=old[j];
    for(int k=-1;k<=1;k++)for(int h=-1;h<=1;h++){
     int p=old[j+k*W+h];
     if(green(p)<160)ink++;
     if(green(p)<green(deep))deep=p;
    }
    if(green(old[j])<160||green(old[j])>208||ink<1||ink>4)continue;
    if(L[4][j]==0&&L[5][j]==0){
     if(green(a[j])>=170||!Audit.hair(a[j]))continue;
     L[5][j]=old[j];
    }
    bare[j]=blend(old[j],deep,.58);
   }
  }
  static void shoulderGuide(int n,int[] a,int[] bare,int[][] L)throws Exception{
   if(n!=2&&n!=3&&n!=4&&n!=7&&n!=8&&n!=12&&n!=13&&n!=1&&n!=5&&n!=6&&!alignedShoulder(n))return;
   var donor=ImageIO.read(new File(String.format("../turn-hair-imagegen-v21/bare/f%03d.png",n*3)));
   for(int y=476;y<821;y++)for(int x=76;x<703;x++){
    int d=min(x,W-1-x),j=y*W+x,c=a[j];
    if(d>239||L[4][j]!=0)continue;
    if(y<600&&d>104&&d<235&&green(c)<155&&Audit.hair(c)){
     L[5][j]=c;
     if(n!=6&&green(donor.getRGB(x,y))>226)bare[j]=donor.getRGB(x,y);
     continue;
    }
    if(n==23||n<=5||y<590||L[5][j]!=0||d<110||d>217)continue;
    if(green(c)<135&&Audit.hair(c)&&green(bare[j])>221)continue;
    double w=ease((d-110.)/15)*ease((218.-d)/18)*ease((y-590.)/24)*ease((821.-y)/29);
    bare[j]=blend(bare[j],c,w);
   }
   for(int y=480;y<599;y++)for(int x=102;x<678;x++){
    int j=y*W+x,d=min(x,W-1-x),base=donor.getRGB(x,y);
    if(d>=266||green(base)<229)continue;
    if(n>=2&&n<=4||n==12||alignedShoulder(n)){
     if(L[4][j]!=0){bare[j]=base;continue;}
     if(green(a[j])>=229){
      L[5][j]=0;bare[j]=base;
     }else if(Audit.hair(a[j])||green(a[j])<155||y<523||d<181&&y<599||green(base)>=232&&green(a[j])<210||L[5][j]!=0){
      L[5][j]=a[j];bare[j]=base;
     }else bare[j]=a[j];
     continue;
    }
    if(L[4][j]==0&&L[5][j]==0&&green(a[j])<229&&green(bare[j])<238)L[5][j]=bare[j];
    if(L[4][j]!=0||L[5][j]!=0||green(a[j])>228)bare[j]=base;
   }
   if(n>=1&&n<=6||alignedShoulder(n)){
    for(int x=122;x<658;x++){
     int d=min(x,W-1-x);
     if(d<159||d>275)continue;
     int boundary=0;
     for(int y=505;y<598;y++){
      int j=y*W+x;
      if(green(a[j])>=158&&green(a[j])<228&&green(a[j+W])>150&&green(a[j+W])<228&&green(a[j-W])<158){boundary=y;break;}
     }
     if(boundary==0)continue;
     for(int y=boundary-19;y<boundary+24;y++){
      int j=y*W+x;
      if(y<boundary){
       if(L[4][j]==0&&green(a[j])<158)L[5][j]=a[j];
       if(L[4][j]!=0||L[5][j]!=0)bare[j]=donor.getRGB(x,y);
      }else{
       if(green(a[j])<150&&L[4][j]!=0)continue;
       if(green(a[j])<150&&green(donor.getRGB(x,y))>228){L[5][j]=a[j];bare[j]=donor.getRGB(x,y);continue;}
       if(y>boundary+12&&green(a[j])<125)continue;
       L[4][j]=L[5][j]=0;
       bare[j]=blend(bare[j],a[j],ease((boundary+24.-y)/9));
      }
     }
    }
   }
   if(n>=1&&n<=6||alignedShoulder(n))for(int y=476;y<598;y++)for(int x=105;x<675;x++){
    int j=y*W+x,d=min(x,W-1-x),bg=donor.getRGB(x,y);
    if(d>269||green(bg)<232||green(bare[j])>=229)continue;
    if(L[4][j]==0&&L[5][j]==0&&green(a[j])<229)L[5][j]=a[j];
    bare[j]=bg;
   }
   if(n<=6)return;
   for(int y=757;y<H;y++)for(int x=319;x<=473;x++){
    int j=y*W+x;
    if(L[4][j]!=0||L[5][j]!=0)continue;
    double w=ease((y-757.)/16)*ease((x-319.)/24)*ease((473.-x)/24);
    bare[j]=blend(bare[j],a[j],w);
   }
  }
  static void jacketEdge(int n,int[] a,int[] bare,int[][] L){
   if(n!=12&&n!=13)return;
   for(int y=710;y<H;y++)for(int x=534;x<640;x++){
    int j=y*W+x,c=a[j];
    if(L[4][j]!=0)continue;
    double w=ease((x-534.)/22)*ease((640.-x)/25)*ease((y-710.)/65);
    if(w<=0)continue;
    if(y>=832&&x>=550&&x<601&&green(c)<130&&Audit.hair(c)){
     L[5][j]=c;
    }else if(L[5][j]==0||x>=550&&x<606&&y>802){
     if(green(c)>144||x>=568)L[5][j]=0;
     if(L[5][j]==0)bare[j]=blend(bare[j],c,w);
    }
   }
  }
  static void separateSleeve(int n,int[] a,int[] bare,int[][] L)throws Exception{
   if(n!=12&&n!=13)return;
   var donor=ImageIO.read(new File(String.format("../turn-hair-imagegen-v21/bare/f%03d.png",n*3)));
   int peak=n==13?858:856;
   double tip=n==13?571:570;
   for(int y=790;y<H;y++){
    double left=tip-(y-peak)*(y<peak?.315:.27);
    double right=tip+max(0,y-peak)*.167;
    for(int x=545;x<=605;x++){
     int j=y*W+x;
     if(y<=peak+5&&x<left-6&&(L[4][j]!=0||L[5][j]!=0||green(a[j])<150&&Audit.hair(a[j]))){
      if(L[4][j]==0&&L[5][j]==0)L[5][j]=a[j];
      bare[j]=donor.getRGB(x,y);continue;
     }
     if(L[4][j]!=0&&y<peak+5)continue;
     if(y>peak+5&&x>left+1.7&&x<right-1.7&&green(a[j])<125){
      bare[j]=0xfff1f6fa;if(L[4][j]==0)L[5][j]=a[j];continue;
     }
     if(abs(x-left)<7||y>peak&&abs(x-right)<6){
      bare[j]=a[j];L[5][j]=0;
     }
    }
   }
  }
  static void sleeveHighlight(int n,int[] a,int[] bare,int[][] L){
   if(n!=4&&n!=21)return;
   for(int y=729;y<=897;y++)for(int x=587;x<=667;x++){
    int j=y*W+x;
    if(L[4][j]!=0||L[5][j]!=0)continue;
    double w=ease((x-587.)/19)*ease((667.-x)/19)*ease((y-729.)/44)*ease((897.-y)/42);
    bare[j]=blend(bare[j],a[j],w);
   }
  }
  static void outerSleeve(int n,int[] a,int[] bare,int[][] L){
   if(n!=9&&n!=10&&n!=21&&n!=23&&n!=24&&n!=28&&n!=31&&n!=25&&n!=29&&n!=26&&n!=30&&n!=16&&n!=27&&n!=17&&n!=18&&n!=4&&n!=19&&n!=1&&n!=5&&n!=6&&n!=0)return;

   for(int y=583;y<H;y++)for(int side=0;side<2;side++){
    // Fade the inner sleeve correction above the original idle folds.
    int edge=0,run=0;
    for(int d=60;d<=169;d++){
     int x=side==0?d:W-1-d;
     int c=green(a[y*W+x]);
     run=c>=149&&c<229?run+1:0;
     if(run==5){edge=d-5;break;}
    }
    if(edge==0)continue;
    for(int d=0;d<157;d++){
     int x=side==0?d:W-1-d,j=y*W+x,c=a[j];
     if(L[4][j]!=0)continue;
     double w=ease((157.-d)/18)*ease((y-583.)/23);
       if(n==0||n==4)w*=ease((834.-y)/33);
       if(n==1||n==5)w*=ease((654.-y)/36);
       if(n==23)w*=ease((edge+24.-d)/20);
     if(d<edge&&green(c)<245){
      L[5][j]=c;
      bare[j]=0xfff1f6fa;
     }else if(d<edge||y>=605||d<=edge+5){
      L[5][j]=0;
      bare[j]=d<=edge+2?c:blend(bare[j],c,w);
     }
    }
   }
  }
  // Left jacket outline in the reference. Anchors every two rows from y=574 to 600.
  static void shoulderJoin(int n,int[] a,int[] bare,int[][] L){
   int[] anchors=switch(n){

    case 9 -> new int[]{146,142,139,137,135,133,131,130,129,128,126,125,124,123};
    case 10 -> new int[]{159,153,149,145,142,140,137,135,133,131,129,128,127,126};
    case 19 -> new int[]{156,152,148,145,142,140,138,136,135,134,133,132,131,130};
    case 21 -> new int[]{146,142,139,137,135,133,131,130,129,127,126,125,124,123};
    case 23 -> new int[]{149,144,140,137,135,132,130,129,128,126,125,124,123,122};
    case 31 -> new int[]{151,147,144,141,139,136,135,133,132,130,129,127,126,125};
    default -> null;
   };
   if(anchors==null)return;

   for(int y=574;y<600;y++){
    int k=(y-574)/2,edge=(y%2==0)?anchors[k]:(anchors[k]+anchors[k+1])/2;
    int best=edge;
    for(int x=edge-1;x<=edge+1;x++)
     if(green(a[y*W+x])<green(a[y*W+best]))best=x;
    for(int x=111;x<177;x++){
     int j=y*W+x;
     if(x<best){bare[j]=green(a[j])>=245?a[j]:0xfff1f6fa;L[5][j]=green(a[j])<245?a[j]:0;}
     else {bare[j]=a[j];L[5][j]=0;}

    }
   }
  }
  static void restingShoulder(int n,int[] a,int[] bare,int[][] L){
   if(n!=0)return;
   for(int y=476;y<H;y++)for(int x=0;x<W;x++){
    int d=min(x,W-1-x),j=y*W+x;
    if(d>262||L[4][j]!=0||y>=635&&d>119)continue;
    int c=a[j];
    if(y>=635){
     if(green(bare[j])>=229||L[5][j]!=0||green(c)<145&&y>690){
      if(green(c)<229)L[5][j]=c;
      else if(green(bare[j])>=229)L[5][j]=0;
     }
    }else if(green(c)<144&&green(bare[j])>=205&&y<595){
     L[5][j]=c;
    }else if(green(c)>=152&&L[5][j]!=0){
     if(green(c)>=229)L[5][j]=0;
     else L[5][j]=c;
    }
   }
  }
  static void rightJoin(int n,int[] a,int[] bare,int[][] L){
   if(n!=23&&n!=31)return;
   int[] edge=n==23?new int[]{147,143,139,136,134,132,130,128,127,126,125,124,123,122}
                   :new int[]{142,139,136,133,131,130,128,127,125,124,123,122,121,120};
   for(int y=574;y<600;y++){
    int k=(y-574)/2,d=y%2==0?edge[k]:(edge[k]+edge[k+1])/2;
    int center=y*W+W-1-d;
    int best=center;
    for(int j=center-1;j<=center+1;j++)if(green(a[j])<green(a[best]))best=j;
    for(int x=111;x<177;x++){
     int j=y*W+W-1-x;
     if(j>best&&green(a[j])<245){bare[j]=0xfff1f6fa;L[5][j]=a[j];}
     else {bare[j]=a[j];L[5][j]=0;}
    }
   }
  }
  static void shoulderSeam(int n,int[] a,int[] bare,int[][] L){
   if(n!=11&&n!=14&&n!=23&&n!=24&&n!=28&&n!=31&&n!=25&&n!=29&&n!=26&&n!=30&&n!=16&&n!=27&&n!=17&&n!=18&&n!=4&&n!=19&&n!=1&&n!=5&&n!=6&&n!=0)return;
   for(int x=105;x<W-105;x++){
    int d=min(x,W-1-x);
    if(d>245)continue;
    for(int y=513;y<=575;y++){
     int j=y*W+x;
     if(L[4][j]!=0||L[4][j-2*W]!=0)continue;
     if(green(a[j])<158||green(a[j])>=229||green(a[j-W])>=158||green(a[j-2*W])>=130||green(a[j+W])<155)continue;
     for(int k=-1;k<=7;k++){
      int p=j+k*W;
      if(L[4][p]==0){bare[p]=a[p];L[5][p]=0;}
     }
     break;
    }
    if(n==23&&d<177)for(int y=600;y<635;y++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0)continue;
     bare[j]=blend(bare[j],a[j],ease((635.-y)/21)*ease((177.-d)/14));
    }
   }
  }
  static void lowerShirt(int n,int[] a,int[] bare,int[][] L){
   if(n!=11&&n!=14&&n!=22&&n!=23&&n!=24&&n!=28&&n!=25&&n!=29&&n!=26&&n!=30&&n!=16&&n!=27&&n!=17&&n!=18&&n!=19)return;
   for(int y=641;y<H;y++)for(int x=130;x<650;x++){
    int j=y*W+x,d=min(x,W-1-x);
    if(L[4][j]!=0||L[5][j]!=0)continue;
    boolean center=x>316&&x<472;
    if(!center&&(d>221||n==22||n==24||n==28))continue;
    if(!center&&green(a[j])<135&&Audit.hair(a[j])&&green(bare[j])>225)continue;
    double w=center?ease((y-742.)/31)*ease((x-316.)/22)*ease((472.-x)/22)
                   :ease((y-641.)/37)*ease((d-130.)/18)*ease((222.-d)/19);
    bare[j]=blend(bare[j],a[j],w);
   }
  }
  static void rejoin(int n,int[] a,int[] bare,int[][] L){
   if(n==24||n==28||n==25||n==29||n==26||n==30||n==16||n==27||n==17||n==18||n==4||n==19||n==1||n==5||n==6||n==0){
    for(int y=476;y<578;y++)for(int x=104;x<250;x++){
     int j=y*W+x;
     if(x<146+(576-y)*.37&&L[4][j]==0&&green(a[j])<245&&green(bare[j])<229){
      L[5][j]=a[j];bare[j]=0xfff1f6fa;
     }
    }
   }
   // Keep the idle background outside the silhouette, including the shoulder crop margins.
   if(n==27||n==17||n==18||n==4||n==19||n==1||n==5||n==6)for(int y=476;y<H;y++)for(int side=0;side<2;side++){
    int base=bare[y*W+(side==0?0:W-1)];
    for(int d=0;d<175;d++){
     int j=y*W+(side==0?d:W-1-d);
     if(green(a[j])<231||green(bare[j])<231||L[4][j]!=0)break;
     if(L[5][j]!=0&&green(L[5][j])<231)break;
     bare[j]=base;L[5][j]=0;
    }
   }
   if(n==0){
    // Connect both rear panels below the fixed jaw to the collar.
    for(int y=420;y<502;y++)for(int x=311;x<480;x++){
     int j=y*W+x;
     boolean left=x<390;
     double t=ease((y-420.)/14);
     int edge=(int)round(left?339+11*t:450-5*t);
     if(y<466){
      if(left?x>=344+(y-420)*1.62:x<=449-(y-420)*1.6)continue;
      int d=left?x-edge:edge-x;
      if(d<0){
       L[5][j]=a[y*W+(left?min(329,x):max(460,x))];
       bare[j]=0xfff2f6fa;
      }else{
       int skin=bare[y*W+(left?362:433)];
       if(y<434)skin=bare[434*W+(left?362:433)];
       double w=ease((y-433.)/13);
       int tone=blend(skin,a[y*W+(left?max(353,x):min(441,x))],w*.6);
       if(d==0)tone=blend(tone,a[y*W+(left?326:461)],.6);
       tone=blend(tone,a[j],ease((y-455.)/11)*ease((15.-d)/8));
       if(L[5][j]!=0)bare[j]=tone;
       else bare[j]=blend(bare[j],tone,ease((15.-d)/8));
       L[5][j]=0;
      }
     }else if(x<363||x>431){
      double w=ease((left?363.-x:x-431.)/10)*ease((502.-y)/18)*ease((x-311.)/10)*ease((480.-x)/10);
      if(L[5][j]!=0){
       if(green(a[j])>=135&&y<481){bare[j]=a[j];L[5][j]=0;}
       else L[5][j]=blend(L[5][j],a[j],w);
      }
      else bare[j]=blend(bare[j],a[j],w);
     }
    }
   }
   // Close pinholes in the violet highlight only inside an existing long lock.
   if(n==4||n==1||n==5)for(int y=524;y<(n==4?621:674);y++)for(int x=230;x<270;x++){
    int j=y*W+x;
    if(L[4][j]!=0||!Audit.hair(a[j])||green(a[j])>=150)continue;
    int lo=1,hi=1;
    while(lo<=5&&L[4][j-lo]==0)lo++;
    while(hi<=5&&L[4][j+hi]==0)hi++;
    if(lo+hi<=6)L[4][j]=a[j];
   }
   // Track each lower lock from its own silhouette, including the fine fork.
   if(n==0||n==4||n==19||n==1||n==5||n==31||n==6){
    int[] old=L[4].clone();
    for(int y=674;y<=914;y++)for(int x=214;x<=576;x++){
     boolean left=x<390;
     int j=y*W+x,d=left?x:W-1-x;
     if(d>323||L[5][j]!=0||d<max(217,214+(y-788)*.43))continue;
     boolean near=false;
     for(int k=-16;k<=16;k++)if(old[j+k]!=0||old[j+k-10*W]!=0){near=true;break;}
     if(!near)continue;
     int g=green(a[j]);
     // Stop at the garment line where the two tapers converge.
     if(y>860 && (y>(n==0?908:n==4?904:905)||d>(left?(n==19?310:304):(n==19?275:284))))continue;
     if(g<150&&(Audit.hair(a[j])||y>775)){
      L[4][j]=a[j];
     }else if(old[j]!=0&&g>=150){
      L[4][j]=0;
     }
    }
    // Admit new pixels only if they touch a surviving strand.
    boolean[] seen=new boolean[N];
    int[] queue=new int[N];int end=0;
    for(int y=673;y<=915;y++)for(int x=213;x<=577;x++){
     int p=y*W+x;
     if(old[p]!=0&&L[4][p]!=0){seen[p]=true;queue[end++]=p;}
    }
    int[] delta={-1,1,-W,W,-W-1,-W+1,W-1,W+1};
    for(int k=0;k<end;k++)for(int off:delta){
     int p=queue[k]+off;
     if(!seen[p]&&p>=674*W&&p<915*W&&L[4][p]!=0){seen[p]=true;queue[end++]=p;}
    }
    for(int y=674;y<=914;y++)for(int x=214;x<=576;x++){
     int j=y*W+x;
     if(!seen[j]&&old[j]==0)L[4][j]=0;
    }
   }
   // Continue the cheek under the ear without changing the short lock or the chin.
   if(n==19)for(int y=347;y<406;y++){
    int edge=476;
    while(edge<525&&(a[y*W+edge]>>16&255)>=130)edge++;
    if(edge>=525)continue;
    if(y<353)edge=514;
    for(int x=max(470,edge-10);x<=531;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0)continue;
     double w=ease((y-347.)/7)*ease((406.-y)/10)*ease((x-edge+10.)/7);
     int c=blend(L[5][j]!=0?L[5][j]:bare[j],a[j],w);
     if(x>=edge&&w>0)L[5][j]=c;
     else if(x==edge-1&&w>.4&&green(c)<188)L[5][j]=c;
    }
   }
   if(n==0)for(int y=727;y<H;y++)for(int x=594;x<=651;x++){
    int j=y*W+x;
    if(L[4][j]!=0||L[5][j]!=0||green(bare[j])>229)continue;

    double w=ease((y-727.)/52)*ease((x-594.)/13)*ease((651.-x)/19);

    bare[j]=blend(bare[j],a[j],w);
   }

   // Feather the rear lock into the cheek and under the exposed ear.
   if(n==5){
    for(int y=348;y<413;y++)for(int x=257;x<323;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0)continue;
     double w=ease((y-348.)/13)*ease((413.-y)/15)*ease((x-257.)/6)*ease((323.-x)/10);
     if(w==0)continue;
     int c=blend(L[5][j]==0?bare[j]:L[5][j],a[j],w);
     if(green(c)<150&&Audit.hair(a[j]))L[5][j]=c;
    }
    for(int y=326;y<369;y++)for(int x=480;x<524;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0)continue;
     double w=ease((y-326.)/9)*ease((369.-y)/10)*ease((x-480.)/9)*ease((524.-x)/10);
     if(w==0)continue;
     int c=blend(L[5][j]==0?bare[j]:L[5][j],a[j],w);
     if(Audit.hair(a[j])&&green(c)<150)L[5][j]=c;
    }
   }

   // Preserve the chin and follow the sloping shadow beneath it.
   if(n==6)for(int y=417;y<551;y++)for(int x=294;x<500;x++){
    int j=y*W+x;
    if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0)continue;
    double start=x<=340?454:Math.max(417.,454-(x-340)*.39);
    if(x>=421&&y<481){
     if(y<=430)continue;
     int edge=455+(int)round(ease((y-454.)/18));
     if(x>=edge){
      L[5][j]=a[y*W+max(461,x)];
      bare[j]=0xfff2f6fa;
     }else{
      double k=ease((y-430.)/6);
      int shade=a[y*W+min(452,x)];
      if(x==edge-1)shade=blend(shade,a[y*W+462],.7);
      if(L[5][j]!=0)bare[j]=shade;
      else bare[j]=blend(bare[j],shade,k);
      L[5][j]=0;
     }
     continue;
    }
    if(y<432&&x>404)continue;
    if(x<346&&y>=455&&y<480&&green(a[j])<125){
     L[5][j]=a[j];bare[j]=0xfff2f6fa;continue;
    }
    double w=ease((y-start)/5)*ease((551.-y)/16)*ease((x-294.)/14)*ease((500.-x)/14);
    if(w<=0)continue;
    int c=blend(L[5][j]!=0?L[5][j]:bare[j],a[j],w);
    if((c>>16&255)<130&&(x<347||x>450)){
     L[5][j]=c;
     if(y<480&&x<342)bare[j]=0xfff2f6fa;
    }else{
     L[5][j]=0;bare[j]=c;
    }
   }
   if(n==6){
    // Continue the underlying skin beneath the rear locks, with no square cut at the collar.
    for(int y=431;y<=480;y++){
     double right=455+5*(1-ease((y-430.)/19))+ease((y-454.)/20);
     for(int x=452;x<=464;x++){
      int j=y*W+x;
      if(x>=455&&L[5][j]==0&&x>=right-1)L[5][j]=a[y*W+max(x,461)];
      int shade=bare[y*W+452];
      int ink=blend(shade,0xff563d48,.83);
      bare[j]=x<right?blend(shade,ink,ease(x-right+1.25)):blend(ink,0xfff2f6fa,ease(x-right+.3));
     }
     if(y>=455){
      double left=342+(y-455)*.117;
      for(int x=318;x<=347;x++){
       int j=y*W+x;
       int shade=bare[y*W+349],ink=blend(shade,0xff563d48,.85);
       bare[j]=x>left?blend(shade,ink,ease(left-x+1.5)):blend(ink,0xfff2f6fa,ease(left-x+.4));
       if(x<=left&&L[5][j]==0)L[5][j]=a[j];
      }
     }
    }
   }
   if(n==6)for(int y=481;y<=483;y++)for(int x=325;x<344;x++){
    int j=y*W+x;
    if(green(a[j])<120){L[5][j]=a[j];bare[j]=0xfff2f6fa;}
   }
   if(n==31){
    for(int y=684;y<H;y++)for(int x=550;x<=640;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||x<590&&y>845)continue;
     double w=ease((y-684.)/33)*(x<590?ease((845.-y)/23):1)*ease((x-550.)/14)*ease((640.-x)/14);
     bare[j]=blend(bare[j],a[j],w);
    }
    // Refit the exposed outer rear-hair edge only.
    for(int y=180;y<474;y++){
     int base=y*W, step=-1, origin=W-1;
     int d=60;
     while(d<240&&green(a[base+origin+step*d])>=190)d++;
     if(d>=240)continue;
     for(int u=d-6;u<=d+6;u++){
      int j=base+origin+step*u;
      if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<225)continue;
      if(green(a[j])>=229)L[5][j]=0;
      else L[5][j]=a[j];
     }
    }
   }
         if(n==11||n==14){
    // Locate the sloping fabric edge below the rear panel, stopping at the side locks.
    for(int x=137;x<W-137;x++){
     if(min(x,W-x-1)>250)continue;
     for(int y=507;y<604;y++){
      int j=y*W+x;
      if(L[4][j]!=0||green(a[j-W])>=145||green(a[j])<145||green(a[j])>227||green(a[j+W])<154)continue;
      for(int k=-13;k<=142;k++){
       int p=j+W*k;
       if(L[4][p]!=0)continue;
       if(k<0){
        if(green(a[p])<145)L[5][p]=a[p];
       }else{
        if(green(a[p])>228)continue;
        L[5][p]=0;
        bare[p]=blend(bare[p],a[p],ease((143.-k)/27)*ease((min(x,W-1-x)-137.)/13));
       }
      }
      break;
     }
    }
   }
   if(n==31)for(int y=180;y<=465;y++){
    int p=y*W+65;
    while(p<y*W+220&&green(a[p])>=190)p++;
    if(p>=y*W+220)continue;
    for(int j=p-5;j<=p+5;j++){
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<225)continue;
     L[5][j]=green(a[j])>=229?0:a[j];
    }
   }
   if(n==11||n==14||n==31){
    // Follow the visible sleeve seam without extending the locks into the gaps.
    int start=n==31?655:571;
    for(int y=start;y<H;y++)for(int x=90;x<690;x++){
     int j=y*W+x,d=min(x,W-x-1);
     if(L[4][j]!=0||L[5][j]!=0||d>224||n==31&&(x<480||y>823))continue;
     if(green(a[j])<135&&Audit.hair(a[j])&&green(bare[j])>220)continue;
     double w=ease((y-start)/23.)*ease((d-110.)/18)*ease((224.-d)/16);
     if(n==31)w*=ease((823.-y)/23);
     bare[j]=blend(bare[j],a[j],w);
    }
   }
   if(n!=31)return;
   // Follow the existing right jaw edge into the collar without moving the chin.
   for(int y=438;y<512;y++)for(int x=335;x<472;x++){
    int j=y*W+x,c=a[j];
    if(L[4][j]!=0)continue;
    double w=ease((y-449.)/17)*ease((512.-y)/23)*ease((x-335.)/13)*ease((472.-x)/12);
    if(y<465&&x>426){
     int edge=(int)round(441.+12*ease((y-443.)/22));
     if(x>=edge&&x<458){
      if(L[5][j]==0||green(L[5][j])>125)L[5][j]=a[y*W+458];
      bare[j]=0xfff1f6fa;
     }else if(x<edge&&y>=444){
      L[5][j]=0;
      double t=ease((y-444.)/14);
      int shade=blend(bare[y*W+426],a[y*W+min(x,449)],t);
      bare[j]=blend(bare[j],shade,ease((x-426.)/11)*ease((y-444.)/5));
     }
    }else if(w>0){
     if((x<351||x>451)&&Audit.hair(c)&&green(c)<145)L[5][j]=c;
     else if(x>=338&&x<467){
      if(w>.5)L[5][j]=0;
      if(L[5][j]==0)bare[j]=blend(bare[j],c,w);
     }
    }
   }
   // Anchor below the existing jaw. Match the collar at the lower end.
   for(int y=418;y<475;y++){
    int edge=(int)round(449+3*ease((y-418.)/23));
    for(int x=427;x<465;x++){
     int j=y*W+x;
     if(L[4][j]!=0||x<447-(y-418)*1.27)continue;
     if(x>=edge){
      L[5][j]=a[y*W+max(y<435?467:455,x)];
      bare[j]=0xfff1f6fa;
     }else{
      L[5][j]=0;
      int shade=a[max(441,min(461,y+6))*W+min(450,x)];
      double w=ease((x-427.)/10);
      if(y<439)w*=ease((x-446+(y-418)*1.27)/3);
      bare[j]=blend(bare[j],shade,w);
      if(x==edge-1)bare[j]=blend(shade,a[y*W+467],.48);
     }
    }
   }
   for(int y=801;y<H;y++)for(int x=252;x<368;x++){
    int j=y*W+x;
    if(L[4][j]==0&&L[5][j]==0&&green(a[j])>=150)
     bare[j]=blend(bare[j],a[j],ease((y-801.)/18)*ease((x-252.)/18)*ease((368.-x)/18));
   }
   // Keep the short lock fixed and continue the ear shadow under its tip.
   for(int y=346;y<=355;y++)for(int x=506;x<521;x++){
    int j=y*W+x;
    if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0||L[5][j]!=0)continue;
    double t=ease((y-346.)/6)*ease((x-506.)/3)*ease((521.-x)/4);
    bare[j]=blend(bare[j],a[j],t);
   }
   // Preserve the jaw tip. Blend the reference contour into the existing neck.
   for(int y=355;y<=419;y++){
    int row=y*W, edge=447;
    while(edge<515&&L[5][row+edge]==0)edge++;
    if(edge>=515)continue;
    int ref=edge-5;
    while(ref<edge+12&&green(a[row+ref])>=135)ref++;
    double w=ease((y-355.)/7)*ease((419.-y)/20);
    if(ref>=edge+12||w==0)continue;
    double shift=(ref-edge+1)*(1-w);
    for(int x=edge-16;x<=max(edge,ref)+3;x++){
     int j=row+x;
     if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0)continue;
     int sample=x+(int)floor(shift);
     int c=blend(a[row+sample],a[row+sample+1],shift-floor(shift));
     double t=min(1,w*5)*ease((x-edge+16.)/10);
     c=blend(L[5][j]!=0?L[5][j]:bare[j],c,t);
     if(x>=ref-shift-.5)L[5][j]=c;
     else{bare[j]=c;L[5][j]=0;}
    }
   }

  }
  static void refineReturn(int n,int[] a,int[] bare,int[][] L){
   if(n==15){
    // Preserve the transparent ends of the side locks over the sleeve seams.
    for(int y=592;y<H;y++)for(int x=100;x<W-100;x++){
     int j=y*W+x,d=min(x,W-1-x);
     if(d>220||L[4][j]!=0||L[5][j]!=0)continue;
     if(green(a[j])<135&&Audit.hair(a[j])&&green(bare[j])>220)continue;
     double w=ease((y-592.)/28)*ease((d-110.)/20)*ease((220.-d)/16);
     bare[j]=blend(bare[j],a[j],w);
    }
   }
   if(n==30){
    // Follow the contour from the cheek into the neck, clear of the chin.
    for(int y=370;y<469;y++){
     int row=y*W,edge=510;
     while(edge>440&&green(a[row+edge-1])<130)edge--;
     if(edge==510)continue;
     double w=ease((y-370.)/10)*ease((469.-y)/15);
     for(int x=max(400,edge-56);x<edge+12;x++){
      int j=row+x;
      if(L[4][j]!=0||L[3][j]!=0||L[2][j]!=0)continue;
      double t=w*ease((x-max(400,edge-56))/19.)*ease((edge+12.-x)/7);
      double offset=min(7.,min(max(0.,(x-406)*.62),max(0.,(447-x)*.24)))*ease((y-400.)/16)*ease((458.-y)/13);
      int src=j+(int)floor(offset)*W;
      int c=blend(L[5][j]==0?bare[j]:L[5][j],blend(a[src],a[src+W],offset-floor(offset)),t);
      if(x>=edge&&t>.5)L[5][j]=c;
      else if(x<edge&&t>.5){bare[j]=c;L[5][j]=0;}
      else if(L[5][j]==0)bare[j]=c;
      else L[5][j]=c;
     }
    }
   }
   if(n==31){
    // Restore the two exposed eyes together. Keep the temple, bangs and ear untouched.
    for(int y=252;y<322;y++)for(int x=255;x<521;x++){
     int left=x<405?255:427,right=x<405?390:521;
     if(x<=left||x>=right)continue;
     int j=y*W+x;
     double w=ease((y-252.)/14)*ease((322.-y)/12)*ease((x-left)/14.)*ease((right-x)/12.);
     boolean hidden=L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0;
     int sample=hidden?bare[320*W+327]:a[j];
     if(hidden&&x>310)sample=bare[320*W+378];
     if(hidden&&x<283)w*=ease((x-(255+(y-255)*.31))/7.);
     if(y>284&&x<301+(y-284)*.115)sample=bare[320*W+327];
     if(x<316&&y<276&&x<312+(276-y))sample=blend(sample,bare[320*W+327],ease((276.-y)/5));
     if(x>=276&&x<=295&&y>=275&&y<289){
      double line=277+(x-286)*.23;
      double thickness=max(0.,(x-286)*.57);
      sample=blend(bare[320*W+327],a[282*W+301],ease(y-line+1)*ease(line+thickness-y)*ease((x-286.)/4));
     }
     if(x>300&&x<390)w*=1-.14*ease((x-300.)/14)*ease((390.-x)/16);
     bare[j]=blend(bare[j],sample,w);
    }
    for(int y=729;y<842;y++)for(int x=460;x<543;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||green(a[j])<134&&green(bare[j])>220)continue;
     double w=ease((y-729.)/22)*ease((842.-y)/20)*ease((x-460.)/18)*ease((543.-x)/13);
     bare[j]=blend(bare[j],a[j],w);
    }
   }
  }
  static void finish41(int n,int[] a,int[] bare,int[][] L)throws Exception{
   if(n==7){
    // Reconnect the rear panel behind the cheek and collar.
    for(int y=258;y<546;y++)for(int x=232;x<534;x++){

     boolean jaw=x<350&&y>=319&&y<481;
     boolean neck=y>=405&&x>=284&&x<499;
     if(!jaw&&!neck)continue;
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
     int c=a[j];
     boolean rear=green(c)<126&&Audit.hair(c);
     if(rear){L[5][j]=c;continue;}
     if(L[5][j]!=0){L[5][j]=0;bare[j]=c;continue;}
     if(y>=421&&x>=295&&x<475){
      double w=.68*ease((y-421.)/22)*ease((546.-y)/21)*ease((x-295.)/19)*ease((475.-x)/19);
      bare[j]=blend(bare[j],c,w);
     }
    }
    // Follow the outside of the rear hair, leaving isolated strands open.
    for(int y=123;y<478;y++){
     int row=y*W;
     for(int d=1;d<=2;d++){
      int x=d==1?105:674,step=d==1?1:-1;
      while(x>=105&&x<=674&&green(a[row+x])>=185)x+=step;
      if(x<105||x>674||x>241&&x<534)continue;
      for(int k=-7;k<=5;k++){
       int j=row+x+step*k;
       if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<227)continue;
       L[5][j]=green(a[j])>=229?0:a[j];
      }
     }
    }
   }
   if(n==30){
    // Transfer the reference curvature while anchoring the chin tip.
    for(int y=394;y<469;y++)for(int x=359;x<451;x++){
     int j=y*W+x;
     if(L[5][j]!=0)continue;
     double dx=(12+2*ease((x-359.)/38))*ease((446.-x)/50);
     double dy=-.35*ease((433.-x)/37);
     double w=ease((x-398.)/13)*ease((451.-x)/14)*ease((y-394.)/18)*ease((469.-y)/12);
     int s=j+(int)floor(dx)+W*(int)floor(dy);
     double f=dx-floor(dx);
     int c=blend(blend(a[s],a[s+1],f),blend(a[s+W],a[s+W+1],f),dy-floor(dy));
     bare[j]=blend(bare[j],c,w);
    }
   }
   if(n==31){
    // Limit corrections to existing colour residuals on visible eye pixels.
    int[] end=Region40.pixels("composite/f000.png"),ref=Region40.pixels("full/f096.png");
    int[] prev=Region40.pixels("composite/f090.png"),src=Region40.pixels("full/f090.png");
    for(int y=259;y<319;y++)for(int x=300;x<518;x++){
     int j=y*W+x;
     if(x>=385&&x<427||x<310&&y<275||L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0)continue;
     int rgb=0xff000000;
     for(int bit=0;bit<=16;bit+=8){
      int v=(bare[j]>>>bit)&255,r=(a[j]>>>bit)&255;
      int p=((prev[j]>>>bit)&255)-((src[j]>>>bit)&255);
      int q=((end[j]>>>bit)&255)-((ref[j]>>>bit)&255);
      int d=v-r;
      int target=max(min(0,d),min(max(0,d),max(min(p,q),min(max(p,q),0))));
      int next=v+(int)round(.80*(target-d)*ease((y-259.)/6)*ease((319.-y)/6));
      rgb|=next<<bit;
     }
     bare[j]=rgb;
    }
   }
  }
  static void finish42(int n,int[] a,int[] bare,int[][] L)throws Exception{
   if(n==11){
    // Register the two outer rear-hair edges without bridging the loose strand.
    for(int y=97;y<475;y++)for(int step:new int[]{1,-1}){
     int x=step==1?115:664;
     while(x>=115&&x<=664&&green(a[y*W+x])>=185)x+=step;
     if(x<115||x>664||x>246&&x<532)continue;
     for(int k=-6;k<=5;k++){
      int j=y*W+x+step*k;
      if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<227)continue;
      L[5][j]=green(a[j])>=229?0:a[j];
     }
    }
    // The rear panel ends at the shoulder. Carry the fabric outline through the join.
    for(int y=540;y<674;y++)for(int x=85;x<235;x++){
     int j=y*W+x;
     if(L[4][j]!=0)continue;
     int c=a[j];
     boolean rear=y<586-(x-127)*.38&&x>=126&&green(c)<228;
     if(rear){L[5][j]=c;bare[j]=0xfff2f6fa;}
     else{
      double w=ease((632.-y)/18)*ease((x-85.)/12)*ease((x-107+(y-592)*.24)/9.)*ease((235.-x)/13)*ease((y-540.)/15);
      if(L[5][j]!=0){L[5][j]=0;w=1;}
      bare[j]=blend(bare[j],c,w);
     }
    }
    // Taper the registration offset before the lower panel. Keep its gap open.
    for(int y=614;y<727;y++){
     int row=y*W;
     double shift=(7.45+3.15*ease((y-667.)/59))*ease((y-614.)/83);
     for(int x=72;x<138;x++){
      int j=row+x;
      double w=ease((727.-y)/44)*ease((138.-x)/19)*ease((x-93+(y-614)*.16)/9.);
      double pos=x-shift;
      int p=row+(int)floor(pos);
      int c=blend(a[p],a[p+1],pos-floor(pos));
      if(L[5][j]==0)bare[j]=blend(bare[j],c,w);
     }
    }
    for(int y=451;y<550;y++)for(int x=292;x<486;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
     if(green(a[j])<126&&Audit.hair(a[j])){L[5][j]=a[j];continue;}
     if(L[5][j]!=0){L[5][j]=0;bare[j]=a[j];continue;}
     double t=ease((y-451.)/18)*ease((550.-y)/25)*ease((x-305.)/20)*ease((486.-x)/24);
     bare[j]=blend(bare[j],a[j],t);
    }
   }
   if(n==8){
    // The dark neck shadow belongs to the exposed neck up to the collar.
    for(int y=436;y<520;y++)for(int x=424;x<471;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
     double w=ease((y-436.)/15)*ease((520.-y)/20)*ease((x-424.)/12)*ease((471.-x)/8);
     if(green(a[j])<125&&x>=457&&y<471){L[5][j]=a[j];continue;}
     if(L[5][j]!=0){
      if(w<.5||green(a[j])<125)continue;
      L[5][j]=0;w=1;
     }
     bare[j]=blend(bare[j],a[j],w);
    }
    // Continue the rear panel behind the lower jaw.
    for(int y=408;y<472;y++)for(int x=267;x<351;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
     if(green(a[j])<125&&Audit.hair(a[j]))L[5][j]=a[j];
     if(x>=302&&x<=338&&y>=444&&y<455&&green(bare[j])>224&&L[5][j]==0)bare[j]=a[j];
    }
   }
   if(n==8||n==31){
    // Continue the shadow across the neck below the existing jaw.
    int left=n==8?345:344,right=n==8?459:448;
    int[] end=Region40.pixels("composite/f000.png"),guide=Region40.pixels("full/f000.png");
    for(int y=392;y<506;y++)for(int x=left;x<right;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0)continue;
     double start=n==8?447-.48*(x-345):448-.55*abs(x-414);
     double w=ease((y-392.)/15)*ease((y-start)/12)*ease((506.-y)/18)*ease((x-left)/11.)*ease((right-x)/9.);
     if(green(a[j])<=130||green(bare[j])<=115)continue;
     if(n==8){bare[j]=blend(bare[j],a[j],.88*w);continue;}
     // Stop at the idle colour residual if the shadow is already continuous.
     int rgb=0xff000000;
     for(int bit=0;bit<=16;bit+=8){
      int v=(bare[j]>>>bit)&255, r=(a[j]>>>bit)&255;
      int q=((end[j]>>>bit)&255)-((guide[j]>>>bit)&255);
      int target=r+max(min(0,v-r),min(max(0,v-r),q));
      rgb|=(v+(int)round(.82*w*(target-v)+.10*w*(r-target)))<<bit;
     }
     bare[j]=rgb;
    }
   }
   if(n==31){
    // Preserve the alpha of both locks. Match the visible fabric in the slit.
    for(int y=752;y<807;y++)for(int x=521;x<=542;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||green(a[j])<141)continue;
     bare[j]=blend(bare[j],a[j],ease((y-752.)/15)*ease((807.-y)/10));
    }
   }
  }
  static void finish43(int n,int[] a,int[] bare,int[][] L)throws Exception{
   if(n==5){
    for(int y=106;y<498;y++)for(int step:new int[]{1,-1}){
     int x=step==1?95:684;
     while(x>=95&&x<=684&&green(a[y*W+x])>=185)x+=step;
     if(x<95||x>684||x>251&&x<525)continue;
     for(int k=-7;k<=7;k++){
      int j=y*W+x+step*k;
      if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<227)continue;
      L[5][j]=green(a[j])>=229?0:a[j];
     }
    }
    // Keep the approved jaw line. Continue its neighbouring hair into background pinholes.
    for(int y=368;y<496;y++)for(int x=261;x<496;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0)continue;
     if(green(bare[j])<225||green(a[j])>=127||!Audit.hair(a[j]))continue;
     if(L[5][j-1]!=0||L[5][j+1]!=0||L[5][j+W]!=0||L[5][j-W]!=0)L[5][j]=a[j];
    }
    // Keep the tips separate. Align the exposed folds behind each tip.
    for(int y=692;y<H;y++)for(int x=150;x<630;x++){
     int j=y*W+x,d=min(x,W-1-x);
     if(d>298||L[4][j]!=0||L[5][j]!=0)continue;
     if(d>205&&green(a[j])<134&&Audit.hair(a[j]))continue;
     double w=ease((y-692.)/35)*ease((d-150.)/17)*ease((298.-d)/23);
     w*=.53+.47*ease((d-196.)/26);
     bare[j]=blend(bare[j],a[j],w);
    }
    // Match the two isolated outer strands, including the light background between them.
    for(int y=186;y<381;y++)for(int x=127;x<221;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<225)continue;
     L[5][j]=green(a[j])>=229?0:a[j];
    }
   }
   if(n==11){
    // Blend below the existing contour; never carry the neighbouring jaw line onto the skin.
    for(int y=405;y<504;y++)for(int x=338;x<459;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0)continue;
     if(green(a[j])<155||green(bare[j])<155)continue;
     double w=ease((x-338.)/15)*ease((459.-x)/14)*ease((y-451.+.44*(x-338))/13)*ease((504.-y)/13);
     bare[j]=blend(bare[j],a[j],w*2/3);
    }
   }
   if(n==31){
    // Follow the sleeve fold below the left tip without changing the long hair.
    for(int y=852;y<H;y++)for(int x=219;x<262;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||green(a[j])<134&&green(bare[j])>225)continue;
     double w=ease((y-852.)/33)*ease((x-219.)/10)*ease((262.-x)/9);
     bare[j]=blend(bare[j],a[j],w);
    }
   }
  }
  static void finish44(int n,int[] a,int[] bare,int[][] L){
   if(n==23){
    // Retain the background between the outer strand and the main rear panel.
    for(int y=101;y<488;y++)for(int x=99;x<681;x++){
     if(x>245&&x<539)continue;
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<227)continue;
     L[5][j]=green(a[j])>=229?0:a[j];
    }
    for(int y=863;y<H;y++)for(int x=232;x<305;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||green(a[j])<132)continue;
     bare[j]=blend(bare[j],a[j],ease((y-863.)/25)*ease((x-232.)/14)*ease((305.-x)/16));
    }
    // Continue the shading below the rear panel, preserving all strand masks.
    for(int y=768;y<H;y++)for(int x=599;x<697;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||green(a[j])<134&&green(bare[j])>221)continue;
     double w=ease((y-768.)/30)*ease((x-599.)/25)*ease((697.-x)/17);
     bare[j]=blend(bare[j],a[j],w);
    }
    // Move the existing bare cheek edge as a unit, retaining its antialiasing under the lock.
    int[] original=bare.clone();
    double[] offsets=new double[H];
    for(int y=301;y<445;y++){
     int edge=557,old=557;
     while(edge>486&&green(a[y*W+edge-1])<135)edge--;
     while(old>478&&green(original[y*W+old-1])>=220)old--;
     if(edge>486&&edge<557&&old>478&&old<557)offsets[y]=max(0,min(9,edge+1-old));
    }
    for(int y=308;y<438;y++){
     int row=y*W,edge=557,old=557;
     while(edge>486&&green(a[row+edge-1])<135)edge--;
     while(old>478&&green(original[row+old-1])>=220)old--;
     if(edge<=486||edge>=557||old<=478||old>=557)continue;
     double w=ease((y-308.)/17)*ease((438.-y)/17);
     double move=0;
     for(int k=-6;k<=6;k++)move+=w*(7-abs(k))*offsets[y+k]/49;
     for(int x=old-16;x<max(old+12,edge+7);x++){
      int j=row+x;
      double source=x-move*ease((x-old+16.)/10);
      int k=row+(int)floor(source);
      bare[j]=blend(original[k],original[k+1],source-floor(source));
      if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
      if(x>=edge&&green(a[j])<135)L[5][j]=a[j];
      else if(x<edge&&w>.5)L[5][j]=0;
     }
    }
    for(int y=330;y<478;y++)for(int x=241;x<514;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0)continue;
     if(green(bare[j])>=225&&green(a[j])<128&&Audit.hair(a[j]))L[5][j]=a[j];
    }
   }
   if(n==4){
    // Restore the visible right sleeve fold without moving the overlying strands.
    for(int y=715;y<856;y++)for(int x=437;x<554;x++){
     int j=y*W+x;
     if(L[4][j]!=0||L[5][j]!=0||x<559&&green(a[j])<138)continue;
     double w=ease((y-715.)/24)*ease((856.-y)/24)*ease((x-437.)/22)*ease((554.-x)/16);
     bare[j]=blend(bare[j],a[j],.72*w);
    }
   }
   if(n==31){
    // Continue both shirt edges beside the hanging hair towards the fixed idle pose.
    for(int y=645;y<851;y++)for(int x=192;x<552;x++){
     int j=y*W+x;
     if(x>298&&x<501||L[4][j]!=0||L[5][j]!=0||green(a[j])<138)continue;
     double w=ease((y-645.)/20)*ease((851.-y)/19);
     w*=x<300?ease((x-192.)/21)*ease((298.-x)/19):ease((x-501.)/13)*ease((552.-x)/12)*ease((729.-y)/26);
     bare[j]=blend(bare[j],a[j],w);
    }
   }
  }
  static void finish45(int n,int[] a,int[] bare,int[][] L){
   if(n==2){
    // Match the outer rear panels and the isolated lock at the left temple.
    for(int y=101;y<514;y++)for(int x=95;x<685;x++){
     if(x>232&&x<549)continue;
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||green(bare[j])<227)continue;
     L[5][j]=green(a[j])>=229?0:a[j];
    }
    // Rejoin the neck edges below the jaw. Preserve the face, ears and collar outline.
    for(int y=403;y<492;y++)for(int x=305;x<464;x++){
     int j=y*W+x;
     if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0)continue;
     double start=Math.max(409.,455.-.61*abs(x-384));
     if(y<start)continue;
     if(green(a[j])<128&&Audit.hair(a[j])){
      L[5][j]=a[j];continue;
     }
     if(L[5][j]!=0&&green(a[j])>147){bare[j]=a[j];L[5][j]=0;}
     if(L[5][j]==0&&green(a[j])>145){
      double t=ease((y-start)/12)*ease((492.-y)/16);
      bare[j]=blend(bare[j],a[j],t);
     }
    }
   }
   if(n==23){
    // Feather only light spill on exposed skin. Preserve both the ink and all hair masks.
    for(int y=319;y<434;y++){
     int row=y*W,edge=557;
     while(edge>479&&green(a[row+edge-1])<135)edge--;
     for(int x=edge-12;x<edge;x++){
      int j=row+x;
      if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0||!Audit.skin(a[j]))continue;
      double t=ease((green(bare[j])-green(a[j])-2.)/9)*ease((x-edge+12.)/6);
      bare[j]=blend(bare[j],a[j],t);
     }
    }
   }
   if(n==31){
    // Restore fractional edge coverage along the right crown. Keep the part and apex fixed.
    for(int y=25;y<114;y++){
     int row=y*W,edge=607;
     while(edge>460&&green(a[row+edge])>=195)edge--;
     if(edge<=460)continue;
     for(int x=edge-3;x<=edge+2;x++){
      int j=row+x;
      if(L[3][j]!=0||L[4][j]!=0||L[5][j]!=0||green(bare[j])<227)continue;
      if(L[2][j]!=0||L[2][j-1]!=0||L[2][j-W]!=0)L[2][j]=green(a[j])>=229?0:a[j];
     }
    }
   }
  }
 static void finish46(int n,int[] a,int[] bare,int[][] L){
  if(n==1){
   for(int y=365;y<510;y++)for(int x=300;x<524;x++){
    int j=y*W+x;
    if(L[2][j]!=0||L[3][j]!=0||L[4][j]!=0||L[5][j]!=0||Audit.hair(a[j]))continue;
    double t=ease((y-365.)/30)*ease((510.-y)/18)*ease((x-300.)/25)*ease((524.-x)/22);
    t*=Math.max(ease((abs(x-389)-34.)/30),ease((y-396.)/25));
    bare[j]=blend(bare[j],a[j],t);
   }
  }
  if(n==13||n==14||n==15||n==4||n==20){
   for(int y=288;y<465;y++)for(int x=200;x<570;x++){
    int j=y*W+x;
    if(L[2][j]!=0||L[4][j]!=0)continue;
    double t=ease((y-288.)/18)*ease((465.-y)/14);
    if(y<347)t*=Math.max(ease((y-317.)/30),ease((abs(x-382)-111.)/21));
    if(n!=4&&n!=20)t*=Math.max(ease((abs(x-381)-41.)/37),ease((y-396.)/24));
    if(t==0)continue;
    // Keep the antialiased tip on the movable lock, off the skin.
    if(n==15&&x>335)continue;
    if(n==4||n==20){
     double center=n==4?366:417;
     t*=Math.max(ease((abs(x-center)-29.)/31),ease((y-389.)/18));
     t*=ease((x-224.)/20)*ease((548.-x)/20);
     if(t==0)continue;
    }
    if(y>=319&&y<363&&((x>262&&x<315)||(x>461&&x<505))&&green(a[j])<191
       &&(Audit.hair(a[j-W])||Audit.hair(a[j-1])||Audit.hair(a[j+1])||Audit.hair(a[j]))){
     L[3][j]=a[j];continue;
    }
    if(Audit.hair(a[j])){
     if(L[3][j]!=0)L[3][j]=blend(L[3][j],a[j],t);
     else if(L[5][j]!=0)L[5][j]=blend(L[5][j],a[j],t);
     else if(t>.5){
      if(y<361&&x>258&&x<492)L[3][j]=a[j];else L[5][j]=a[j];
     }
    }else if(L[3][j]!=0||L[5][j]!=0){
     if(t>.5){L[3][j]=L[5][j]=0;bare[j]=a[j];}
    }else{
     if(y<365&&x>252&&x<510){
      for(int dy=-4;dy<=4;dy++)for(int dx=-4;dx<=4;dx++)
       if(Audit.hair(a[j+dy*W+dx]))t=Math.min(t,ease((Math.hypot(dx,dy)-1)/3));
     }
     bare[j]=blend(bare[j],a[j],t);
    }
   }
  }
  if(n==30){
   for(int y=25;y<319;y++)for(int x=120;x<669;x++){
    if(x>=320&&x<=458)continue;
    int j=y*W+x;
    if(L[3][j]!=0||L[4][j]!=0||L[5][j]!=0||green(bare[j])<227)continue;
    if(green(a[j])<100&&green(a[j-2])<100&&green(a[j+2])<100)continue;
    if(L[2][j]!=0||L[2][j-1]!=0||L[2][j+1]!=0||L[2][j+W]!=0)L[2][j]=green(a[j])>=229?0:a[j];
   }
  }
 }
 static void finish47(int n,int[] a,int[] bare,int[][] L){
  if(n==1){
   for(int y=695;y<H;y++)for(int x=348;x<443;x++){
    int j=y*W+x;
    if((L[2][j]|L[3][j]|L[4][j]|L[5][j])!=0)continue;
    double t=Math.max(.22*ease((y-695.)/40)*ease((x-348.)/24)*ease((443.-x)/24),ease((16.-Math.hypot(x-400,Math.min(abs(y-753),abs(y-862))))/6));
    bare[j]=blend(bare[j],a[j],t);
   }
  }
  if(n==8||n==9){
   for(int y=229;y<440;y++)for(int x=135;x<273;x++){
    int j=y*W+x;
    if(L[4][j]!=0)continue;
    if(x<214&&green(bare[j])>222){
     int k=L[2][j]!=0?2:L[3][j]!=0?3:L[5][j]!=0?5:(y<302?2:3);
     L[k][j]=green(a[j])>=229?0:a[j];
     continue;
    }
    if(x<214||y<292||(y<312&&x>253))continue;
    double t=ease((440.-y)/19)*ease((y-291.)/21)*ease((273.-x)/16);
    if(t==0)continue;
    int k=L[2][j]!=0?2:L[3][j]!=0?3:L[5][j]!=0?5:0;
    if(Audit.hair(a[j])){
     if(k!=0)L[k][j]=blend(L[k][j],a[j],t);
     else if(t>.5)L[(x<265&&y<360)?3:5][j]=a[j];
    }else if(k!=0){
     if(t>.5){L[2][j]=L[3][j]=L[5][j]=0;bare[j]=a[j];}
    }else{
     if(y<380){
      for(int dy=-3;dy<=3;dy++)for(int dx=-3;dx<=3;dx++)
       if(Audit.hair(a[j+dy*W+dx]))t=Math.min(t,ease((Math.hypot(dx,dy)-1)/2));
     }
     bare[j]=blend(bare[j],a[j],t);
    }
   }
  }
 }
 static void finish48(int n,int[] a,int[] bare,int[][] L){
  if(n==9||n==10){
   for(int y=295;y<424;y++)for(int x=218;x<277;x++){
    int j=y*W+x;
    double t=ease((y-295.)/13)*ease((424.-y)/16)*ease((277.-x)/17);
    if(t<=0)continue;
    int k=L[2][j]!=0?2:L[3][j]!=0?3:L[4][j]!=0?4:L[5][j]!=0?5:0;
    if(Audit.hair(a[j])){
     if(k!=0)L[k][j]=blend(L[k][j],a[j],t);
     else if(t>.5)L[y<360?3:5][j]=a[j];
    }else if(k!=0&&t>.5){
     L[2][j]=L[3][j]=L[4][j]=L[5][j]=0;
     bare[j]=a[j];
    }else if(k==0){
     if(y<361&&green(a[j])<188&&(Audit.hair(a[j-1])||Audit.hair(a[j-W])))L[3][j]=a[j];
     else bare[j]=blend(bare[j],a[j],t);
    }
   }
  }
  if(n==2||n==16||n==8){
   int x0=n==2?570:n==16?199:66,x1=n==2?744:n==16?336:190;
   int y0=n==2?490:n==16?510:821,y1=n==2?747:n==16?655:933;
   for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){
    int j=y*W+x;
    if((L[2][j]|L[3][j]|L[4][j]|L[5][j])!=0)continue;
    if(n==16&&Audit.hair(a[j])&&green(a[j])<151&&x>226&&x<281){L[4][j]=a[j];continue;}
    double t=ease((y-y0)/24.)*ease((x-x0)/20.)*ease((x1-x)/20.)*(y1==933?1:ease((y1-y)/22.));
    bare[j]=blend(bare[j],a[j],t);
   }
  }
 }
 static int[] box49(int n){
  return switch(n){
   case 3 -> new int[]{570,490,744,747};
   case 5 -> new int[]{241,312,471,476};
   case 11 -> new int[]{287,507,490,681};
   case 17 -> new int[]{330,453,505,580};
   case 19 -> new int[]{245,444,532,562};
   case 24 -> new int[]{239,235,393,473};
   default -> null;
  };
 }
 static boolean in49(int n,int x,int y){
  int[] b=box49(n);return b!=null&&x>=b[0]&&x<b[2]&&y>=b[1]&&y<b[3];
 }
 static void finish49(int n,int[] a,int[] bare,int[][] L){
  int[] b=box49(n);if(b==null)return;
  int[] src=n==24?bare.clone():null;
  for(int y=b[1];y<b[3];y++)for(int x=b[0];x<b[2];x++){
   int j=y*W+x;
   if(L[2][j]!=0)continue;
   double t=ease((y-b[1])/19.)*ease((x-b[0])/17.)*ease((b[2]-x)/17.)*(b[3]==H?1:ease((b[3]-y)/18.));
   int k=L[3][j]!=0?3:L[4][j]!=0?4:L[5][j]!=0?5:0;
   if(n!=5&&n!=24){
    if(n==11)t*=ease((x-287.)/38)*ease((490.-x)/38);
    if((n==17||n==19)&&Audit.hair(a[j])&&green(a[j])<93)continue;
    if(k==0)bare[j]=blend(bare[j],a[j],t);
    continue;
   }
   if(n==24){
    double u=ease((x-239.)/22)*ease((385.-x)/44)*ease((y-235.)/31)*ease((473.-y)/107);
    int sx=x+(int)round(20*u),sy=y+(int)round(7*u);
    bare[j]=src[sy*W+sx];
    t*=max(ease((335.-x)/17),ease((y-301.)/21))*ease((430.-y)/18);
    if(y>356&&x<341&&k!=0&&Audit.hair(a[j]))continue;
   }
   if(n==24&&k==0&&y>267&&y<419&&x>299&&x<386&&(x<349||y>305)){
    boolean edge=false;
    for(int dy=-3;dy<=3&&!edge;dy++)for(int dx=-3;dx<=3;dx++)
     if(Audit.hair(a[j+dy*W+dx])){edge=true;break;}
    if(edge&&(green(a[j])<200||Audit.hair(a[j]))){
     L[3][j]=a[j];continue;
    }
   }
   if(n==5)t*=max(ease((y-393.)/19),ease((abs(x-342.)-39)/29));
   if(t<=0)continue;
   if(y<374&&green(a[j])<194&&(Audit.hair(a[j-W])||Audit.hair(a[j-1])||Audit.hair(a[j+1]))&&k==0){
    L[3][j]=a[j];continue;
   }
   if(Audit.hair(a[j])){
    if(k!=0)L[k][j]=blend(L[k][j],a[j],t);
    else if(t>.5)L[(y<363&&x>268&&x<455)?3:5][j]=a[j];
   }else if(k!=0){
    if(t>.5){
     L[3][j]=L[4][j]=L[5][j]=0;
     if(n==24&&x>299&&y>267&&y<419&&green(a[j])<197&&(Audit.hair(a[j-1])||Audit.hair(a[j+1])))L[3][j]=a[j];
     else bare[j]=a[j];
    }
   }else bare[j]=blend(bare[j],a[j],t);
  }
 }
 static int[] box50(int n){
  return switch(n){
   case 4 -> new int[]{245,444,532,562};
   case 12 -> new int[]{208,144,514,453};
   case 18 -> new int[]{222,171,544,481};
   case 24 -> new int[]{236,235,560,518};
   default -> null;
  };
 }
 static boolean in50(int n,int x,int y){
  int[] r=box50(n);return r!=null&&x>=r[0]&&x<r[2]&&y>=r[1]&&y<r[3];
 }
 static void finish50(int n,int[] a,int[] bare,int[][] L,int[] src){
  int[] r=box50(n);if(r==null)return;
  for(int y=r[1];y<r[3];y++)for(int x=r[0];x<r[2];x++){
   int j=y*W+x;
   int k=L[2][j]!=0?2:L[3][j]!=0?3:L[4][j]!=0?4:L[5][j]!=0?5:0;
   double t=ease((y-r[1])/24.)*ease((x-r[0])/20.)*ease((r[2]-x)/20.)*ease((r[3]-y)/22.);
   if(n==4||n==18){
    if(n==18){
     t*=ease((y-303.)/20)*max(ease((abs(x-408)-36.)/28),ease((y-392.)/15));
     if(k==2||k==4||t==0)continue;
     if(Audit.hair(a[j])||(y<378&&green(a[j])<190&&(Audit.hair(a[j-1])||Audit.hair(a[j+1])))){
      if(k!=0)L[k][j]=blend(L[k][j],a[j],t);
      else if(t>.5)L[y<362?3:5][j]=a[j];
     }else if(k==0)bare[j]=blend(bare[j],a[j],t);
     else if(t>.5&&(Audit.skin(a[j])||y>358)){L[3][j]=L[5][j]=0;bare[j]=a[j];}
     continue;
    }
    if(k==0&&!(Audit.hair(a[j])&&green(a[j])<100))bare[j]=blend(bare[j],a[j],t);
   }else if(n==12){
    if(k==4)continue;
    if(y>313&&y<365&&x>250&&x<316&&green(a[j])<199&&(Audit.hair(a[j-1])||Audit.hair(a[j-W])||Audit.hair(a[j+1]))){
     L[3][j]=a[j];continue;
    }
    boolean fringe=y<302&&x>=310&&x<=428;
    boolean side=y>303&&x<332;
    if(!fringe&&!side)continue;
    if(side)t*=ease((y-303.)/17)*ease((332.-x)/24);
    if(fringe)t*=ease((302.-y)/13)*ease((x-310.)/14)*ease((428.-x)/14);
    if(t==0)continue;
    if(Audit.hair(a[j])){
     if(k!=0)L[k][j]=blend(L[k][j],a[j],t);
     else if(t>.5&&(!fringe||x>=351||y<232))L[fringe?2:y<363?3:5][j]=a[j];
    }else if(k!=0&&t>.5&&Audit.skin(a[j])){
     L[2][j]=L[3][j]=L[5][j]=0;bare[j]=a[j];
    }else if(k==0&&side&&Audit.skin(a[j])&&green(a[j])>=199)bare[j]=blend(bare[j],a[j],t);
   }else{
    if(x<395&&y<472){
     double u=ease((x-236.)/29)*ease((395.-x)/59)*ease((y-235.)/32)*ease((472.-y)/119);
     int dx=(int)(20*u),dy=(int)(7*u),s=j+dy*W+dx;
     int skin=blend(blend(src[s],src[s+1],20*u-dx),blend(src[s+W],src[s+W+1],20*u-dx),7*u-dy);
     double join=ease((x-293.)/15)*ease((y-249.)/18)*ease((395.-x)/29)*ease((472.-y)/44);
     if(y<305)join*=ease((352.-x)/16);
     if(x>347)join*=ease((y-305.)/16);
     if(join>0){
      if(k==0&&y<430&&x<386){
       boolean edge=false;
       for(int d=-5;d<=5;d++)if(Audit.hair(a[j+d])||Audit.hair(a[j+d*W]))edge=true;
       if(edge&&abs(green(bare[j])-green(skin))>6)L[3][j]=bare[j];
       else if(x<311&&y<357)join*=ease((x-292.)/19);
      }
      bare[j]=blend(bare[j],skin,join);
     }
    }
    if(y>=350&&y<421&&x>301&&x<377&&k==0&&Audit.hair(a[j]))L[3][j]=a[j];
    if(y>360&&x>=328&&k==0&&L[3][j]==0&&!Audit.hair(a[j])){
     double w=t*ease((y-360.)/17)*ease((x-328.)/19)*max(ease((y-393.)/19),ease((463.-x)/56));
     bare[j]=blend(bare[j],a[j],w);
    }
    if(x>=300&&x<390&&y>=347&&y<473){
     double u=ease((x-300.)/16)*ease((473.-y)/119);
     double ax=20*u*ease((367.-x)/39),ay=u*(3+4*ease((367.-x)/39));
     int dx=(int)ax,dy=(int)ay,s=j+dy*W+dx;
     int nativeSkin=blend(blend(src[s],src[s+1],ax-dx),blend(src[s+W],src[s+W+1],ax-dx),ay-dy);
     double w=ease((y-347.)/15)*ease((390.-x)/21)*ease((x-300.)/14);
     bare[j]=blend(bare[j],nativeSkin,w);
     if(k==0&&y<426&&x>307&&x<383){
      boolean rim=false;
      for(int d=-3;d<=3;d++)if(Audit.hair(a[j+d])||Audit.hair(a[j+d*W]))rim=true;
      if(rim&&green(a[j])<192)L[3][j]=a[j];
     }
    }
    // Carry the underside of the jaw through the lock and keep the ink on the face.
    if(x>=360&&x<=401&&y>=382&&y<431&&!Audit.hair(a[j])&&L[3][j]==0){
     bare[j]=blend(bare[j],a[j],ease((x-360.)/6)*ease((y-382.)/6));
    }
    if(x>=372&&x<=392&&y>=342&&y<367&&green(src[j])>green(bare[j])+15){
     if(k==0)L[3][j]=bare[j];
     bare[j]=src[j];
    }
    if(y>404&&y<428&&x>=342&&x<364&&L[3][j]!=0)bare[j]=src[j];
    if(x>=450&&x<560&&y>=325&&y<449){
     int edge=562;
     while(edge>445&&green(a[y*W+edge])<148)edge--;
     if(x>=edge-24&&edge>445){
       if(x<edge-8){if((L[2][j]|L[3][j]|L[4][j]|L[5][j])==0)bare[j]=blend(bare[j],a[j],ease((x-edge+24.)/16)*ease((y-325.)/18));continue;}
      if(x<=edge+2){L[2][j]=L[4][j]=L[5][j]=L[3][j]=0;bare[j]=a[j];}
      else {if((L[2][j]|L[4][j]|L[3][j])==0)L[5][j]=a[j];bare[j]=src[y*W+600];}
     }
    }
   }
  }
 }
 static int[][] edits51(int n){
  return switch(n){
   case 12 -> new int[][]{{245,444,532,562}};
   case 13 -> new int[][]{{80,810,214,933},{304,164,448,308}};
   case 17 -> new int[][]{{220,302,565,472},{161,708,302,900}};
   case 28 -> new int[][]{{220,302,565,472}};
   case 23,25 -> new int[][]{{353,293,566,487}};
   default -> new int[0][];
  };
 }
 static boolean in51(int n,int x,int y){
  for(int[] r:edits51(n))if(x>=r[0]&&x<r[2]&&y>=r[1]&&y<r[3])return true;
  return false;
 }
 static void finish51(int n,int[] a,int[] bare,int[][] L){
  for(int[] r:edits51(n))for(int y=r[1];y<r[3];y++)for(int x=r[0];x<r[2];x++){
   int j=y*W+x;
   int k=L[2][j]!=0?2:L[3][j]!=0?3:L[4][j]!=0?4:L[5][j]!=0?5:0;
   double t=ease((y-r[1])/24.)*ease((x-r[0])/20.)*ease((r[2]-x)/20.)*(r[3]==H?1:ease((r[3]-y)/22.));
   if(n==12){
    if(k==0&&!(Audit.hair(a[j])&&green(a[j])<93))bare[j]=blend(bare[j],a[j],t);
   }else if(y>700){
    if(n==13)t*=.78;
    if(n==17){if(k==0&&green(a[j])>=93)bare[j]=blend(bare[j],a[j],t*ease((260.-x)/25));continue;}
    if(k==0&&(x>119||!(Audit.hair(a[j])&&green(a[j])<93)))bare[j]=blend(bare[j],a[j],t);
   }else if(n==13){
    if(k!=2&&k!=0)continue;
    if(k==2){
     if(Audit.hair(a[j]))L[2][j]=blend(L[2][j],a[j],t);
     else if(t>.5&&Audit.skin(a[j])){L[2][j]=0;bare[j]=a[j];}
    }else if(x>345&&x<425&&t>.5&&(Audit.hair(a[j])||(green(a[j])<184&&Audit.hair(a[j-W]))))L[2][j]=a[j];
   }else{
    boolean right=n==23||n==25;
    if(n==25&&x>=453&&y>=313&&y<450){
     int edge=566;
     while(edge>450&&green(a[y*W+edge])<148)edge--;
     if(edge>450&&x>=edge-33&&x<=edge+15){
      if(x<edge-8){
       if(k==0)bare[j]=blend(bare[j],a[j],max(ease((x-edge+17.)/9)*ease((y-313.)/14),t*ease((y-384.)/25)*ease((x-363.)/25)));
       continue;
      }
      if(x<=edge+2){L[2][j]=L[3][j]=L[4][j]=L[5][j]=0;bare[j]=a[j];}
      else if(k==0||k==5){L[5][j]=a[j];bare[j]=bare[y*W+600];}
      continue;
     }
    }
    if(k==2||(!right&&k==4))continue;
    if(n==17)t*=ease((383.-y)/21);
    if(n==28&&x>456&&y>354&&y<400&&k==0&&!Audit.hair(a[j])){bare[j]=blend(bare[j],a[j],t*ease((x-456.)/22));continue;}
    if(n==23&&k!=0)continue;
    if(right)t*=ease((y-384.)/25)*ease((x-363.)/25);
    else t*=max(ease((abs(x-(n==17?417:436))-29.)/23),ease((y-387.)/15));
    if(t<=0)continue;
    if(Audit.hair(a[j])||(y<(right?422:368)&&green(a[j])<197&&(Audit.hair(a[j-1])||Audit.hair(a[j+1])||Audit.hair(a[j-W])))){
     if(k!=0&&k!=4)L[k][j]=blend(L[k][j],a[j],t);
     else if(k==0&&t>.5)L[y<364||right&&x<381?3:5][j]=a[j];
    }else if(k==0){
     if(right&&x<380&&y<423){
      for(int d=-3;d<=3;d++)if(Audit.hair(a[j+d])||Audit.hair(a[j+d*W]))t=0;
     }
     bare[j]=blend(bare[j],a[j],t);
    }
    else if(t>.5&&(Audit.skin(a[j])||y>356)){L[3][j]=L[4][j]=L[5][j]=0;bare[j]=a[j];}
   }
  }
 }
 static boolean in52(int n,int x,int y){return (n==6||n==26||n==29)&&y>=251&&y<463&&x>=195&&x<574;}
 static void finish52(int n,int[] a,int[] bare,int[][] L){
  if(n!=6&&n!=26&&n!=29)return;
  for(int y=251;y<463;y++)for(int x=195;x<574;x++){
   int j=y*W+x;
   int k=L[2][j]!=0?2:L[3][j]!=0?3:L[4][j]!=0?4:L[5][j]!=0?5:0;
   if(n==6&&x>=433&&x<483&&y>=300&&y<416&&k==0&&Audit.hair(a[j])&&green(a[j])<105){
    L[3][j]=a[j];continue;
   }
   if(n==6&&x>=300&&x<351&&y<321){
    if(k==2&&Audit.hair(a[j]))L[2][j]=a[j];
    if(k==0&&Audit.hair(a[j])&&x>302&&y<311)L[2][j]=a[j];
    continue;
   }
   if(n==6&&y>=290&&y<372&&(x<284||x>397&&x<465)){
    double t=ease((y-290.)/21)*ease((372.-y)/14);
    if(k==3||k==2)L[k][j]=blend(L[k][j],a[j],t);
    else if(k==0&&t>.5&&Audit.hair(a[j])&&y>317&&x<280)L[3][j]=a[j];
    continue;
   }
   if(n==6||x!=195)continue;
   double w=ease((y-(n==26?315.:358.))/17)*ease(((n==26?441.:430.)-y)/16);
   if(w<=0)continue;
   int row=y*W,edge=567;
   while(edge>420&&green(a[row+edge])<147)edge--;
   if(edge<=420||edge>=561)continue;
   if(w<.03)continue;
   int orig=edge;
   for(int u=edge-11;u<=edge+9;u++)if(green(bare[row+u])<green(bare[row+orig]))orig=u;
   if(green(bare[row+orig])>187)continue;
   double target=orig+w*(edge+1.2-orig);
   for(int u=edge-18;u<=edge+11;u++){
    int h=row+u;
    boolean hidden=L[2][h]!=0||L[3][h]!=0||L[4][h]!=0;
    double dx=u-target;
    if(dx<=-2){if(!hidden)bare[h]=blend(bare[h],a[h],w*ease((u-edge+18.)/8));}
    else if(dx<=2)bare[h]=blend(dx<0?a[row+edge-3]:bare[row+600],0xff62434a,ease((2-Math.abs(dx))/1.45));
    else bare[h]=bare[row+600];
    if(hidden)continue; if(dx< -0.8)L[5][h]=0;
    else if(w>=.999&&u<=edge+6)L[5][h]=a[h];
    else if(u<=edge+6)L[5][h]=blend(a[row+edge-2],a[row+Math.max(edge+1,(int)Math.round(edge+1+dx))],ease((dx+.8)/1.2));
   }
  }
 }

 public static void main(String[] args)throws Exception{
  rear=ImageIO.read(new File("rear.png"));near=ImageIO.read(new File("near.png"));turns=ImageIO.read(new File("turns.png"));head=ImageIO.read(new File("base.png"));
  for(int i=0;i<33;i++){
   String name=String.format("f%03d.png",i*3);
   var p=masks[i];p[0]=new Audit.Pic("../turn-hair-v1/full/"+name,0);
   for(int k=1;k<=6;k++)p[k]=new Audit.Pic(v1+Audit.dirs[k].substring(3)+"/"+name,k);
   mid[i]=p[0].mid();
   f[i]=new double[]{p[0].L.x(),p[0].R.x(),(p[0].L.y()+p[0].R.y())*.5,p[0].rib.x(),p[0].rib.y()};
  }
  try(var log=new PrintWriter("stack.csv")){
   log.println("frame,bangs,short,long,back,changesVsGuide,stackRGBDiff");
   for(int i=0;i<=32;i++){
    int n=i==32?0:i;
    String file=String.format("f%03d",i*3);if(args.length>0&&!Set.of(6,26,29).contains(i))continue;
    var src=ImageIO.read(new File("../turn-hair-v1/full/"+file+".png"));int[] a=src.getRGB(0,0,W,H,null,0,W);
    int[] bare=baseLayer(n),part=new int[N];int[][] layers=new int[6][N];int[] count=new int[6];
    var old=ImageIO.read(new File("../turn-hair-v1/layers/visible/"+file+".png"));
    for(int j=0;j<N;j++){
     int x=j%W,y=j/W;double u=x*.6,v=y*561./H;
     int k=region(n,j,a,bare,(old.getRGB(x,y)>>>24)!=0);
     part[j]=k;count[k]++;
    }
    render(n,a,bare,part,layers);roots(n,a,bare,layers);soften(bare,layers);retouch(n,a,bare,layers);align(n,a,bare,layers);finish(n,a,bare,layers);hem(n,a,bare,layers);refine(n,a,bare,layers);sleeveDetail(n,a,bare,layers);registerEdges(n,a,bare,layers);if(n==5||n==22)recoverShirt(n,a,bare,layers);if(n==22)sleeveUnderHair(a,bare,layers);shoulderGuide(n,a,bare,layers);jacketEdge(n,a,bare,layers);separateSleeve(n,a,bare,layers);sleeveHighlight(n,a,bare,layers);outerSleeve(n,a,bare,layers);shoulderJoin(n,a,bare,layers);restingShoulder(n,a,bare,layers);rightJoin(n,a,bare,layers);shoulderSeam(n,a,bare,layers);lowerShirt(n,a,bare,layers);rejoin(n,a,bare,layers);refineReturn(n,a,bare,layers);finish41(n,a,bare,layers);finish42(n,a,bare,layers);finish43(n,a,bare,layers);finish44(n,a,bare,layers);finish45(n,a,bare,layers);finish46(n,a,bare,layers);finish47(n,a,bare,layers);finish48(n,a,bare,layers);int[] clean=n==24?bare.clone():null;finish49(n,a,bare,layers);finish50(n,a,bare,layers,clean);finish51(n,a,bare,layers);finish52(n,a,bare,layers);save("full",file,a);save("bare",file,bare);
    for(int k=2;k<=5;k++){save("layers/"+parts[k],file,layers[k]);
     var solo=bare.clone();for(int j=0;j<N;j++)if(layers[k][j]!=0)solo[j]=layers[k][j];save(parts[k],file,solo);}
    int[] stack=ImageIO.read(new File("bare/"+file+".png")).getRGB(0,0,W,H,null,0,W);
    for(int k=5;k>=2;k--){var layer=ImageIO.read(new File("layers/"+parts[k]+"/"+file+".png")).getRGB(0,0,W,H,null,0,W);
     for(int j=0;j<N;j++)if(layer[j]!=0)stack[j]=layer[j];}
    save("composite",file,stack);int errors=0;for(int j=0;j<N;j++)if(stack[j]!=a[j])errors++;
    for(int k=2;k<=5;k++){count[k]=0;for(int c:layers[k])if(c!=0)count[k]++;}
    log.printf("%d,%d,%d,%d,%d,%d,%d%n",i*3,count[2],count[3],count[4],count[5],Arrays.equals(a,ImageIO.read(new File("full/"+file+".png")).getRGB(0,0,W,H,null,0,W))?0:1,errors);
   }
  }
 }
}
