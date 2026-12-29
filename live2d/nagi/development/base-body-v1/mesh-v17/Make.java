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
 // All distances below are canvas pixels. Joint centres and projected lengths come from rig v1.
 static Map<String,float[]> ranges=new HashMap<>();
 static String hand="ParamAWristR,ParamPad,ParamCup";
 static float clamp(float q){return Math.max(0,Math.min(1,q));}
 static float position(Map<String,Float> keys,String id){
 var r=ranges.get(id);return r[0]+r[1]*keys.getOrDefault(id,0f);
 }
 static void extra(String id,String parent,String driver,int order,int x,int y,int w,int h,int color,String kind){
 var tile=new BufferedImage(w,h,BufferedImage.TYPE_INT_ARGB);
 var g=tile.createGraphics();g.setRenderingHint(java.awt.RenderingHints.KEY_ANTIALIASING,java.awt.RenderingHints.VALUE_ANTIALIAS_ON);
 g.setColor(new java.awt.Color(color));
 switch(kind){
 case "tone" -> {
 // Clip the local tone to the original cranium. Let it recede toward the lit temple.
 var cap=parts.stream().filter(p->p.name.equals("ArtCranium")).findFirst().orElseThrow();
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
 int al=cap.rgba[j*w+i]>>>24;
 float u=i/(float)w,v=j/(float)h;
 float weight=clamp((.94f-.58f*u-v)*4.2f)*clamp((1-v)*6);
 tile.setRGB(i,j,(Math.round(al*weight)<<24)|color);
 }
 }
 case "neck" -> {
 g.setColor(new java.awt.Color(0x596378));g.fillOval(0,0,w,h);
 g.setColor(new java.awt.Color(0xe2e6ee));g.fillOval(1,0,w-2,h-1);
 g.setColor(new java.awt.Color(0x807a83));g.fillOval(4,0,w-8,h-5);
 g.setColor(new java.awt.Color(color));g.fillOval(5,0,w-10,h-6);
 }
 case "soft" -> {
 g.scale(w,h);
 g.setPaint(new java.awt.RadialGradientPaint(.5f,.5f,.5f,new float[]{0,.69f,1},new java.awt.Color[]{new java.awt.Color(color),new java.awt.Color(color),new java.awt.Color(color,true)}));g.fillRect(0,0,1,1);
 }
 case "lid" -> {g.setStroke(new java.awt.BasicStroke(3f,1,1));g.draw(new java.awt.geom.QuadCurve2D.Float(2,2,w*.5f,h+1,w-2,2));}
 case "mouth" -> {g.fillOval(0,0,w,h);g.setClip(new java.awt.geom.Ellipse2D.Float(0,0,w,h));g.setColor(new java.awt.Color(0xd47b83));g.fillOval(1,(int)(h*.62f),w-2,h*3/4);}
 case "digit","palm" -> {
 var inner=new java.awt.Color(0xf3ccbb);var edge=new java.awt.Color(id.contains("Tip")?0x805344:0x996654);
 g.setPaint(new java.awt.LinearGradientPaint(0,0,w,0,new float[]{0,.21f,.33f,.67f,.81f,1},new java.awt.Color[]{inner,inner,edge,edge,id.contains("Tip")?edge:inner,id.contains("Tip")?edge:inner}));
 g.fillRoundRect(0,0,w,h,h,h);
 g.setPaint(new java.awt.LinearGradientPaint(0,0,0,h,new float[]{0,.25f,.69f,1},new java.awt.Color[]{new java.awt.Color(0xe0aa96),new java.awt.Color(color),new java.awt.Color(0xf8d5c9),new java.awt.Color(0xd49c87)}));
 g.fillRoundRect(1,1,w-2,h-2,h-2,h-2);
 if(kind.equals("palm")){
 g.setColor(new java.awt.Color(159,86,66,65));g.draw(new java.awt.geom.QuadCurve2D.Float(38,10,43,23,59,25));
 g.setColor(new java.awt.Color(255,238,219,65));g.fillOval(45,28,28,11);
 }
 }
 default -> g.fillOval(0,0,w,h);
 }
 g.dispose();
 var p=new Part(id+","+parent+","+(x-96)+","+y+",0,0,0,"+order,tile,false);
 p.kind=kind;p.driver=driver;p.fill=kind.equals("neck")||kind.equals("back")||kind.equals("soft");p.name="V2"+id;p.id=new CDrawableId(p.name);
 parts.add(p);
 }
 static void additions()throws Exception{
 for(String row:Files.readAllLines(Path.of("ranges.txt"))){
 var a=row.split(" ");ranges.put(a[0],new float[]{Float.parseFloat(a[1]),Float.parseFloat(a[2])});}
 for(String digit:List.of("Thumb","Index","Middle","Ring","Little")){
 for(String link:List.of("Base","Mid","End","Tip")){
 if(digit.equals("Thumb")&&link.equals("End"))continue;
 String bone=digit+link+"R",params=hand+",ParamL"+bone;
 if(ranges.containsKey("ParamV"+bone))params+=",ParamV"+bone;
 extra(bone,"Rot"+bone,params,link.equals("Base")?160:169,380,860,44,16,0xf6d2c4,"digit");
 }}
 extra("Spread","RotPalmR",hand+",ParamLPalmR",163,375,800,96,52,0xf6d2c4,"palm");
 extra("Wrist","RotPalmR",hand,153,387,788,40,40,0xf9d7c9,"back");
 extra("Elbow","RotWristR","ParamAWristR,ParamAElbowR",148,430,579,52,52,0xf9d7c9,"back");
 extra("NeckBase","WarpCrown","ParamLHead",204,548,266,88,64,0xf8d8cc,"neck");
 extra("Web","WarpPalmR",hand+",ParamAElbowR",147,387,841,36,52,0xf6cebd,"back");
 extra("LowerBed","WarpCrown","ParamMouth,ParamAHead,ParamLHead",217,568,245,52,50,0xf7d4c4,"soft");
 extra("JawJoin","WarpCrown","ParamAHead,ParamLHead",216,561,252,65,43,0xf6d3c3,"soft");
 extra("Forehead","WarpCrown","ParamLHead",217,535,153,116,44,0xf8d9ca,"soft");
 extra("Crease","RotWristR","ParamAWristR,ParamAElbowR",154,427,576,58,58,0xf8d6c7,"soft");
 extra("Cap","RotElbowR","ParamAElbowR",161,448,385,60,60,0x416bab,"back");
 for(String s:List.of("R","L")){
 int cx=s.equals("R")?553:635;
 extra("EarJoin"+s,"WarpCrown","ParamAHead",203,s.equals("R")?505:632,207,47,70,0xfcdacc,"soft");
 extra("Cheek"+s,"WarpCrown","ParamLHead,ParamAHead",216,s.equals("R")?536:603,251,45,37,0xf7d5c6,"soft");
 extra("Socket"+s,"WarpCrown","ParamAHead,ParamLHead,ParamBlink",217,cx-34,189,68,61,0xf7d4c4,"soft");
 extra("BrowBed"+s,"WarpCrown","ParamAHead,ParamLHead",224,cx-35,194,70,28,0xf6d3c3,"soft");
 extra("EyeBed"+s,"WarpCrown","ParamBlink,ParamAHead,ParamLHead",226,cx-35,204,70,50,0xf6d3c3,"soft");
 extra("Closed"+s,"WarpLid"+s,"ParamBlink,ParamLHead,ParamEyeSide"+s,292,cx-24,228,48,10,0x392c38,"lid");
 extra("Knee"+s,"RotAnkle"+s,"ParamAAnkle"+s,98,s.equals("R")?497:608,1024,75,57,s.equals("R")?0x7da7a6:0xa898be,"back");
 }
 extra("Muzzle","WarpCrown","ParamMouth,ParamAHead,ParamLHead",226,565,245,56,55,0xf7d3c1,"soft");
 extra("Oral","WarpLips","ParamMouth,ParamLipsSide",266,577,275,68,44,0x6e3947,"mouth");
 }
 static class Part{
 String kind="",name,target,driver="";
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
 if(target.equals("WarpHead")||name.equals("V2DomeTone")||name.equals("ArtCranium")||name.equals("ArtJaw"))target="WarpCrown";
 if(name.startsWith("ArtBrow"))target="WarpCrown";
 if(name.startsWith("ArtLip"))driver="ParamMouth,ParamLipsSide";
 if(target.equals("WarpCrown")&&!fill)driver="ParamLHead";
 if(kind.isEmpty()&&target.startsWith("WarpLid"))driver="ParamEyeSide"+name.substring(name.length()-1);
 if(target.equals("WarpNose"))driver="ParamNoseSide";
 boolean swap=name.endsWith("R")&&(finger||name.equals("ArtPalmR")||name.equals("FillKnucklesR"));
 if(swap)driver=driver.isEmpty()?hand:driver+","+hand;
 if(swap&&!fill)driver+=",ParamAElbowR";
 boolean ocular=kind.isEmpty()&&target.startsWith("WarpLid");
 if(name.matches("Art(Ear.|NeckShadow|Neck|Collar)"))driver="ParamLHead";
 if(name.startsWith("ArtEar"))driver+=",ParamAHead";
 if(name.equals("ArtShirtChest"))driver="ParamAElbowR";
 if(name.equals("ArtForearmR"))driver="ParamAWristR";
 if(name.startsWith("ArtThigh"))driver="ParamAKnee"+name.substring(name.length()-1);
 if(name.startsWith("ArtSleeve")&&name.endsWith("R"))driver="ParamAElbowR";
 if(name.equals("ArtShirtChest"))driver+=",ParamLHead";
 if(name.startsWith("ArtSleeve"))driver=driver.isEmpty()?"ParamLHead":driver+",ParamLHead";
 if(ocular)driver+=",ParamBlink";
 if(target.equals("WarpCrown")&&!driver.contains("ParamAHead")&&!name.startsWith("Fill"))driver+=",ParamAHead";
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
 if(kind.isEmpty()&&target.equals("WarpCrown")&&fill&&!name.startsWith("FillTemple"))driver+=",ParamLHead";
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
 if(kind.equals("soft")&&p.getMinValue()<-.04)g.addKey(-.018f,p.getGuid());
 if(kind.equals("soft")&&p.getMaxValue()>.04)g.addKey(.018f,p.getGuid());
 if(p.getMaxValue()>.14)g.addKey(.12f,p.getGuid());
 }
 if((swap||name.equals("V2Web"))&&k.equals("ParamAElbowR")){g.addKey(.155f,p.getGuid());g.addKey(.325f,p.getGuid());}
 if(swap&&!fill&&k.equals("ParamAElbowR")){g.addKey(.24f,p.getGuid());g.addKey(.212f,p.getGuid());g.addKey(.16f,p.getGuid());g.addKey(.292f,p.getGuid());if(name.equals("ArtPalmR"))g.addKey(.175f,p.getGuid());}
 if(swap&&k.equals("ParamAWristR")){if(!fill)g.addKey(.064f,p.getGuid());g.addKey(.049f,p.getGuid());g.addKey(.038f,p.getGuid());g.addKey(.105f,p.getGuid());}
 if(k.equals("ParamAWristR")&&(swap||!kind.isEmpty())){g.addKey(.139f,p.getGuid());g.addKey(.145f,p.getGuid());}
 if((name.startsWith("ArtEar")||name.startsWith("V2EarLight"))&&k.equals("ParamAHead"))g.addKey(name.endsWith("R")?.84f:-.84f,p.getGuid());
 if(name.equals("V2EarJoinL")&&k.equals("ParamAHead")){g.addKey(-.55f,p.getGuid());g.addKey(-.74f,p.getGuid());}
 if(kind.equals("digit")&&name.contains("Base")&&k.equals("ParamAWristR")){g.addKey(.31f,p.getGuid());g.addKey(.374f,p.getGuid());}
 if((kind.equals("digit")||kind.equals("palm"))&&k.equals("ParamPad")){g.addKey(.19825f,p.getGuid());g.addKey(.385f,p.getGuid());}
 if(k.equals("ParamPad")){g.addKey(.022f,p.getGuid());g.addKey(.054f,p.getGuid());}
 if(k.equals("ParamCup")||k.equals("ParamPad")){g.addKey(.067f,p.getGuid());g.addKey(.11f,p.getGuid());}
 if(k.equals("ParamLHead")&&(name.equals("ArtCranium")||name.equals("V2DomeTone")))g.addKey(-.50f,p.getGuid());
 if(k.equals("ParamLHead")&&name.equals("ArtShirtChest"))g.addKey(-.87f,p.getGuid());
 if(k.equals("ParamLHead")&&(name.startsWith("ArtSleeve")||name.equals("ArtShirtChest")))g.addKey(-.48f,p.getGuid());
 if(k.equals("ParamLHead")&&name.startsWith("ArtSleeve")){g.addKey(-.10f,p.getGuid());if(name.endsWith("R"))g.addKey(-.96f,p.getGuid());}
 if(k.equals("ParamLHead")&&name.equals("V2NeckBase")){g.addKey(-.25f,p.getGuid());g.addKey(-.83f,p.getGuid());}
 if(k.equals("ParamLHead")&&name.startsWith("ArtBrow"))g.addKey(-.035f,p.getGuid());
 if(k.equals("ParamBlink"))for(float t:new float[]{.5f,.75f,.9f,.96f})g.addKey(t,p.getGuid());
 if(k.equals("ParamMouth")&&!fill)for(float t:new float[]{.05f,.12f,.25f,.5f,.75f})g.addKey(t,p.getGuid());
 }
 driver=driver.replace(",","+");
 for(var q:g.getKeyformsOnGrid()){
 var ff=d.getKeyForm(q.b());float amount=0,bend=0,opening=0,side=0;
 for(var kk:q.a().a()){if(params.get(kk.getParameterGuid()).equals("ParamMouth"))opening=kk.getValue();if(params.get(kk.getParameterGuid()).equals("ParamLipsSide"))side=kk.getValue();if(params.get(kk.getParameterGuid()).equals("ParamLHead"))bend=Math.max(0,-kk.getValue());if(Math.abs(kk.getValue())>Math.abs(amount))amount=kk.getValue();}
 if(fill)ff.setOpacity(amount==0?0:name.startsWith("FillTemple")?.35f:1);
 Map<String,Float> keys=new HashMap<>();
 for(var kk:q.a().a())keys.put(params.get(kk.getParameterGuid()),kk.getValue());
 float flex=keys.getOrDefault("ParamAWristR",0f),lift=keys.getOrDefault("ParamAElbowR",0f);
 float show=Math.max(clamp((Math.max(keys.getOrDefault("ParamCup",0f),keys.getOrDefault("ParamPad",0f))-.067f)/.043f),clamp((flex-.139f)/.006f));
 show=Math.max(show,clamp((keys.getOrDefault("ParamPad",0f)-.022f)/.032f));
 float blink=keys.getOrDefault("ParamBlink",0f),yaw=Math.abs(keys.getOrDefault("ParamAHead",0f));
 float turn=keys.getOrDefault("ParamAHead",0f);
 float eye=keys.getOrDefault("ParamEyeSide"+name.substring(name.length()-1),0f);
 if(swap)ff.setOpacity((fill?Math.abs(keys.getOrDefault(driver.split("\\+")[0],0f))>0?1:0:1)*(1-show));
 if(name.startsWith("ArtEar"))ff.setOpacity(1-clamp(((name.endsWith("R")?-1:1)*turn-.28f)/.66f));
 if(name.startsWith("ArtNeck"))ff.setOpacity(1-.65f*clamp((bend-.52f)*2.25f));
 if(ocular)ff.setOpacity(1-clamp((blink-.5f)*2));
 if(name.equals("FillShoulderR"))ff.setOpacity(clamp(Math.abs(lift)*5));
 if(name.startsWith("ArtLip"))ff.setOpacity(1-clamp(opening*5));
 if(!kind.isEmpty())ff.setOpacity(switch(kind){
 case "digit","palm"->show;
 case "lid"->clamp((blink-.5f)*2);
 case "mouth"->clamp(opening*5);
 default->switch(name){
 case "V2Wrist"->show;
 case "V2Elbow"->clamp(Math.max(Math.abs(flex),Math.abs(lift))*4);
 case "V2Cap"->clamp(lift*4);
 case "V2Web"->(1-show)*clamp(Math.max(keys.getOrDefault("ParamPad",0f)/.055f,(flex-.03f)/.09f));
 case "V2NeckBase"->clamp((bend-.25f)/.58f);
 case "V2JawJoin"->clamp(yaw*7);
 case "V2LowerBed"->clamp(Math.max(opening,Math.max(yaw,bend))*65);
 case "V2Forehead"->bend;
 case "V2DomeTone"->.27f*clamp((bend-.45f)/.55f);
 case "V2EarLightR","V2EarLightL"->.92f*clamp((name.endsWith("R")?turn:-turn));
 case "V2CheekR","V2CheekL"->clamp(Math.max(bend,yaw)*60);
 case "V2EarJoinR","V2EarJoinL"->clamp((name.endsWith("R")?turn:-turn)*12);
 case "V2SocketR","V2SocketL"->clamp(Math.max(yaw,Math.max(bend,blink))*65);
 case "V2Crease"->clamp(flex*3)*.93f;
 default->clamp(Math.max(Math.max(blink,yaw),Math.max(bend,Math.max(opening,Math.abs(amount))))*8);
 };
 });
 float[] pos=local.clone();
 for(int i=0;i<pos.length;i+=2){
 float a=uv[i],b=uv[i+1]; float u=(a-x)/w,v=(b-y)/h;
 if(kind.equals("digit")||kind.equals("palm")){
 boolean palm=kind.equals("palm");
 String bone=palm?"PalmR":name.substring(2);
 float len=position(keys,"ParamL"+bone),vertical=ranges.containsKey("ParamV"+bone)?position(keys,"ParamV"+bone):0;
 float radius=palm?23:bone.contains("Base")?9:bone.startsWith("Thumb")?7.4f:bone.startsWith("Little")?5.1f:6.27f;
 float press=keys.getOrDefault("ParamPad",0f);
 float offer=clamp(1-Math.abs(press-.054f)/.013f)+clamp((press-.19825f)/.18675f);
 offer*=clamp((.374f-flex)/.064f);
 if(bone.contains("Base")&&!bone.startsWith("Thumb"))radius-=offer*1.7f;
 if(palm)radius-=(4.9f*clamp(1-Math.abs(press-.054f)/.013f)+5.5f*clamp(1-Math.abs(press-.19825f)/.18675f)+2.1f*clamp(1-Math.abs(press-.385f)/.18675f))*clamp((.374f-flex)/.064f);
 float along=(u-.5f)*(Math.max(3,Math.abs(len))+radius*(palm?1.14f:1.85f))+len*.5f;
 float curl=clamp(1-Math.abs(keys.getOrDefault("ParamPad",0f)-.19825f)/.08f);
 float tip=bone.contains("Tip")?1:bone.contains("Mid")?.35f:.7f;
 float curlOffset=(!palm&&!bone.contains("Base")&&flex<=.139f)?tip*curl:0;
 along-=2.8f*curlOffset;
 // Shorten the projected thumb surface around the first turn of the palm.
 if(bone.startsWith("Thumb")&&flex<=.139f){along-=tip*curl*4.4f;radius-=curl*1.65f;}
 float first=clamp(1-Math.abs(keys.getOrDefault("ParamPad",0f)-.054f)/.013f);
 if(!palm&&flex<=.139f&&bone.startsWith("Thumb"))along-=first*tip*2.5f;
 float settle=(!palm&&!bone.contains("Base")&&flex<=.139f)?tip*first:0;
 along-=settle*1.6f;
 pos[i]=along;pos[i+1]=vertical*u+1.5f*settle+1.45f*curlOffset+radius*(2*v-1)*(bone.contains("Tip")?1-.21f*u:palm?.75f+.32f*u:1);continue;
 }
 if(kind.equals("mouth")){
 pos[i]=.5f+((.5f-v)*(1.98f+19.1f*opening)+1.65f*(2*u-1)*(2*u-1))/(3.2f+20*opening);
 pos[i+1]=.5f+(u-.5f)*(.62f+.23f*opening)-side*.34f;continue;
 }
 if(kind.equals("lid")){
 pos[i]=.5f+((.5f-v)*8-bend*(1.4f+(u-.5f)*(name.endsWith("R")?16:-16)))/(34-31*blink);
 pos[i+1]=u-eye*.51f;continue;
 }
 if(name.startsWith("V2Knee")){pos[i]=(u-.5f)*44;pos[i+1]=(v-.5f)*73;continue;}
 if(name.equals("V2Crease")){pos[i]=(u-.5f)*38;pos[i+1]=(v-.5f)*40;continue;}
 if(name.matches("V2(Wrist|Elbow|Cap)")){float scale=name.equals("V2Wrist")?1:name.equals("V2Cap")?.89f:.96f;pos[i]=(u-.5f)*w*scale;pos[i+1]=(v-.5f)*h*scale;continue;}

 if(finger){
 double reach=Math.max(0,b-(name.contains("Thumb")?855:867));
 float sign=name.endsWith("R")?1:-1;
 a+=sign*keys.get(driver.split("\\+")[0])*reach*(name.contains("Thumb")?.035f:name.contains("Little")?-.04f:.015f);
 b-=Math.abs(keys.get(driver.split("\\+")[0]))*reach*.025f;
 }
 if(name.startsWith("ArtLip")){
 amount=opening;pos[i+1]-=side*.32f;pos[i]=.5f+(pos[i]-.5f)*(1+1.05f*amount)/(1+6.25f*amount)+amount*6/(3.2f+20*amount);continue;
 }
 if(fill&&amount!=0&&name.startsWith("FillBehind")&&!name.endsWith("Collar")){
 a=x+w*.5f+(a-x-w*.5f)*1.04f;b=y+h*.5f+(b-y-h*.5f)*1.18f;
 }

 if(name.startsWith("V2EarLight")){a+=turn*4.7f;b-=Math.abs(turn)*5;
 float lower=clamp((Math.abs(turn)-.84f)/.16f)*clamp((v-.78f)/.18f);
 b-=lower*7.8f;a+=turn*lower*5;}
 if(name.startsWith("ArtEar")){b+=bend*18;float near=clamp(turn*(name.endsWith("R")?1:-1));
 float profile=clamp((near-.84f)/.16f);
 float lobe=profile*clamp((v-.74f)/.16f);
 float rim=name.endsWith("R")?1-u:u;
 a-=turn*profile*rim*14*clamp(1-Math.abs(v-.705f)/.127f);
 b-=lobe*3.8f;a+=turn*lobe*2.8f;
 a-=turn*profile*clamp((.47f-rim)/.32f)*clamp((v-.35f)/.28f)*2.3f;
 b-=profile*(3+4*v);a-=profile*turn*(2.6f+(name.endsWith("R")?7.4f:4.5f)*clamp((.96f-v)/.25f)*clamp((v-.24f)/.19f))*(name.endsWith("R")?1-u:u);
 float inner=name.endsWith("R")?u:1-u;
 a+=turn*6-(name.endsWith("R")?1:-1)*near*inner*5*clamp((v-.12f)*5)*clamp((.94f-v)*5);a+=bend*(name.endsWith("R")?5:-5);}
 if(name.startsWith("V2EarJoin"))b-=clamp((248-b)/35)*8;
 if(name.startsWith("V2EarJoin"))a+=(u-.5f)*5+(name.endsWith("R")?1:-1)*clamp((b-242)/32)*11;
 if(name.equals("V2EarJoinR"))a+=2.6f*clamp((turn-.68f)/.32f)*clamp(1-Math.abs(b-260)/12);
 if(name.equals("V2EarJoinL")){
 float seam=clamp((-turn-.55f)/.19f)*clamp((v-.46f)/.36f);
 a-=seam*4;b+=seam*4;
 }
 if(name.startsWith("FillTemple"))a+=Math.abs(amount)*(name.endsWith("R")?19:-19);

 if(name.equals("ArtShirtChest")){
 float shoulder=clamp(lift*1.7f)*clamp((516-a)/39)*clamp((435-b)/46);
 a+=shoulder*9;b+=shoulder*7;
 float sideDist=Math.abs(a-592);
 // Ease from the return contour to the deep bow without moving the arm joint.
 float peak=clamp((bend-.87f)/.13f);

 b+=clamp((bend-.48f)/.52f)*clamp((432-b)/48)*(14*clamp((sideDist-80)/31)+9*clamp((sideDist-80)/11)*clamp((115-sideDist)/22)+10*clamp(1-Math.abs(sideDist-87)/11)-15*clamp(1-Math.abs(sideDist-110)/21)-4*clamp(1-Math.abs(sideDist-96)/13)+5.6f*clamp(1-Math.abs(sideDist-81)/10)+(1-peak)*1.2f*clamp(1-Math.abs(sideDist-84)/7)+peak*(14.4f*clamp(1-Math.abs(sideDist-79)/11)+(a>592?1.8f*clamp(1-Math.abs(sideDist-104)/9):0)));
 }
 if(name.startsWith("ArtSleeve")&&name.endsWith("R")){
 float close=clamp((470-b)/53)*clamp(lift*2);
 a+=close*(3+clamp((a-456)/28)*4);b-=close*6;
 }
 if(name.startsWith("ArtSleeve")){
 float roll=clamp((bend-.1f)/.9f)*clamp((482-b)/96);
 float out=name.endsWith("R")?-1:1;
 float deep=clamp((bend-.48f)/.52f);
 if(bend>.48f)deep/=clamp((bend-.1f)/.9f);
 float inside=out<0?u:1-u;
 if(out<0)a+=out*roll*clamp((bend-.96f)/.04f)*2.75f*inside*inside*clamp((b-375)/20);
 a+=out*roll*(3+4*clamp((b-370)/34)-deep*(4+3*inside-7*inside*clamp((b-375)/20)+(1-inside)*(3-10*clamp((b-391)/32))));

 b+=roll*(4-10*clamp((b-370)/24)+deep*(5-7*clamp(1-Math.abs(u-.5f)*2)));
 }
 if(name.startsWith("ArtThigh")){
 float edge=clamp((b-993)/50);
 float offset=a-(name.endsWith("R")?532:652);
 b-=edge*clamp((18-Math.abs(offset))/9)*Math.max(0,offset*amount*.055f);

 }
 if(target.equals("WarpCrown")){
 if(name.equals("V2DomeTone")||name.equals("ArtCranium")||name.equals("ArtJaw")){
 float dome=clamp((151-b)/59)*clamp((bend-.50f)*2);
 b-=bend*dome*5;
 a+=bend*(a-592)*dome*.033f;
 }
 float chin=clamp((b-218)/88),edge=clamp((b-130)/93);
 float inward=clamp((592-a)*turn/75);
 if(name.startsWith("ArtBrow")){
 float center=name.endsWith("R")?554:636;
 float far=clamp((name.endsWith("R")?-1:1)*turn);
 a+=turn*10-(a-center)*far*.35f;
 b+=clamp((bend-.035f)/.965f)*(25+(.5f-u)*(name.endsWith("R")?-12:12));
 }else a+=turn*(chin*6+edge*inward*1.5f);
 b+=bend*(Math.max(0,b-82)*.32f-32*clamp((155-b)/73)-10*clamp((b-275)/39));
 }
 if(target.startsWith("WarpLid")){
 boolean right=name.endsWith("R");
 float far=clamp(eye*(right?-1:1)*1.34f);
 a-=eye*21-(right?-1:1)*far*3.5f+(a-(right?553:635))*.45f*far;
 float corner=clamp(((a-(right?553:635))*(right?-1:1)-6)/15);
 b+=far*(corner*1.6f-1.9f+(b-230)*.055f);
 b+=far*clamp((b-216)/26)*.85f;
 float angle=clamp(Math.abs(eye)*1.3f);
 if(name.startsWith("ArtUpperLash")){
 float outer=right?1-u:u;
 b-=angle*(b-225)*(.15f+.21f*outer);
 a-=(right?-1:1)*angle*outer*4.6f;
 }
 if(name.startsWith("ArtLidFold"))b+=angle*2.2f;
 if(name.startsWith("ArtSclera")){b-=angle*(b-230)*.16f;a-=angle*(u-.5f)*3.4f;}
 }
 if(target.equals("WarpNose"))a-=amount*13;
 if(swap){
 // Smooth the waiting silhouette in the palm frame without fading either hand.
 float pad=keys.getOrDefault("ParamPad",0f);
 // At the new wrist key interpolate the prior two shapes before adding foreshortening.
 boolean between=flex>.049f&&flex<.105f;
 float moveX=0,moveY=0;
 for(int sampleId=0;sampleId<(between?2:1);sampleId++){
 float sample=between?(sampleId==0?.049f:.105f):flex;
 float weight=between?(sampleId==0?.105f-flex:flex-.049f)/.056f:1;
 float mix=Math.max(clamp((sample-.038f)/.096f),clamp(pad/.066f));
 mix=Math.max(mix,.68f*clamp((sample-.022f)/.027f)*clamp((.105f-sample)/.056f));
 float dx=a-407,dy=b-808,along=dy*.99f-dx*.14f,cross=-dx*.99f-dy*.14f;
 float distal=clamp((along-46)/52);
 float reach=Math.max(clamp(pad/.066f),.53f*clamp((sample-.029f)/.020f)*clamp((.105f-sample)/.056f));
 float lateral=mix*(-.12f*cross+distal*(1+cross*.09f))+-reach*distal*4;
 float openingHand=reach+(Math.max(reach,clamp(sample/.135f))-reach)*clamp((.325f-lift)/.17f);
 if(name.contains("Thumb"))lateral+=mix*clamp((along-46)/44)*(10-openingHand*13);
 if(name.contains("Little"))lateral-=mix*distal*2;
 if(name.equals("ArtPalmR"))lateral+=mix*openingHand*.13f*cross;
 lateral+=mix*distal*(-6-clamp((along-74)/22)*2);
 float tilt=clamp((flex-.012f)/.026f)*clamp((.064f-flex)/.026f)*clamp((lift-.155f)/.057f)*clamp((.325f-lift)/.085f)*(lift<.17f?.18105882f:.295f+.0965f*clamp((.24f-lift)/.028f));
 // Preserve the projected span at the start of the reach, then turn the palm edge-on.
 // Keep the prior tilt linear between the two surrounding elbow keys.
 if(name.equals("ArtPalmR")&&Math.abs(lift-.175f)<.0001f)tilt=clamp((flex-.012f)/.026f)*clamp((.064f-flex)/.026f)*(.01588235f+(.2625353f-.01588235f)*15/52);
 if(!fill&&Math.abs(lift-.292f)<.0001f)tilt=-.205f*tilt+(Math.abs(flex-.049f)<.0001f?.44585f:0);
 // Limit the transition to the middle of the palm to avoid opening gaps at the wrist and finger joints.
 if(name.equals("ArtPalmR")&&Math.abs(lift-.292f)<.0001f)tilt+=.344f*clamp((along-10)/14)*clamp((53-along)/16)*(Math.abs(flex-.038f)<.0001f?1:Math.abs(flex-.049f)<.0001f?-.02321f:0);
 if(name.equals("ArtPalmR")&&Math.abs(lift-.212f)<.0001f&&Math.abs(flex-.064f)<.0001f)lateral+=.15f*clamp((along-8)/26);
 lateral-=tilt*clamp((along-4)/22)*clamp((95-along)/37)*(cross+lateral+2);
 float extension=mix*distal*(name.contains("Thumb")?-4:5);
 if(name.equals("ArtPalmR")&&Math.abs(lift-.175f)<.0001f&&Math.abs(flex-.038f)<.0001f)extension+=.43f*clamp((42-along)/22);
 moveX-=weight*(lateral*.99f+extension*.14f);moveY+=weight*(extension*.99f-lateral*.14f);
 }
 a+=moveX;b+=moveY;
 }
 if(name.equals("ArtForearmR"))b+=clamp(flex*3)*clamp((641-b)/32)*5;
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
 additions();parts.sort(Comparator.comparingInt(a->-a.h));
 extra("DomeTone","WarpCrown","ParamLHead",222,504,82,178,92,0xa07973,"tone");
 for(String s:List.of("R","L"))extra("EarLight"+s,"WarpEar"+s,"ParamAHead",206,s.equals("R")?501:651,210,33,54,0xffe5d8,"soft");
 for(var p:parts)p.add();
 m.setup();
 var cl=Class.forName("com.live2d.util.a.a");atlas.getClass().getMethod("updateTexture",boolean.class,boolean.class,cl).invoke(atlas,true,true,cl.getMethod("e").invoke(null));
 var out=dir.resolve("NagiBaseMeshV17.cmo3").toFile();
 if(!m.saveModel(out,false))throw new IOException();
 m=CModelSource.Companion.a(out,false);var model=m.createModelInstance(RenderType.NORMAL);m.updateModelInstances();
 for(var p:parts){
 var a=model.getArtMesh(p.id).getCalculatedForm().getPositions();double err=0;
 for(int i=0;i<a.length;i++)err=Math.max(err,Math.abs(a[i]-p.uv[i]));
 if(p.kind.isEmpty()&&!(err<.03))throw new Error(p.name+" "+err+" "+a[0]+" "+a[1]);
 }
 audit(model);
 try(var outlog=new PrintWriter(dir.resolve("coverage.csv").toFile())){outlog.println("fill,activeFrames,addedPixelFrames");for(var p:parts)if(p.fill)outlog.println(p.name+","+p.on+","+p.added);}
 System.out.println("Done "+parts.size());
 }
 static int W=1184,H=1586,N=W*H;
 static int[] coord=new int[1184*1586];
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
 owner[k]=index;coord[k]=ix*1000+iy;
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
 int count=0,area=0,max=0,tiny=0;
 int[] neighbors={-1,1,-W,W};
 for(int i=0;i<N;i++){
 if((mask[i]&(bits|8))!=0)continue;
 int size=1;queue[0]=i;mask[i]|=8;boolean open=false;
 for(int pos=0;pos<size;pos++){
 int k=queue[pos];if(k<W||k>=N-W||k%W==0||k%W==W-1)open=true;
 for(int d:neighbors){int h=k+d;if(h>=0&&h<N&&(mask[h]&(bits|8))==0){mask[h]|=8;queue[size++]=h;}}
 }
 if(!open){count++;area+=size;if(size<=100)tiny+=size;max=Math.max(max,size);if(evidence!=null)for(int j=0;j<size;j++)evidence.setRGB(queue[j]%W,queue[j]/W,0xffff0040);}
 }
 for(int i=0;i<N;i++)mask[i]&=7;
 return new int[]{count,area,max,tiny};
 }
 static void audit(CModel model)throws Exception{
 if(model.getAllArtMeshes().size()!=parts.size())throw new Error();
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
 try(var debug=new BufferedOutputStream(new FileOutputStream("debug.bgr"));var movie=new BufferedOutputStream(new FileOutputStream("preview.bgr"));var log=new PrintWriter(dir.resolve("frames.csv").toFile())){
 log.println("motion,frame,beforeArea,afterArea,holes,largest,overlap,added,behind,inversions,maskChange,active,smallBefore,smallAfter,spread,waitingHand");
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
  if(key.equals("bow")){
 int l=0,r=0;
 for(int yy=352;yy<536;yy++)for(int xx=400;xx<784;xx++)if((mask[yy*W+xx]&4)!=0){if(xx<500)l++;if(xx>=684)r++;}
 System.out.println("BOW,"+frame+","+l+","+r);
 }
 if(key.equals("turn")&&(frame==23||frame==72))for(int yy=244;yy<=268;yy++)for(int pos=0;pos<90;pos++){int xx=frame==23?695-pos:489+pos;int k=yy*W+xx;if((result[k]>>>24)<128)continue;var p=parts.get(owner[k]-1);System.out.printf(Locale.ROOT,"EDGE,%d,%d,%d,%s,%.2f,%.2f%n",frame,yy,xx,p.name,(coord[k]/1000)/(float)p.w,(coord[k]%1000)/(float)p.h);break;}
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
 if(key.equals("turn")&&frame==72)ImageIO.write(buf,"png",new File("right-clean.png"));
 if(pick)ImageIO.write(buf,"png",new File(key+"-clean.png"));
 {for(int j=0;j<N;j++){if((mask[j]&3)==2)buf.setRGB(j%W,j/W,0xff00bd83);if((mask[j]&4)!=0)buf.setRGB(j%W,j/W,0xff3573db);}}
 int[] before=holes(1,null),after=holes(3,buf);
 if(!key.equals("idle")){
 g.setColor(java.awt.Color.WHITE);g.fillRect(0,0,W/2,H/2+1);g.drawImage(buf,0,0,W/2,H/2,null);
 g.setColor(java.awt.Color.BLACK);g.drawString(key+" "+frame,15,25);debug.write(((DataBufferByte)small.getRaster().getDataBuffer()).getData());}
 log.println(key+","+frame+","+before[1]+","+after[1]+","+after[0]+","+after[2]+","+overlap+","+covered+","+hidden+","+inverted+","+changes+","+active+","+before[3]+","+after[3]+","+model.getArtMesh(new CDrawableId("V2Spread")).getCalculatedForm().getOpacity()+","+model.getArtMesh(new CDrawableId("ArtPalmR")).getCalculatedForm().getOpacity());
 if(pick){System.out.println(line.substring(0,9)+" "+Arrays.toString(after));ImageIO.write(buf,"png",new File(key+".png"));log.flush();}
 }
 }
 }
 public static void main(String[]args){try{dir=Path.of(args[0]);build();}catch(Throwable t){t.printStackTrace();System.exit(1);}System.exit(0);}
}
