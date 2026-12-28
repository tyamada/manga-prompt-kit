package fresh;
import java.io.*;import java.util.*;import java.nio.file.*;import java.awt.image.*;import javax.imageio.*;import static java.lang.Math.*;
class Skin45 extends Audit{
 static int X=228,Y=146,w=324,h=316;
 static double sat(double a){return max(0,min(1,a));}
 static int mix(int a,int b,double t){int q=0;for(int k=0;k<24;k+=8)q|=(int)round((a>>k&255)*(1-t)+(b>>k&255)*t)<<k;return q;}
 static boolean flesh(int c){int r=c>>16&255,g=c>>8&255,b=c&255;return r>177&&r>b+12&&g>b+1;}
 static boolean light(int c){return flesh(c)&&(c>>16&255)>230&&(c>>8&255)>184;}
 static double[] blur(double[] a,double s){int r=(int)ceil(s*2.7);double[] b=new double[a.length],c=b.clone(),k=new double[2*r+1];double sum=0;
 for(int i=-r;i<=r;i++)sum+=k[i+r]=exp(-i*i/(2*s*s));for(int i=0;i<k.length;i++)k[i]/=sum;
 for(int y=112;y<482;y++)for(int x=205;x<576;x++){int j=y*W+x;for(int i=-r;i<=r;i++)b[j]+=a[j+i]*k[r+i];}
 for(int y=130;y<464;y++)for(int x=210;x<570;x++){int j=y*W+x;for(int i=-r;i<=r;i++)c[j]+=b[j+i*W]*k[r+i];}return c;}
 static BufferedImage make(int i,File dir)throws Exception{
 var src=ImageIO.read(new File(System.getProperty("prior").replace("-r45","-r44"),"ZoomHair"+(398+i)+".png"));
 var row=Files.readAllLines(new File(dir,"frames.csv").toPath()).get(i+1).split(",");
 var art=ImageIO.read(new File(dir,"../v1-turn-r13/hair-art/"+row[2]+"-plain.png"));
 int[] v=src.getRGB(0,0,W,500,null,0,W);boolean[] b=new boolean[v.length],o=b.clone();
 double[] f=new double[v.length],m=f.clone(),skin=f.clone();
 for(int j=0;j<v.length;j++){int c=v[j];b[j]=hair(c);o[j]=hair(art.getRGB(j%W,j/W));m[j]=b[j]||((c>>16&255)<171&&(c&255)>(c>>8&255)&&!flesh(c))?1:0;skin[j]=flesh(c)?1:0;f[j]=light(c)?1:0;}
 var hair=blur(m,2.85);var cheek=blur(f,3.6);var body=blur(skin,2.85);
 double[] raw=new double[W],jaw=raw.clone();
 for(int x=210;x<570;x++){
 for(int y=i==95&&x>=358&&x<=443?416:cheek[407*W+x]>.67?407:369;y<=455;y++)if(cheek[y*W+x]<.49){raw[x]=y;break;}if(raw[x]==0)raw[x]=455;}
 for(int x=X;x<X+w;x++){double sum=0;for(int k=-17;k<=17;k++){double wt=exp(-k*k/82.);jaw[x]+=raw[x+k]*wt;sum+=wt;}jaw[x]/=sum;
 if(jaw[x]>425)jaw[x]+=2.5*sat((jaw[x]-425)/16);}
 // Pull the lower contour toward the nearby original only where both silhouettes agree.
 for(int x=X+2;x<X+w-2;x++)if(jaw[x]>396){
 int low=(int)round(jaw[x]),cnt=0;double shift=0;
 for(int u=x-6;u<=x+6;u++)for(int y=low-8;y<=low+8;y++)
 if(flesh(art.getRGB(u,y-2))&&!light(art.getRGB(u,y))&&!light(art.getRGB(u,y+1))){shift+=y-jaw[x];cnt++;break;}
 if(cnt>=7)jaw[x]+=max(-.8,min(.8,.14*shift/cnt));}
 boolean[] protect=new boolean[v.length];for(int y=221;y<322;y++)for(int x=235;x<548;x++){
 int j=y*W+x,r=v[j]>>16&255,g=v[j]>>8&255,bl=v[j]&255;
 if((y>=262&&((r<45&&bl<48)||(bl>140&&bl>g+26)||(bl>218&&abs(r-bl)<18)))||(y<259&&g<105&&bl<g+5&&body[j]>.34)){
 for(int u=-6;u<=6;u++)for(int t=-6;t<=6;t++)if(t*t+u*u<=(y>=262?36:9))protect[j+W*t+u]=true;}}
 var img=new BufferedImage(w,h,2);
 for(int y=Y;y<Y+h;y++)for(int x=X;x<X+w;x++){
 int j=y*W+x;boolean bottom=y>384;
 double cover=min(sat(min(x-X,X+w-1-x)/12.),sat(min(y-Y,Y+h-1-y)/9.));
 if(protect[j]||cover==0||(v[j]>>>24)<130)continue;
 double a=bottom?cheek[j]:body[j],q=hair[j];
 if(bottom&&(abs(y-jaw[x])>13||jaw[x]<388))continue;
 if(!bottom&&(a<.008||a>.992||(!bottom&&(q<.008||q+a<.46))))continue;
 if(y>278&&y<318&&(hair[j]<.14||q+a<.74))continue;

 double d=bottom?a-.5:(a-q)*.5;
 double width=bottom?8.8:5.4;
 double z=bottom?(jaw[x]-y-.55)/sqrt(1+pow((jaw[x+1]-jaw[x-1])/2,2)):d*width;
 if(bottom&&x>X+1&&x<X+w-2&&z>0&&y<jaw[x]-4&&light(v[j]))continue;
 double alpha=cover*sat((.49-abs(d))*(bottom?7:6));
 if(!bottom&&y>278&&y<315&&q<.33)alpha*=.65;
 if(bottom)alpha=cover*sat((jaw[x]-388)/14.)*sat((13-abs(y-jaw[x]))/5.);
 int outside=0,inside=0;double wi=0,wo=0;
 for(int dy=-9;dy<=9;dy+=2)for(int dx=-9;dx<=9;dx+=2){
 int u=j+dy*W+dx,c=v[u];double weight=1./(18+dx*dx+dy*dy);
 if(light(c)){inside=mix(inside,c,weight/(wi+weight));wi+=weight;}
 if((bottom?!light(c)&&((c>>16&255)<226):b[u])&&(c>>>24)>160){outside=mix(outside,c,weight/(wo+weight));wo+=weight;}}
 if(wi==0||wo==0)continue;
 if(flags(b,j)!=0&&flags(o,j)!=0&&!b[j]&&((v[j]>>16&255)>145||skin(v[j])))alpha=0;
 if(!bottom&&b[j]&&o[j]&&z>0&&q>.32&&y>310)alpha*=.2;
 if(y>317&&y<374&&b[j]){
 for(int p=-9;p<=9;p++)for(int k=-1;k<=1;k++)if(flags(b,j+p+k*p*W)!=0&&flags(o,j+p+k*p*W)!=0){alpha=0;break;}}
 if((i<4||i>92)&&y<321)alpha*=min(i,96-i)*.22;
 if(y>221&&y<260&&body[j]>.33&&q<.3&&hair[j-5*W]<.1)alpha*=.08;

 if(bottom&&z<0&&y>jaw[x]+1){
 int sample=v[min(464,(int)jaw[x]+11)*W+x];
 if(!light(sample))outside=mix(outside,sample,.72);
 if(light(sample)&&x>345&&x<435)outside=0xe2b29e;
 }
 if(!bottom&&q<.14&&body[j]<.6)continue;
 int rgb=mix(outside,inside,sat(.5+z*.86));
 double ink=bottom?.89*exp(-pow(z/.92,2)):.53*exp(-pow(z/.80,2));
 rgb=mix(rgb,bottom?0x482f37:0x231f34,ink);
 img.setRGB(x-X,y-Y,((int)round(255*alpha)<<24)|rgb);
 }
 // Reconstruct the coverage at the fringe, leaving natural openings and facial features alone.
 int[] prev=img.getRGB(0,0,w,h,null,0,w);
 for(int y=Y+4;y<380;y++)for(int x=X+4;x<X+w-4;x++){
 int j=x+y*W,l=x-X+(y-Y)*w;
 if((v[j]>>>24)<242||protect[j]||hair[j]<.05||body[j]<.04||flags(b,j)!=0&&flags(o,j)!=0)continue;
 if(y>317&&b[j])continue;
 if(b[j]){boolean keep=false;for(int p=-9;p<=9;p++)for(int k=-1;k<=1;k++)if(flags(b,j+p+k*p*W)!=0&&flags(o,j+p+k*p*W)!=0)keep=true;if(keep)continue;}
 if(y>263&&y<319&&hair[j]<.32)continue;
 if(y>224&&y<262&&body[j]>.3&&hair[j-6*W]<.12)continue;
 int rgb=0;double weight=0;
 for(int u=-2;u<=2;u++)for(int t=-2;t<=2;t++){
 int a=prev[l+t*w+u],c=mix(v[j+t*W+u],a,(a>>>24)/255.);
 double wt=(3-abs(u))*(3-abs(t));rgb=mix(rgb,c,wt/(weight+wt));weight+=wt;}
 int at=prev[l],mix=mix(v[j],at,(at>>>24)/255.);
 int color=mix(mix,rgb,.80);
 if(y>317&&hair(color)&&!b[j])continue;
 img.setRGB(x-X,y-Y,0xff000000|color);
 }
 return img;}
 public static void main(String[]args)throws Exception{
 for(int i:new int[]{95}){var im=ImageIO.read(new File(System.getProperty("prior").replace("-r45","-r44"),"ZoomHair"+(398+i)+".png"));var g=im.createGraphics();var layer=make(i,new File(args[0]));ImageIO.write(layer,"png",new File("layer"+i+".png"));g.drawImage(layer,X,Y,null);g.dispose();ImageIO.write(im.getSubimage(200,100,380,380),"png",new File("sample"+i+".png"));}}
}
