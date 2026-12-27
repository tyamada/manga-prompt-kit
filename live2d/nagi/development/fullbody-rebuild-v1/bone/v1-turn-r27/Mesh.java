package fresh;
import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.param.*;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.texture.modelImage.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.graphics3d.type.GVector2;
import com.live2d.graphics3d.editableMesh.GEditableMesh2;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.type.*;
import com.live2d.doc.CoordType;
import com.live2d.graphics.CImageResource;
import java.io.*;
import java.util.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import java.nio.file.*;
public class Mesh {
 static File root;
 static File file(String path){return new File(root,path);}
 public static void main(String[] args){
  try{root=new File(args[0]);build();System.exit(0);}
  catch(Throwable e){e.printStackTrace();System.exit(1);}
 }
  static Map<String,Integer> oldOrders=new HashMap<>();
 static int legacy(String name){
  String n=name.replace("ShortRoot","ShortSide").replace("ShortEar","ShortSide").replace("BangTemple","BangOuter").replaceAll("BangFine_[RL]","BangLong_C").replace("LongRoot","LongSide").replace("LongFork","LongSide").replace("SideBackLow","SideBack").replace("BackWispLow","BackWisp").replace("CrownTop","Crown");
  return oldOrders.getOrDefault(n,120);
 }
 static void build()throws Exception{
  var rig=new File("NagiBoneV1.cmo3");
  var m=CModelSource.Companion.a(rig,false);
  var model=m.createModelInstance(RenderType.NORMAL);
  for(String row:Files.readAllLines(file("../../artwork/parts-v1/manifest.csv").toPath()).subList(1,338)){String[] r=row.split(",");oldOrders.put(r[1],Integer.parseInt(r[0]));}var rows=Files.readAllLines(file("../../artwork/parts-v2/manifest.csv").toPath());
  List<Mesh> all=new ArrayList<>();
  try(var in=new DataInputStream(new BufferedInputStream(new FileInputStream(file("../../artwork/parts-v2/Nagi-Parts-v2.psd"))))){
   check(in.readInt()==0x38425053);in.skipNBytes(22);
   for(int i=0;i<2;i++)in.skipNBytes(in.readInt());
   in.skipNBytes(8);check(in.readShort()==-389);
   for(int i=1;i<=389;i++)all.add(new Mesh(in,rows.get(i).split(",")));
   for(var a:all)a.read(in);all.add(new Mesh(all.stream().filter(p->p.name.equals("Under_Face")).findFirst().get()));
  }
  idle(all);for(var b:new ArrayList<>(all))if(b.name.startsWith("Brow_"))all.add(new Mesh(b,true));all.add(new Mesh(all.stream().filter(p->p.name.equals("Under_Face")).findFirst().get(),19));all.add(new Mesh(all.stream().filter(p->p.name.equals("Hair_Crown_R")).findFirst().get(),"Under_TurnCap"));for(var p:m.getAllParameters())params.put(p.getId().toString(),p);
  for(var a:all)a.attach(m,model);
  model.dispose();m.setup();
  var dst=new File("NagiBoneMeshV1.cmo3");
  check(m.saveModel(dst,false));
  System.out.println("PASS saved");
  verify(all,CModelSource.Companion.a(dst,false),rig);
 }
 static void check(boolean ok){if(!ok)throw new IllegalStateException();}
 static Map<String,CParameterSource> params=new HashMap<>();
 int x,y,w,h,order;String name,type,target,control="";
 int[] bands;BufferedImage img;
 static final double S=3718./930;
 static final CoordType local=CoordType.Companion.b(),canvas=CoordType.Companion.c();
 static void idle(List<Mesh> all){
  var grouped=new TreeMap<Integer,List<Mesh>>();
  for(var a:all)if(a.name.startsWith("Hair_"))grouped.computeIfAbsent(a.order,k->new ArrayList<>()).add(a);
  check(grouped.size()==22);
  for(var l:grouped.values())all.add(new Mesh(l));
 }
 Mesh(List<Mesh> group){
  type="rest";target=group.get(0).target;order=group.get(0).order;
  name="RestHair_"+order;
  x=640;y=1024;int endX=0,endY=0;
  for(var a:group){x=Math.min(x,a.x);y=Math.min(y,a.y);endX=Math.max(endX,a.x+a.w);endY=Math.max(endY,a.y+a.h);}
  w=endX-x;h=endY-y;img=new BufferedImage(w,h,2);
  for(var a:group)for(int j=0;j<a.h;j++)for(int i=0;i<a.w;i++){
   int c=a.img.getRGB(i,j);if((c>>>24)>0)img.setRGB(a.x+i-x,a.y+j-y,c);
  }
 }
 Mesh(Mesh b,boolean ink){name=b.name.replace("Brow_","BrowInk_");type="turnink";target=b.target;order=b.order;x=b.x;y=b.y;w=b.w;h=b.h;img=b.img;}
 Mesh(Mesh crown,String id){
  name=id;target="Jhead";order=0;type="turncap";
  x=263;y=81;w=114;h=92;img=new BufferedImage(w,h,2);
  var colors=new ArrayList<Integer>();
  for(int j=0;j<crown.h;j++)for(int i=0;i<crown.w;i++){
   int c=crown.img.getRGB(i,j);
   if((c>>>24)>240&&(c>>16&255)<90)colors.add(c);
  }
  Collections.sort(colors);int tone=colors.get(colors.size()/2)&0xffffff;
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   double u=(i-56.5)/57,v=(j-45.5)/46;
   int a=(int)(255*Math.max(0,Math.min(1,5*(1-u*u*u*u-v*v*v*v))));
   img.setRGB(i,j,(a<<24)|tone);
  }
 }
 Mesh(Mesh skin,int version){
  name="Under_TurnTemple_L";target="FaceOutlineY";order=233;type="turnbase";
  x=353;y=104;w=24;h=56;img=new BufferedImage(w,h,2);
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   double r=Math.hypot((i-11.5)/12,(j-27.5)/28);
   int a=(int)(255*Math.min(1,Math.max(0,(1-r)*8)));
   img.setRGB(i,j,(a<<24)|(skin.img.getRGB(55,72)&0xffffff));
  }
 }
 Mesh(Mesh skin){
  name="Under_Profile";type="fill";target="FaceOutlineY";order=112;
  x=289;y=147;w=68;h=15;
  img=skin.img.getSubimage(22,14,w,h);
 }
 Mesh(DataInputStream in,String[] r)throws Exception{
  order=Integer.parseInt(r[0]);name=r[1];order=legacy(name);type=r[2];target=r[4];if(name.startsWith("Under_Edge_Forearm_"))target="SleeveSeam"+name.charAt(name.length()-1);
  y=in.readInt();x=in.readInt();h=in.readInt()-y;w=in.readInt()-x;
  check((x+","+y+","+w+","+h).equals(String.join(",",Arrays.copyOfRange(r,5,9))));
  bands=new int[in.readShort()];
  for(int i=0;i<bands.length;i++){bands[i]=in.readShort();check(in.readInt()==w*h+2);}
  in.skipNBytes(12);
  var info=new DataInputStream(new ByteArrayInputStream(in.readNBytes(in.readInt())));
  for(int i=0;i<2;i++)info.skipNBytes(info.readInt());
  check(name.equals(new String(info.readNBytes(info.readUnsignedByte()),"US-ASCII")));
 }
 void read(DataInputStream in)throws Exception{
  int[] pixels=new int[w*h];
  for(int b:bands){
   check(in.readShort()==0);byte[] data=in.readNBytes(w*h);
   if(b==-2)continue;
   for(int i=0;i<data.length;i++)pixels[i]|=(data[i]&255)<<(16-b*8);
  }
  img=new BufferedImage(w,h,2);img.setRGB(0,0,w,h,pixels,0,w);
 }
 List<Integer> idx=new ArrayList<>(),points=new ArrayList<>();
 Map<Integer,Integer> ids=new HashMap<>();
 int pt(int u,int v){
  return ids.computeIfAbsent(v*(w+1)+u,k->{points.add(u);points.add(v);return ids.size();});
 }
 void triangulate(){
  int step=Math.max(w,h)>120?10:Math.max(w,h)>40?6:3;
  if(name.startsWith("Hair_"))step=Math.max(w,h)>120?7:4;int dx=Math.min(step,(w+1)/2),dy=Math.min(step,(h+1)/2);
  for(int j=0;j<h;j+=dy)for(int i=0;i<w;i+=dx){
   int r=Math.min(w,i+dx),b=Math.min(h,j+dy);
   boolean used=false;
   for(int v=Math.max(0,j-1);v<Math.min(h,b+1)&&!used;v++)
    for(int u=Math.max(0,i-1);u<Math.min(w,r+1);u++)if((img.getRGB(u,v)>>>24)>0){used=true;break;}
   if(!used)continue;
   int a=pt(i,j),c=pt(r,j),e=pt(r,b),f=pt(i,b);
   Collections.addAll(idx,a,c,e,a,e,f);
  }
 }
 float[] xy,uv;
 void attach(CModelSource m,CModel model)throws Exception{
  triangulate();
  if(type.equals("turnink")){
   var ink=new java.awt.image.BufferedImage(w,h,2);
   for(int v=0;v<h;v++)for(int u=0;u<w;u++){
    int c=img.getRGB(u,v),r=c>>16&255;
    if(!(r>135&&r>(c&255)))ink.setRGB(u,v,c);
   }
   if(name.equals("BrowInk_L")){
    for(int u=22;u<26;u++){
     for(int v=0;v<h;v++)ink.setRGB(u,v,0);
     ink.setRGB(u,2,((250-(u-22)*43)<<24)|(ink.getRGB(20,2)&0xffffff));
    }
   }
   img=ink;
  }
  var def=model.getDeformer(new CDeformerId(target));
  var d=new CArtMeshSource(m);d.setId(new CDrawableId(name));d.setLocalName(name);
  d.setTargetDeformerGuid(def.getGuid());d.setCulling(false);
  xy=new float[points.size()];uv=new float[xy.length];float[] pos=new float[xy.length];
  for(int i=0;i<xy.length;i+=2){
   int u=points.get(i),v=points.get(i+1);
   xy[i]=(float)(1024+(x+u-320)*S);xy[i+1]=(float)(3900+(y+v-981)*S);
   uv[i]=(float)u/w;uv[i+1]=(float)v/h;
   var p=def.transformCanvasToLocal(new GVector2(xy[i],xy[i+1]),new GVector2(),0);
   pos[i]=p.getX();pos[i+1]=p.getY();
  }
  int[] tri=idx.stream().mapToInt(i->i).toArray();
  var ed=new GEditableMesh2();ed.initByIndices(xy.clone(),tri,canvas);
  d.setPositions(xy.clone());d.setIndices(tri);d.setUvs(uv.clone());var edit=new com.live2d.cubism.doc.model.extension.editableMesh.CEditableMeshExtension(d);
  edit.setEditableMesh(ed);d.addExtension(edit,-1);
  var image=CModelImage.Companion.a(m,name,new CImageResource(img,false),name,new CModelImageGuid(UUID.randomUUID()));
  var ext=new CTextureInputExtension(d);d.addExtension(ext,-1);
  var input=new CTextureInput_ModelImage(ext,image);
  var mat=new CAffine();mat.translate(1024+(x-320)*S,3900+(y-981)*S);mat.scale(S,S);
  input.setOptionalTransformOnCanvas(mat);
  ext.addTextureInput(input);ext.setCurrentTextureInputData(input);ext.updateArtMeshSourceUvs();
  keys(m,d,pos);
  m.getRootPart().addChild(d,-1);
 }
 void keys(CModelSource m,CArtMeshSource d,float[] pos)throws Exception{
  boolean orig=type.equals("original");
  String side=name.endsWith("_R")?"R":"L";
  float[] keys={0},alpha={orig?1:0};
  if(type.equals("fill")){
   control="ParamFill"+(order<=12?"Back":order<=26?"Leg":order<=39?"Skirt":order<=45?"Shirt":order<=63?"Sleeve":order<=97?"Hand":order<=109?"Neck":order>=112&&order<=117?"Face":"Hair")+(name.matches(".*_[RL]")?side:"");
   keys=new float[]{0,1};alpha=keys;
  }else if(name.matches("(Sclera|Iris|Glint|LidFold|LashUpper|LashLower|Swap_ClosedLid)_[RL]")){
   control="ParamEye"+side+"Open";keys=new float[]{0,.18f,.24f,1};alpha=orig?new float[]{0,0,1,1}:new float[]{1,1,0,0};
  }else if(name.startsWith("Lip")||order>=270&&order<=273){
   control="ParamMouthOpenY";keys=new float[]{0,.25f,.35f,1};alpha=orig?new float[]{1,1,0,0}:new float[]{0,0,1,1};
  }else if(name.startsWith("Finger")||name.startsWith("HandBack")||order>=274){
   control="ParamHandView"+side;keys=new float[]{-1,0,1};
   alpha=orig?new float[]{0,1,0}:name.startsWith("Swap_Dorsal")?new float[]{1,0,0}:new float[]{0,0,1};
  }
  var forms=new ArrayList<CFormGuid>();
  for(float a:alpha){
   var f=new CArtMeshForm(d,300+(order==272?270:order==270?272:order),a,pos.clone(),local);
   f.setGuid(new CFormGuid(UUID.randomUUID()));d.getKeyforms().add(f);f.setup(m,d);forms.add(f.getGuid());
  }
  var grid=d.getKeyformGridSource();
  if(forms.size()==1)grid.setInitialKeyform(forms.get(0));
  else{
   if(!params.containsKey(control)){
    var p=new CParameterSource(new CParameterId(control),control.substring(5),keys[0],1,0,"",new CParameterGuid(UUID.randomUUID()),CParameterSource.Type.NORMAL);
    m.getParameterSourceSet().add(p,-1);m.getRootParameterGroup().add(p,-1);params.put(control,p);
   }
   grid.getClass().getMethod("import",CModelSource.class,List.class,List.class).invoke(grid,m,List.of(new kotlin.Pair<>(params.get(control).getGuid(),keys)),forms);
  }
 }
 static void verify(List<Mesh> all,CModelSource m,File rig)throws Exception{
  var model=m.createModelInstance(RenderType.NORMAL);
  check(model.getAllArtMeshes().size()==416);
  var out=new BufferedImage(640,1024,2);
  int vertices=0,tris=0,visible=0,texDiff=0;
  double max=0,uvError=0;
  try(var log=new PrintWriter(file("meshes.csv"),"UTF-8")){
   log.println("id,kind,target,control,opacity,order,vertices,triangles,canvasErrorPx,uvErrorTexel,textureDiff");
   for(var a:all){
    byName.put(a.name,a);var mesh=model.getArtMesh(new CDrawableId(a.name));var d=mesh.getSource();
    check(d.getTargetDeformerGuid().equals(model.getDeformer(new CDeformerId(a.target)).getGuid()));
    var form=mesh.getCalculatedForm();var got=form.getPositions();var uv=d.getUvs();var tri=d.getIndices();
    var im=d.getTextureInputExtension().getModelImageInput().getModelImage();
    var bi=im.getFilteredImage().getImage().getJBufferedImage();
    check(im.getName().equals(a.name)&&bi.getWidth()==a.w&&bi.getHeight()==a.h);
    check(d.getEditableMesh().getPoints().size()==got.length/2&&tri.length==a.idx.size());
    check(got.length==a.xy.length&&uv.length==got.length);
    check(form.getOpacity()==(a.type.equals("original")?1:0));
    int diff=0;
    for(int y=0;y<a.h;y++)for(int x=0;x<a.w;x++){
     int p=bi.getRGB(x,y),q=a.img.getRGB(x,y);
     if(((p|q)>>>24)!=0&&p!=q)diff++;
    }
    texDiff+=diff;
    double e=0,u=0;
    double[] xy=new double[got.length],tex=new double[got.length];
    for(int i=0;i<got.length;i++){
     e=Math.max(e,Math.abs(got[i]-a.xy[i]));
     xy[i]=i%2==0?(got[i]-1024)/S+320:(got[i]-3900)/S+981;
     tex[i]=uv[i]*(((i%2==0?a.w:a.h)+63)/64*64);
     u=Math.max(u,Math.abs(tex[i]-a.points.get(i)));
    }
    if(u>.01||e>.1||diff>0)System.out.println("PASS warning "+a.name+" "+e+" "+u+" "+diff);
    max=Math.max(max,e);uvError=Math.max(uvError,u);
    vertices+=got.length/2;tris+=tri.length/3;
    log.println(a.name+","+a.type+","+a.target+","+a.control+","+form.getOpacity()+","+form.getDrawOrder()+","+got.length/2+","+tri.length/3+","+e+","+u+","+diff);
    if(form.getOpacity()==1){visible++;raster(xy,tex,tri,bi,out);}
   }
  }
  System.out.println("PASS "+vertices+" "+tris+" "+visible+" "+max+" "+uvError+" "+texDiff+" params "+m.getAllParameters().size());
  check(max<.001&&uvError<.001&&texDiff==0&&visible==154);
  model.dispose();compare(out);

 }
 static void raster(double[] xy,double[] tex,int[] tri,BufferedImage bi,BufferedImage out){
  BitSet used=new BitSet();
  for(int i=0;i<tri.length;i+=3){
   int a=tri[i]*2,b=tri[i+1]*2,c=tri[i+2]*2;
   double x=xy[a],y=xy[a+1],bx=xy[b]-x,by=xy[b+1]-y,cx=xy[c]-x,cy=xy[c+1]-y,det=bx*cy-by*cx;
   check(Math.abs(det)>.01);
   for(int j=(int)Math.floor(y+Math.min(0,Math.min(by,cy)));j<y+Math.max(0,Math.max(by,cy));j++)
    for(int k=(int)Math.floor(x+Math.min(0,Math.min(bx,cx)));k<x+Math.max(0,Math.max(bx,cx));k++){
     int n=j*640+k;if(used.get(n))continue;
     double p=k+.5-x,q=j+.5-y,r=(p*cy-q*cx)/det,s=(bx*q-by*p)/det;
     if(r< -1e-7||s< -1e-7||r+s>1.0000001)continue;
     used.set(n);
     int u=(int)Math.floor((1-r-s)*tex[a]+r*tex[b]+s*tex[c]);
     int v=(int)Math.floor((1-r-s)*tex[a+1]+r*tex[b+1]+s*tex[c+1]);
     if(u<0||v<0||u>=bi.getWidth()||v>=bi.getHeight())continue;
     int color=bi.getRGB(u,v);
     if((color>>>24)>0){check(out.getRGB(k,j)==0);out.setRGB(k,j,color);}
    }
  }
 }
 static void compare(BufferedImage out)throws Exception{
  var ref=ImageIO.read(file("../../../nagi-fullbody-new-art-v3/art/idle.png"));
  int rgb=0,alpha=0,missing=0,extra=0,count=0;
  for(int y=0;y<1024;y++)for(int x=0;x<640;x++){
   int a=ref.getRGB(x,y),b=out.getRGB(x,y);
   if((a>>>24)>0)count++;
   if((a>>>24)!=(b>>>24))alpha++;
   if(((a|b)>>>24)>0&&((a^b)&0xffffff)!=0)rgb++;
   if((a>>>24)>0&&(b>>>24)==0)missing++;
   if((b>>>24)>0&&(a>>>24)==0)extra++;
  }
  System.out.println("PASS idle "+count+" "+rgb+" "+alpha+" "+missing+" "+extra);
  check(count==136582&&rgb+alpha+missing+extra==0);
  ImageIO.write(out,"png",new File("idle.png"));
  var page=new BufferedImage(1140,1110,1);var g=page.createGraphics();
  g.setRenderingHint(java.awt.RenderingHints.KEY_TEXT_ANTIALIASING,java.awt.RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
  g.setColor(new java.awt.Color(0xf2f5f8));g.fillRect(0,0,1140,1110);
  g.setColor(new java.awt.Color(0x20364a));g.fillRect(0,0,1140,70);
  g.setColor(java.awt.Color.WHITE);g.setFont(new java.awt.Font("Meiryo",1,22));
  g.drawString("全身原画 v3",112,45);g.drawString("3Dボーン版 v1",474,45);g.drawString("保存後のメッシュ",842,45);
  for(int i=0;i<3;i++){
   int x=10+i*380;
   g.drawImage(i==0?ref:out,x,82,x+360,1042,140,36,500,996,null);
  }
  g.setColor(new java.awt.Color(0,134,139,100));
  for(var line:Files.readAllLines(file("meshes.csv").toPath()).subList(1,390)){
   if(!line.contains(",original,"))continue;
   var a=byName.get(line.split(",")[0]);
   for(int i=0;i<a.idx.size();i+=3)for(int j=0;j<3;j++){
    int p=a.idx.get(i+j)*2,q=a.idx.get(i+(j+1)%3)*2;
    g.drawLine(630+a.x+a.points.get(p),46+a.y+a.points.get(p+1),630+a.x+a.points.get(q),46+a.y+a.points.get(q+1));
   }
  }
  g.setColor(new java.awt.Color(0x20364a));g.setFont(new java.awt.Font("Meiryo",0,20));
  g.drawString("待機姿　｜　原寸の画素中心で比較　　可視RGB差 "+rgb+" px　　アルファ差 "+alpha+" px　　欠落 "+missing+" px　　追加 "+extra+" px",48,1080);
  g.dispose();ImageIO.write(page,"png",new File("comparison.png"));
 }
 static Map<String,Mesh> byName=new LinkedHashMap<>();
 static void motion(CModelSource m,CModelSource base)throws Exception{
  var timing=Files.readAllLines(file("../../rigs/v1/Bone/cubism.csv").toPath());
  check(m.getAllDeformers().size()==382&&base.getAllDeformers().size()==382);
  try(var log=new PrintWriter(file("motion.csv"),"UTF-8")){
   log.println("sample,motion,frame,rotationDifferences,warpDifferences,flippedTriangles");
   for(int t=0;t<567;t++){
    for(var src:List.of(m,base))for(var p:src.getAllParameters())if(p.getId().toString().equals("ParamBoneFrame"))p.setDefaultValue(t);
    var a=m.createModelInstance(RenderType.NORMAL);var b=base.createModelInstance(RenderType.NORMAL);
    int rot=0,warp=0,flips=0;
    for(var d:a.getAllDeformers()){
     var f=d.getCalculatedForm();var g=b.getDeformer(d.getId()).getCalculatedForm();
     check(f.getOpacity()==g.getOpacity());
     if(f instanceof com.live2d.cubism.doc.model.deformer.rotation.CRotationDeformerForm r){
      var z=(com.live2d.cubism.doc.model.deformer.rotation.CRotationDeformerForm)g;
      check(r.getOriginX()==z.getOriginX()&&r.getOriginY()==z.getOriginY()&&r.getAngle()==z.getAngle()&&r.getScale()==z.getScale());rot++;
     }else{
      var q=(com.live2d.cubism.doc.model.deformer.warp.CWarpDeformerForm)f;
      var z=(com.live2d.cubism.doc.model.deformer.warp.CWarpDeformerForm)g;
      check(Arrays.equals(q.getPositions(),z.getPositions()));warp++;
     }
    }
    check(rot==246&&warp==136);
    for(var mesh:a.getAllArtMeshes()){
     float[] v=mesh.getCalculatedForm().getPositions();int[] tri=mesh.getSource().getIndices();
     for(float x:v)check(Float.isFinite(x));
     for(int i=0;i<tri.length;i+=3){
      int j=tri[i]*2,k=tri[i+1]*2,l=tri[i+2]*2;
      if((v[k]-v[j])*(v[l+1]-v[j+1])-(v[l]-v[j])*(v[k+1]-v[j+1])<=0)flips++;
     }
    }
    var row=timing.get(t+1).split(",");check(Integer.parseInt(row[0])==t);
    log.println(t+","+row[1]+","+row[2]+",0,0,"+flips);
    a.dispose();b.dispose();
    if(t%100==0)System.out.println("PASS frame "+t);
   }
  }
  System.out.println("PASS complete");
 }
}
