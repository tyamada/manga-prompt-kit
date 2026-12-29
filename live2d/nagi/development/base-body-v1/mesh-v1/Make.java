import com.live2d.cubism.doc.model.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.param.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.drawable.artMesh.*;
import com.live2d.cubism.doc.model.extension.textureInput.*;
import com.live2d.cubism.doc.model.texture.modelImage.CModelImage;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.doc.CoordType;
import com.live2d.graphics.CImageResource;
import com.live2d.graphics3d.editableMesh.*;
import com.live2d.graphics3d.rendering.RenderType;
import com.live2d.graphics3d.type.GVector2;
import com.live2d.type.*;
import java.awt.geom.AffineTransform;
import java.awt.image.*;
import java.io.*;
import java.util.*;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Make{
 static Path dir;
 static CModelSource m,original;
 static CModel rest;
 static CTextureAtlas atlas;
 static int xx=5,yy=5,high;
 static List<Part> parts=new ArrayList<>();
 static class Part{
 String name,target,driver="";
 int x,y,w,h,order,tx,ty;
 boolean fill;
 int[] rgba,tri,raw;int on,peak,added;
 float[] uv;
 CDrawableId id;
 BufferedImage im;
 Part(String row,BufferedImage img,boolean f){
 String[] a=row.split(",");name=(f?"Fill":"Art")+a[0];target=a[1];fill=f;
 if(name.matches("Art(Iris|Pupil|Glint|Brow)."))target=target.replace("Eye","Lid");
 x=96+Integer.parseInt(a[2]);y=Integer.parseInt(a[3]);w=img.getWidth();h=img.getHeight();
 order=f?(target.equals("WarpHead")?215:50):Integer.parseInt(a[7]);im=img;rgba=img.getRGB(0,0,w,h,null,0,w);
 id=new CDrawableId(name);
 if(f){
 String s=name.substring(name.length()-1);
 driver="Param"+(a[0].contains("Joint")?"A"+a[0].replace("Joint1","End").replace("Joint2","Tip"):
 switch(a[0].substring(0,a[0].length()-1)){
 case "Shoulder","InsideSleeve"->"AElbow"+s;
 case "Elbow"->"AWrist"+s;
 case "Wrist","Knuckles"->"APalm"+s;
 case "Hip"->"AKnee"+s;
 case "Knee","Heel","ToeRoot"->"AAnkle"+s;
 case "Temple"->"AEar"+s;
 default->switch(a[0]){
 case "BehindEyes","BehindEyes2"->"Blink";
 case "BehindLips","BehindLips2"->"Mouth";
 case "BehindBrows","BehindNose"->"NoseSide";
 case "Torso","UnderHem"->"LChest";
 default->"AHead";};});
 }
 }
 void add()throws Exception{
 if(xx+w>2043){xx=5;yy+=high+10;high=0;}
 tx=xx;ty=yy;xx+=w+10;high=Math.max(high,h);
 if(yy+h>2043)throw new IOException("atlas full");
 var tex=CModelImage.Companion.a(m,name,new CImageResource(im,false),fill?"Reserve":"NagiBaseRig",new CModelImageGuid(UUID.randomUUID()));
 var e=new CTextureAtlas.ModelImageEntry(atlas,tex.getGuid(),new CAffine());
 e.setupWithModelImageLocalToAtlasTransform(new CAffine(AffineTransform.getTranslateInstance(tx,ty)));
 atlas.getModelImages().add(e);
 var d=new CArtMeshSource(m);d.setId(id);d.setLocalName(name);
 boolean finger=name.matches("(Art|Fill)(Thumb|Index|Middle|Ring|Little).*");
 String own=target;
 if(finger){driver="ParamA"+own.substring(4);target="WarpPalm"+name.substring(name.length()-1);}
 if(target.equals("WarpHead")||name.equals("ArtCranium")||name.equals("ArtJaw"))target="WarpCrown";
 if(name.startsWith("ArtBrow"))target="WarpCrown";
 if(name.startsWith("ArtLip"))driver="ParamMouth,ParamLipsSide";
 if(target.equals("WarpCrown")&&!fill)driver="ParamLHead";
 if(target.startsWith("WarpLid"))driver="ParamEyeSide"+name.substring(name.length()-1);
 if(target.equals("WarpNose"))driver="ParamNoseSide";
 var parent=rest.getDeformer(new CDeformerId(target));
 d.setTargetDeformerGuid(original.getDeformerSource(new CDeformerId(target)).getGuid());
 m.getRootPart().addChild(d,m.getRootPart().getChildren().size());
 var in=new CTextureInputExtension(d);d.addExtension(in,0);
 in.addTextureInput(new CTextureInput_ModelImage(in,tex));
 var reg=new CTextureInput_TextureAtlasRegion(in,atlas);
 reg.setAtlasLocalToCanvasTransform(new CAffine(AffineTransform.getTranslateInstance(x-tx,y-ty)));
 in.addTextureInput(reg);in.setCurrentTextureInputData(reg);d.setVisible(true);
 d.setTextureState(com.live2d.cubism.doc.model.drawable.TextureState.TEXTURE_ATLAS);
 var mesh=new GEditableMesh2();mesh.setCoordType(new CoordType("Canvas"));mesh.setUseDelaunayTriangulation(false);
 int step=name.endsWith("Fringe")?80:Math.max(w,h)>100?14:Math.max(w,h)>30?7:4;
 var points=new LinkedHashMap<Integer,Integer>();var edges=new LinkedHashSet<Long>();var faces=new ArrayList<Integer>();
 for(int b=0;b<h;b+=step)for(int a=0;a<w;a+=step){
 int r=Math.min(w,a+step),z=Math.min(h,b+step);boolean hit=false;
 for(int j=b;j<z&&!hit;j++)for(int i=a;i<r;i++)if(rgba[j*w+i]>>>24!=0){hit=true;break;}
 if(!hit)continue;
 int[] v={b*2048+a,b*2048+r,z*2048+r,z*2048+a};
 for(int i=0;i<4;i++)v[i]=points.computeIfAbsent(v[i],k->points.size());
 for(int i:new int[]{0,1,2,0,2,3})faces.add(v[i]);
 for(int i=0;i<5;i++){int l=i==4?v[0]:v[i],u=i==4?v[2]:v[(i+1)%4];edges.add(((long)Math.min(l,u)<<32)|Math.max(l,u));}
 }
 uv=new float[2*points.size()];float[] local=uv.clone();
 for(int k:points.keySet()){
 int i=points.get(k);float a=x+k%2048,b=y+k/2048;
 mesh.addPoint(a,b,MPoint2.PointType.NORMAL,i+1);uv[2*i]=a;uv[2*i+1]=b;
 var t=parent.transformCanvasToLocal(new GVector2(a,b),new GVector2(),0);
 local[2*i]=t.getX();local[2*i+1]=t.getY();
 }
 for(long k:edges)mesh.addEdge((int)(k>>32),(int)k,MEdge.EdgeType.USER_TRIANGULATION,false,false);
 tri=faces.stream().mapToInt(i->i).toArray();mesh.setNextPointUid(points.size()+1);
 d.setEditableMesh(mesh);d.setUvs(uv);d.setPositions(uv.clone());d.setIndices(tri);
 var form=new CArtMeshForm(d,order,fill?0:1,local,new CoordType("DeformerLocal"));
 d.getKeyforms().add(form);var g=d.getKeyformGridSource();g.setInitialKeyform(form.getGuid());form.setup(m,d);g.setup(d);
 if(!driver.isEmpty()){
 if(target.equals("WarpCrown")&&fill&&!name.startsWith("FillTemple"))driver+=",ParamLHead";
 if(name.startsWith("FillBehind")&&!name.endsWith("Collar"))driver+=",ParamAHead,ParamLHead";
 if(name.matches("Fill(UnderChin|BehindCollar)"))driver="ParamLHead";
 var params=new LinkedHashMap<CParameterGuid,String>();
 for(String k:new LinkedHashSet<>(List.of(driver.split(",")))){
 var p=m.getParameterSourceSet().getSources().stream().filter(c->c.getId().toString().equals(k)).findFirst().orElseThrow(()->new Error(k));
 params.put(p.getGuid(),k);g.addKey(0,p.getGuid());
 if(p.getMinValue()<-.001)g.addKey(p.getMinValue(),p.getGuid());
 if(p.getMaxValue()>.001)g.addKey(p.getMaxValue(),p.getGuid());
 if(fill){
 if(p.getMinValue()<-.14)g.addKey(-.12f,p.getGuid());
 if(p.getMaxValue()>.14)g.addKey(.12f,p.getGuid());
 }
 if(k.equals("ParamMouth")&&!fill)for(float t:new float[]{.05f,.12f,.25f,.5f,.75f})g.addKey(t,p.getGuid());
 }
 driver=driver.replace(",","+");
 for(var q:g.getKeyformsOnGrid()){
 var ff=d.getKeyForm(q.b());float amount=0,bend=0,opening=0,side=0;
 for(var kk:q.a().a()){if(params.get(kk.getParameterGuid()).equals("ParamMouth"))opening=kk.getValue();if(params.get(kk.getParameterGuid()).equals("ParamLipsSide"))side=kk.getValue();if(params.get(kk.getParameterGuid()).equals("ParamLHead"))bend=Math.max(0,-kk.getValue());if(Math.abs(kk.getValue())>Math.abs(amount))amount=kk.getValue();}
 if(fill)ff.setOpacity(amount==0?0:name.startsWith("FillTemple")?.35f:1);
 float[] pos=local.clone();
 for(int i=0;i<pos.length;i+=2){
 float a=uv[i],b=uv[i+1];
 if(finger){
 double reach=Math.max(0,b-(name.contains("Thumb")?855:867));
 float sign=name.endsWith("R")?1:-1;
 a+=sign*amount*reach*(name.contains("Thumb")?.035f:name.contains("Little")?-.04f:.015f);
 b-=Math.abs(amount)*reach*.025f;
 }
 if(name.startsWith("ArtLip")){
 amount=opening;pos[i+1]-=side*.32f;pos[i]=.5f+(pos[i]-.5f)*(1+1.05f*amount)/(1+6.25f*amount)+amount*6/(3.2f+20*amount);continue;
 }
 if(fill&&amount!=0&&name.startsWith("FillBehind")&&!name.endsWith("Collar")){
 a=x+w*.5f+(a-x-w*.5f)*1.04f;b=y+h*.5f+(b-y-h*.5f)*1.18f;
 }
 if(target.equals("WarpCrown"))b+=bend*Math.max(0,b-82)*.32f;
 if(target.startsWith("WarpLid"))a-=amount*20;
 if(target.equals("WarpNose"))a-=amount*13;
 if(a!=uv[i]||b!=uv[i+1]){
 var vec=parent.transformCanvasToLocal(new GVector2(a,b),new GVector2(),0);pos[i]=vec.getX();pos[i+1]=vec.getY();
 }
 }
 ff.setPositions(pos);
 }
 }
}
 }
 static void build()throws Exception{
 File rig=dir.resolve("../rig-v1/NagiBaseRig.cmo3").toFile();
 original=CModelSource.Companion.a(rig,false);rest=original.createModelInstance(RenderType.NORMAL);original.updateModelInstances();
 m=CModelSource.Companion.a(rig,false);
 atlas=new CTextureAtlas(m,"Body",2048,2048);m.getTextureManager().addTextureAtlas(atlas,0);
 for(boolean f:new boolean[]{false,true}){
 Path p=dir.resolve("../parts-v1");var csv=Files.readAllLines(p.resolve(f?"reserve.csv":"layers.csv"));
 var doc=com.live2d.graphics.psd.CPsdDocument.a.a(p.resolve(f?"Reserve.psd":"NagiBaseRig.psd").toFile(),false,false);
 int i=0;for(var l:doc.h()){
 if(!csv.get(++i).startsWith(l.k()+","))throw new IOException();
 parts.add(new Part(csv.get(i),l.c().getBufferedImage(),f));}
 }
 parts.sort(Comparator.comparingInt(a->-a.h));
 for(var p:parts)p.add();
 m.setup();
 var cl=Class.forName("com.live2d.util.a.a");atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,cl).invoke(atlas,true,true,cl.getMethod("e").invoke(null));
 var out=dir.resolve("NagiBaseMesh.cmo3").toFile();
 if(!m.saveModel(out,false))throw new IOException();
 m=CModelSource.Companion.a(out,false);var model=m.createModelInstance(RenderType.NORMAL);m.updateModelInstances();
 for(var p:parts){
 var a=model.getArtMesh(p.id).getCalculatedForm().getPositions();double err=0;
 for(int i=0;i<a.length;i++)err=Math.max(err,Math.abs(a[i]-p.uv[i]));
 if(!(err<.03))System.out.println(p.name+" "+err+" "+a[0]+" "+a[1]);
 }
 audit(model);
 try(var outlog=new PrintWriter(dir.resolve("coverage.csv").toFile())){outlog.println("fill,activeFrames,addedPixelFrames");for(var p:parts)if(p.fill)outlog.println(p.name+","+p.on+","+p.added);}
 System.out.println("Done "+parts.size());
 }
 static int W=1184,H=1586,N=W*H;
 static int[] fillAt=new int[N],result=new int[N],owner=new int[N],queue=new int[N],prev=new int[N];
 static byte[] mask=new byte[N];
 static int overlap,covered,hidden,inverted;
 static void paint(Part p,CModel model,int index){
 var f=model.getArtMesh(p.id).getCalculatedForm();
 float alpha=f.getOpacity();if(alpha<=0)return;
 float[] xy=f.getPositions(),uv=p.uv;
 for(int z=0;z<p.tri.length;z+=3){
 int a=p.tri[z]*2,b=p.tri[z+1]*2,c=p.tri[z+2]*2;
 double x=xy[a],y=xy[a+1],u=xy[b]-x,v=xy[b+1]-y,r=xy[c]-x,s=xy[c+1]-y,det=u*s-v*r;
 if(!Double.isFinite(det))throw new Error(p.name);
 if(det<=0){inverted++;continue;}
 int end=Math.min(W,(int)Math.ceil(x+Math.max(0,Math.max(u,r)))),bot=Math.min(H,(int)Math.ceil(y+Math.max(0,Math.max(v,s))));
 int start=Math.max(0,(int)Math.floor(x+Math.min(0,Math.min(u,r))));
 for(int j=Math.max(0,(int)Math.floor(y+Math.min(0,Math.min(v,s))));j<bot;j++)for(int i=start;i<end;i++){
 int k=j*W+i;if(owner[k]==index)continue;
 double l=((i+.5-x)*s-(j+.5-y)*r)/det,t=((j+.5-y)*u-(i+.5-x)*v)/det;
 if(l< -1e-7||t< -1e-7||l+t>1.0000001)continue;
 int ix=(int)Math.floor(uv[a]-p.x+l*(uv[b]-uv[a])+t*(uv[c]-uv[a])),iy=(int)Math.floor(uv[a+1]-p.y+l*(uv[b+1]-uv[a+1])+t*(uv[c+1]-uv[a+1]));
 if(ix<0||iy<0||ix>=p.w||iy>=p.h)continue;
 int col=p.rgba[iy*p.w+ix],opacity=Math.round((col>>>24)*alpha);
 if(opacity==0)continue;
 owner[k]=index;
 if(opacity>=128){
 if(p.fill){mask[k]|=2;fillAt[k]=index;}
 else{if((mask[k]&1)>0&&(mask[k]&4)==0){overlap++;mask[k]|=4;}mask[k]|=1;}
 }
 int bg=result[k],under=bg>>>24;
 if(under==0||opacity==255)result[k]=(opacity<<24)|(col&0xffffff);
 else{
 double factor=under*(1-opacity/255.),weight=opacity/(opacity+factor);
 int out=(int)Math.round(opacity+factor)<<24;
 for(int h=0;h<=16;h+=8)out|=(int)Math.round(((col>>h)&255)*weight+((bg>>h)&255)*(1-weight))<<h;
 result[k]=out;
 }
 }
 }
 }
 static int[] holes(int bits,BufferedImage evidence){
 int count=0,area=0,max=0;
 int[] neighbors={-1,1,-W,W};
 for(int i=0;i<N;i++){
 if((mask[i]&(bits|8))!=0)continue;
 int size=1;queue[0]=i;mask[i]|=8;boolean open=false;
 for(int pos=0;pos<size;pos++){
 int k=queue[pos];if(k<W||k>=N-W||k%W==0||k%W==W-1)open=true;
 for(int d:neighbors){int h=k+d;if(h>=0&&h<N&&(mask[h]&(bits|8))==0){mask[h]|=8;queue[size++]=h;}}
 }
 if(!open){count++;area+=size;max=Math.max(max,size);if(evidence!=null)for(int j=0;j<size;j++)evidence.setRGB(queue[j]%W,queue[j]/W,0xffff0040);}
 }
 for(int i=0;i<N;i++)mask[i]&=7;
 return new int[]{count,area,max};
 }
 static void audit(CModel model)throws Exception{
 if(model.getAllArtMeshes().size()!=144)throw new Error();
 var cache=m.getTextureManager().getTextureAtlases().get(0);
 if(cache.getCachedAtlasImage()==null){var cl=Class.forName("com.live2d.util.a.a");cache.getClass().getMethod("updateTexture",boolean.class,boolean.class,cl).invoke(cache,true,true,cl.getMethod("e").invoke(null));}
 cache.getCachedAtlasImage().getImage().writeImage(new File("atlas.png"));var image=ImageIO.read(new File("atlas.png"));
 parts.sort(Comparator.comparingInt(p->p.order));
 try(var log=new PrintWriter(dir.resolve("mesh.csv").toFile())){
 log.println("mesh,parent,driver,order,vertices,triangles,textureX,textureY,width,height,atlasDiff");
 for(var p:parts){
 var src=model.getArtMesh(p.id).getSource();
 if(!Arrays.equals(src.getIndices(),p.tri)||!Arrays.equals(src.getUvs(),p.uv))throw new Error(p.name);
 int[] samples=image.getRGB(p.tx,p.ty,p.w,p.h,null,0,p.w);int diff=0;
 for(int i=0;i<samples.length;i++)if(samples[i]!=p.rgba[i]&&((samples[i]|p.rgba[i])>>>24)>0)diff++;
 p.raw=p.rgba;p.rgba=samples;
 log.println(p.name+","+p.target+","+p.driver+","+p.order+","+p.uv.length/2+","+p.tri.length/3+","+p.tx+","+p.ty+","+p.w+","+p.h+","+diff);
 }}
 if(model.getAllDeformers().size()!=187||m.getParameterSourceSet().getSources().size()!=136)throw new Error("rig");
 var poses=Files.readAllLines(Path.of("poses.txt"));String[] ids=poses.remove(0).split(" ");
 poses.add(0,"idle 0"+" 0".repeat(ids.length));
 var orig=ImageIO.read(dir.resolve("../front-v1/idle.png").toFile());
 var buf=new BufferedImage(W,H,BufferedImage.TYPE_INT_ARGB);
 var small=new BufferedImage(W/2,H/2+1,BufferedImage.TYPE_3BYTE_BGR);
 var g=small.createGraphics();g.setRenderingHint(java.awt.RenderingHints.KEY_INTERPOLATION,java.awt.RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 try(var movie=new BufferedOutputStream(new FileOutputStream("preview.bgr"));var log=new PrintWriter(dir.resolve("frames.csv").toFile())){
 log.println("motion,frame,beforeArea,afterArea,holes,largest,overlap,added,behind,inversions,maskChange,active");
 for(String line:poses){
 String[] a=line.split(" ");String key=a[0];int frame=Integer.parseInt(a[1]);
 for(int i=0;i<ids.length;i++)for(var instance:List.of(rest,model))instance.getParameterSet().setValue(new CParameterId(ids[i]),Float.parseFloat(a[i+2]));
 original.updateModelInstances();m.updateModelInstances();
 for(var d:rest.getAllDeformers()){
 var other=model.getDeformer(d.getId());
 if(d instanceof CWarpDeformer w){
 if(!Arrays.equals(w.getCalculatedForm().getPositions(),((CWarpDeformer)other).getCalculatedForm().getPositions()))throw new Error(d.getId().toString());
 }else{
 var r=((CRotationDeformer)d).getCalculatedForm();var o=((CRotationDeformer)other).getCalculatedForm();
 if(r.getOriginX()!=o.getOriginX()||r.getOriginY()!=o.getOriginY()||r.getAngle()!=o.getAngle()||r.getScale()!=o.getScale())throw new Error(d.getId().toString());
 }}
 Arrays.fill(owner,0);Arrays.fill(mask,(byte)0);Arrays.fill(result,0);overlap=covered=hidden=inverted=0;int i=0,active=0;
 for(var p:parts){paint(p,model,++i);if(p.fill&&model.getArtMesh(p.id).getCalculatedForm().getOpacity()>0){active++;p.on++;}}
 int changes=0;for(i=0;i<N;i++){if((mask[i]&3)==2){covered++;parts.get(fillAt[i]-1).added++;}if((mask[i]&3)==3)hidden++;int now=mask[i]&3;if(now>0)now=1;if(frame>0&&prev[i]!=now)changes++;prev[i]=now;}
 buf.setRGB(0,0,W,H,result,0,W);
 if(key.equals("idle")){
 int rawDiff=0;int[] atlasRender=result;result=new int[N];Arrays.fill(owner,0);i=0;
 for(var p:parts){var cachePixels=p.rgba;p.rgba=p.raw;paint(p,model,++i);p.rgba=cachePixels;}
 for(int j=0;j<H;j++)for(i=0;i<W;i++){int ref=i<96||i>=W-96?0:orig.getRGB(i-96,j),col=result[j*W+i];if(ref!=col&&((ref|col)>>>24)>0)rawDiff++;}
 result=atlasRender;overlap=0;Arrays.fill(mask,(byte)0);for(i=0;i<N;i++)if((result[i]>>>24)>=128)mask[i]=1;
 var diffView=new BufferedImage(W,H,BufferedImage.TYPE_INT_RGB);
 int diff=0,max=0,ad=0,vis=0,peak=0;
 for(int j=0;j<H;j++)for(i=0;i<W;i++){
 int ref=i<96||i>=W-96?0:orig.getRGB(i-96,j),col=result[j*W+i];if(ref!=col&&((ref|col)>>>24)>0){if((ref>>>24)!=(col>>>24))ad++; int md=0;for(int sh=0;sh<24;sh+=8)for(int bg:new int[]{0,255})md=Math.max(md,Math.abs(Math.round((((ref>>sh)&255)-bg)*(ref>>>24)/255f)-Math.round((((col>>sh)&255)-bg)*(col>>>24)/255f)));if(md>0){vis++;diffView.setRGB(i,j,Math.min(255,md*80)*0x010101);}peak=Math.max(peak,md);diff++;for(int off=0;off<=24;off+=8)max=Math.max(max,Math.abs(((ref>>off)&255)-((col>>off)&255)));}}
 System.out.println("idle "+diff+" max "+max+" alpha "+ad+" visual "+vis+" peak "+peak);
 ImageIO.write(buf,"png",dir.resolve("idle.png").toFile());
 ImageIO.write(diffView,"png",dir.resolve("difference.png").toFile());
 Files.writeString(dir.resolve("idle.csv"),"sourceMismatch,atlasMismatch,alphaMismatch,visibleDiff,visibleMax\n"+rawDiff+","+diff+","+ad+","+vis+","+peak+"\n");
 }else{
 g.setColor(java.awt.Color.WHITE);g.fillRect(0,0,W/2,H/2+1);g.drawImage(buf,0,0,W/2,H/2,null);g.setColor(java.awt.Color.BLACK);g.drawString(key+" "+frame,15,25);
 movie.write(((DataBufferByte)small.getRaster().getDataBuffer()).getData());
 }
 boolean pick=frame==switch(key){case "wave"->41;case "explain"->25;case "bow"->40;case "shift"->28;case "turn"->23;case "mouth"->28;default->0;};
 if(pick){for(int j=0;j<N;j++){if((mask[j]&3)==2)buf.setRGB(j%W,j/W,0xff00bd83);if((mask[j]&4)!=0)buf.setRGB(j%W,j/W,0xff3573db);}}
 int[] before=holes(1,null),after=holes(3,pick?buf:null);
 log.println(key+","+frame+","+before[1]+","+after[1]+","+after[0]+","+after[2]+","+overlap+","+covered+","+hidden+","+inverted+","+changes+","+active);
 if(pick){for(String id:new String[]{"ArtLipUpper","ArtNose","ArtScleraR","ArtFace","ArtJaw"}){var pts=model.getArtMesh(new CDrawableId(id)).getCalculatedForm().getPositions();System.out.print(id+" "+Math.round(pts[0])+","+Math.round(pts[1])+" ");}System.out.println(line.substring(0,9)+" "+Arrays.toString(after));ImageIO.write(buf,"png",new File(key+".png"));log.flush();}
 }
 }
 }
 public static void main(String[]args){try{dir=Path.of(args[0]);build();}catch(Throwable t){t.printStackTrace();System.exit(1);}System.exit(0);}
}
