import java.awt.*;import java.awt.image.*;import java.io.*;import java.nio.file.*;import java.util.*;import javax.imageio.*;
class Draw {
 record V(double x,double y,double z){
 V add(V v){return new V(x+v.x,y+v.y,z+v.z);}
 V sub(V v){return add(v.m(-1));}
 V m(double k){return new V(x*k,y*k,z*k);}
 double dot(V v){return x*v.x+y*v.y+z*v.z;}
 V cross(V v){return new V(y*v.z-z*v.y,z*v.x-x*v.z,x*v.y-y*v.x);}
 V u(){return m(1/Math.sqrt(dot(this)));}
 }
 static V X=new V(1,0,0),Y=new V(0,1,0),Z=new V(0,0,1);
 static int W=1184,H=1586,S=0xfff9d7c9,F=0xfffad8ce,G=0xffdbe0ec,B=0xff505569;
 static double scale=1442./169,C,D,open,blink;
 static HashMap<String,V> points=new HashMap<>();
 static V p(String n){return points.get(n);}
 static V proj(V v){return new V(592+scale*(v.x*C-v.y*D),1529-scale*v.z,-v.x*D-v.y*C);}
 static float[] depth=new float[W*H];static int[] rgb=new int[W*H];
 static V hx,hy,hz;
 static int face(V v){
 V q=v.sub(p("Head"));double x=Math.abs(q.dot(hx)),y=q.dot(hy),z=q.dot(hz);
 if(y>-.5)return S;
 double a=(x-4.36)/2.61,b=z+.47-.29*a,h=1-a*a;
 if(h>0){
 double top=-.46+(1-blink)*(1.52+.65*h),low=top-(1-blink)*3.05*Math.sqrt(h);
 if(Math.abs(b-top)<.18+.31*h||Math.abs(b-low)<.115)return 0xff372f43;
 if(b<top&&b>low){
 double t=(x-4.15)*(x-4.15)+.86*(b-.4)*(b-.4);
 if(t>2.48)return 0xfffffafa;
 if(Math.hypot(x-3.59,b-.93)<.34)return -1;
 return t<.71||t>1.94||b>.92?0xff302741:b>.05?0xff5c598e:0xffa09dd5;
 }
 if(Math.abs(b-3.02-.23*h+.52*a)<.14)return 0xff554250;
 }
 if(y<-5&&Math.hypot(x*.95,z+3.42)<.21)return 0xffad7073;
 double m=(z+5.65+open*.48-.2*x*x/4)/(.116+1.12*open);
 if(x*x/(2.12+open*1.88)+m*m<1)return m<-.25&&open>.2?0xffd47b83:0xff6e3947;
 if(x>5&&x<7.4&&z<-2.3&&z>-3.1)return 0xfff8c6bb;
 return F;
 }
 static void tri(V a,V b,V c,int col){
 double u=b.x-a.x,v=b.y-a.y,r=c.x-a.x,t=c.y-a.y,d=u*t-v*r;
 if(Math.abs(d)<1e-8)return;
 int x0=(int)Math.max(1,Math.min(a.x,Math.min(b.x,c.x))),x1=(int)Math.min(W-2,Math.max(a.x,Math.max(b.x,c.x)));
 int y0=(int)Math.max(1,Math.min(a.y,Math.min(b.y,c.y))),y1=(int)Math.min(1529,Math.max(a.y,Math.max(b.y,c.y)));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 double l=((x-a.x)*t-(y-a.y)*r)/d,k=((y-a.y)*u-(x-a.x)*v)/d;
 if(l< -1e-7||k< -1e-7||k+l>1.0000001)continue;
 double z=a.z+l*(b.z-a.z)+k*(c.z-a.z);int i=y*W+x;
 if(z>depth[i]){
 depth[i]=(float)z;
 double w=(x-592)/scale;
 rgb[i]=col==F?face(new V(w*C-z*D,-w*D-z*C,(1529-y)/scale)):col;
 }
 }
 }
 // Cross sections between joints. Each row gives distance fraction, radii, material, optional sagittal offset.
 static void tube(V a,V b,V axis,double[][] profile){
 V w=b.sub(a),v=w.u().cross(axis).u(),u=v.cross(w.u()),prev[]=null;
 int N=profile.length>7?96:32;
 for(double[] row:profile){
 V o=a.add(w.m(row[0])).add(v.m(row.length>4?row[4]:0)),cur[]=new V[N];
 for(int i=0;i<N;i++){
 double q=i*2*Math.PI/N;
 cur[i]=proj(o.add(u.m(row[1]*Math.cos(q))).add(v.m(row[2]*Math.sin(q))));
 }
 if(prev!=null)for(int i=0;i<N;i++){
 int n=(i+1)%N;
 tri(prev[i],prev[n],cur[i],(int)row[3]);tri(cur[n],prev[n],cur[i],(int)row[3]);
 }
 prev=cur;
 }
 }
 static void link(V a,V b,double r,double s,int col){
 double d=Math.sqrt(b.sub(a).dot(b.sub(a)));
 tube(a,b,Math.abs(b.sub(a).x)>.87*d?Y:X,new double[][]{{-r/d,0,0,col},{-.7*r/d,.71*r,.71*r,col},{0,r,r,col},{1,s,s,col},{1+.7*s/d,.71*s,.71*s,col},{1+s/d,0,0,col}});
 }
 static double wave,reach;
 static double ease(int f,int lo,int start,int end,int hi){
 double x=Math.min(1,Math.max(0,Math.min((f-lo)/(double)(start-lo),(hi-f)/(double)(hi-end))));
 return x*x*(3-2*x);
 }
 static void pad(V a,V b,double r,double t){
 double d=Math.sqrt(b.sub(a).dot(b.sub(a))),s=r*(.77+.245*t),cap=s*(1-.15*t);
 double[][] rings=new double[11][4];
 rings[0]=new double[]{-r/d,0,0,S};
 rings[1]=new double[]{-.7*r/d,.71*r,.71*r,S};
 rings[2]=new double[]{0,r,r,S};
 rings[3]=new double[]{.63,r*(.86+.2*t),r*(.86+.2*t),S};
 for(int i=0;i<=6;i++){
 double q=i*Math.PI/12,h=s*Math.cos(q);
 rings[4+i]=new double[]{1+cap*Math.sin(q)/d,h,h,S};
 }
 tube(a,b,Math.abs(b.sub(a).x)>.87*d?Y:X,rings);
 }
 static void model(){
 V h=p("Head"),base=p("Pelvis"),c=p("Collar");
 tube(h,h.add(hz),hx,new double[][]{{-10.35-.31*open,0,0,F,-6.25},{-9.8,2.3,2.4,F,-5.2},{-8,5.45,5.25,F,-3.35},{-5,8,7.42,F,-1.62},{-2.5,9.12,8.88,F,-.46},{0,9.62,9.65,F},{4,9.91,10.25,F,.2},{7,9.72,10.14,F,.32},{10,9,9.35,F,.34},{12.6,7.52,8.1,F,.3},{14.6,5.5,6,F,.18},{15.9,3.1,3.44,F,.1},{16.37,0,0,F}});
 link(h.add(hy.m(-8.75)).add(hz.m(-2)),h.add(hy.m(-9.52)).add(hz.m(-3.1)),.34,.37,F);
 link(c,h,4.55,3.72,S);
 tube(base,c,X,new double[][]{{-.18,0,0,B},{-.13,10,8,B},{.02,14.25,9.25,B},{.18,12,8,B},{.22,11.1,7.6,B},{.23,11.62,8.1,G},{.25,11.48,8,G},{.255,11.18,7.8,0xffb4bac9},{.36,9.7,7,G},{.49,10.6,7.5,G,-1},{.63,12.2,9.35,G,-2},{.72,12.8,9.6,G,-2},{.8,13,8.55,G,-1.6},{.9,14,7,G,-1},{.972,8.5,6,G},{1,5.55,5.5,G},{1.015,5.28,5.2,0xffb4bac9},{1.02,0,0,G}});
 for(String s:new String[]{".R",".L"}){
 boolean right=s.equals(".R");int sleeve=right?0xff417ac1:0xffdf6656,thigh=right?0xff217f86:0xff805f9f,calf=right?0xff69baaa:0xffb59cd8;
 V e=p("Ear"+s);link(e.add(hz.m(-1.45)),e.add(hz.m(1.4)),1.14,1.42,S);
 link(e.add(hy.m(-1.03)),e.add(hy.m(-1.04)).add(hz.m(.97)),.49,.56,0xffd99789);
 V a=p("Shoulder"+s),b=p("Elbow"+s),w=p("Wrist"+s),palm=p("Palm"+s);
 tube(a,b,X,new double[][]{{-.19,0,0,sleeve},{-.16,2.45,2.5,sleeve},{-.09,3.56,3.8,sleeve},{.04,4.03,4.45,sleeve},{.46,3.97,4.28,sleeve},{.523,4.06,4.25,sleeve},{.54,4.04,4.22,sleeve},{.544,3.28,3.6,S},{.94,2.92,3.05,S},{1.07,2.45,2.53,S},{1.13,0,0,S}});
 tube(b,w,X,new double[][]{{-.11,0,0,S},{0,2.9,3,S},{.19,3.27,3.39,S},{.36,3.11,3.26,S},{.78,2,2.31,S},{1,1.68,1.95,S},{1.07,0,0,S}});
 V span=p("LittleBase"+s).sub(p("IndexBase"+s));
 double t=right?wave:0;
 tube(w,palm,span,new double[][]{{-.23,0,0,S},{0,1.98,1.58,S},{.55,2.46+.25*t,1.42+.34*t,S},{1,2.87+.36*t,1.38+.42*t,S},{1.23,2.54+.37*t,1.14+.32*t,S},{1.38+.13*t,0,0,S}});
 for(String f:new String[]{"Thumb","Index","Middle","Ring","Little"}){
 V last=palm;
 for(String k:new String[]{"Base","Mid","End","Tip"}){
 V q=p(f+k+s);if(q==null)continue;
 double r=f.equals("Thumb")?.87:f.equals("Little")?.6:.735;
 if(right&&reach>0&&k.equals("Tip"))pad(last,q,r,f.equals("Thumb")?.55*reach:reach);
 else link(last,q,k.equals("Base")?1.1:r,k.equals("Tip")?r*.77:r,S);last=q;
 }
 }
 V hip=p("Hip"+s),k=p("Knee"+s),ank=p("Ankle"+s),ball=p("Ball"+s),heel=p("Heel"+s);
 tube(hip,k,X,new double[][]{{-.18,0,0,B},{-.11,5.76,6.7,B},{0,7.09,8.96,B},{.095,7.31,9.08,B},{.19,7.35,8.72,thigh},{.35,6.86,7.95,thigh},{.64,5.23,6.15,thigh},{.88,4.45,4.68,thigh},{1,4.23,4.3,thigh},{1.1,0,0,calf}});
 tube(k,ank,X,new double[][]{{0,0,0,calf},{0,4.23,4.3,calf},{.12,4.02,4.25,calf},{.26,4.69,5.3,calf,-.91},{.41,4.48,5.02,calf,-1.15},{.74,2.64,3.27,calf},{.95,2.24,2.74,calf},{1,2.28,2.73,S},{1.06,0,0,S}});
 link(ank,heel,2.37,2.72,S);link(ank.add(Z.m(-2)),ball,2.51,3.08,S);link(heel,ball,2.63,3.11,S);
 tube(heel,heel.add(Z),X,new double[][]{{-heel.z,0,0,S},{-heel.z,1.65,1.86,S},{-1.4,2.46,2.76,S},{0,2.67,2.8,S},{1,0,0,S}});
 for(String f:new String[]{"Toe1","Toe2","Toe4","Toe5"}){
 V q=p(f+"Base"+s);link(heel,q,2.49,1.58,S);link(q,p(f+"Tip"+s),1.46,f.equals("Toe1")?1.38:1.01,S);
 }
 link(ball,p("Toe"+s),1.9,1.12,S);
 }
 }
 static BufferedImage render(){
 Arrays.fill(depth,-999);Arrays.fill(rgb,0);model();
 BufferedImage b=new BufferedImage(W,H,2);int[] dest=((DataBufferInt)b.getRaster().getDataBuffer()).getData();
 for(int i=W;i<depth.length-W;i++)if(rgb[i]!=0){
 float z=depth[i],l=depth[i-1],r=depth[i+1],t=depth[i-W],d=depth[i+W];
 boolean edge=Math.min(Math.min(l,r),Math.min(t,d))<z-1.06||((rgb[i]!=rgb[i+1]||rgb[i]!=rgb[i+W])&&(rgb[i]==G||rgb[i]==B||rgb[i]==S||rgb[i]==0xff217f86||rgb[i]==0xff805f9f));
 float light=(l-r+1.34f*(t-d))*4;
 int c=rgb[i];double g=light<-.58?.89:light<-.22?.945:light>.68?1.042:1;
 dest[i]=edge?0xff433844:0xff000000|(Math.min(255,(int)((c>>16&255)*g))<<16)|(Math.min(255,(int)((c>>8&255)*g))<<8)|Math.min(255,(int)((c&255)*g));
 }
 return b;
 }
 static V read(Scanner sc){return new V(sc.nextDouble(),sc.nextDouble(),sc.nextDouble());}
 static String[] views={"front","right45","right90","right135","back","left135","left90","left45"};
 static boolean inside(BufferedImage b,V q,int tol){
 int x=(int)Math.round(q.x),y=(int)Math.round(q.y);
 for(int i=-tol;i<=tol;i++)for(int k=-tol;k<=tol;k++)if((b.getRGB(x+i,y+k)>>>24)>127)return true;
 return false;
 }
 public static void main(String[] args)throws Exception{
 var lines=Files.readAllLines(Path.of("poses.txt"));String[] names=lines.get(0).split(" "),parent=lines.get(1).split(" ");
 new File("art").mkdirs();new File("check").mkdirs();
 var over=new BufferedImage(6*235,16*340,1);var og=over.createGraphics();og.setColor(new Color(0xf3f6fa));og.fillRect(0,0,1410,5440);
 try(var csv=new PrintWriter("projection.csv")){
 csv.println("pose,view,joint,x,y,centerOutside,centerOutside2px,linkOutsideOf21,linkOutside2px");
 for(int z=2;z<lines.size();z++){
 var sc=new Scanner(lines.get(z)).useLocale(Locale.US);String id=sc.next();
 int frame=Integer.parseInt(id.split("-")[1]);
 wave=id.startsWith("wave")?ease(frame,31,40,53,63):0;
 reach=id.startsWith("explain")?ease(frame,17,24,26,33):0;
 if(args.length>0&&!Arrays.asList(args).contains(id))continue;
 open=sc.nextDouble();blink=sc.nextDouble();hx=read(sc);hy=read(sc);hz=read(sc);
 for(String n:names)points.put(n,read(sc));
 var board=new BufferedImage(8*342,498,1);var bg=board.createGraphics();
 for(int v=0;v<8;v++){
 C=Math.cos(v*Math.PI/4);D=Math.sin(v*Math.PI/4);
 BufferedImage b=render();File file=new File("art/"+id+"-"+views[v]+".png");
 ImageIO.write(b,"png",file);
 if(v==0){
 int x=(z-2)%6*235,y=(z-2)/6*340;
 og.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 og.drawImage(b,x,y,235,315,null);og.setColor(Color.darkGray);og.drawString(id,x+78,y+333);
 }
 var g=b.createGraphics();g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
 for(int pass=0;pass<3;pass++)for(int i=0;i<names.length;i++){
 String n=names[i];V a=proj(p(n)),e=i==0?a:proj(p(parent[i]));
 int x=(int)Math.round(a.x),y=(int)Math.round(a.y);
 if(pass==0){
 int fail=0,miss=0;
 for(int k=0;k<=20&&i>0;k++){V q=a.add(e.sub(a).m(k/20.));if(!inside(b,q,0))fail++;if(!inside(b,q,2))miss++;}
 csv.printf(Locale.US,"%s,%s,%s,%.3f,%.3f,%d,%d,%d,%d%n",id,views[v],n,a.x,a.y,inside(b,a,0)?0:1,inside(b,a,2)?0:1,fail,miss);
 }else{
 Color c=new Color(n.endsWith(".R")?0x0065ce:n.endsWith(".L")?0xd63247:0x147a56);
 if(pass==1){g.setColor(c);g.setStroke(new BasicStroke(4));g.drawLine(x,y,(int)Math.round(e.x),(int)Math.round(e.y));}
 else{int r=n.matches(".*(Base|Mid|End|Tip|Floor).*")?4:8;g.setColor(c);g.fillOval(x-r,y-r,2*r,2*r);g.setColor(Color.white);g.fillOval(x-r+2,y-r+2,2*r-4,2*r-4);}
 }
 }
 g.dispose();int x=v*342;
 bg.setColor(new Color(v%2==0?0xf3f6fa:0xe7edf5));bg.fillRect(x,0,342,498);
 bg.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 bg.drawImage(b,x,24,342,458,null);bg.setColor(Color.darkGray);bg.setFont(new Font("SansSerif",1,17));bg.drawString(id+"   /   "+views[v],x+18,24);
 }
 bg.dispose();ImageIO.write(board,"jpg",new File("check/"+id+".jpg"));System.out.println(id);
 }
 }
 ImageIO.write(over,"png",new File("overview.png"));
 }
}
