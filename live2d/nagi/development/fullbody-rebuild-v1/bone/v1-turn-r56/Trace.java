package fresh;
import java.nio.file.*;import java.util.*;import java.io.*;import javax.imageio.*;
class Trace {
 public static void main(String[] args)throws Exception{
 var dir=Path.of(args[0]);var old=dir.resolve("../v1-turn-r55");Motion.load(old);var model=Probe.load(old);
 var pix=new int[2][];for(int i=0;i<2;i++)pix[i]=ImageIO.read(old.resolve(i==0?"viewer/atlas.png":"viewer/detail.png").toFile()).getRGB(0,0,4096,4096,null,0,4096);
 try(var out=new PrintWriter(dir.resolve("origin.csv").toFile())){
 out.println("group,k,threshold,x,y,area,source,u,v");
 int last=-1;
 for(String line:Files.readAllLines(dir.resolve("../v1-turn-r55/audit/small.csv"))){
 if(line.startsWith("group"))continue;var r=line.split(",");int k=Integer.parseInt(r[1]);float f=398+k*.5f;
 if(last!=k){Motion.apply(f,(id,z)->model.findParameterView(id).setValue(z));model.findParameterView("ParamBoneFrame").setValue(f);model.update();last=k;}
 double x=Integer.parseInt(r[3])+.5,y=Integer.parseInt(r[4])+.5,best=0;String chosen="unknown,0,0";
 for(var d:model.getDrawableViews()){
 String name=d.getId();if(d.getOpacity()<.005||!name.matches(r[0].equals("bang55")?"RestHair_26[2-7]|(Under_Edge_|Tip_)?Hair_Bang.*|Detail51_R54_Bang.*":r[0].equals("short55")?"RestHair_25[89]|RestHair_26[01]|(Under_Edge_|Tip_)?Hair_(Short|Temple).*|Detail51_R54_Short.*":"RestHair_23[23]|(Under_Edge_|Tip_)?Hair_Long.*"))continue;
 var p=d.getVertexPositions();var uv=d.getVertexUvs();var idx=d.getIndices();
 for(int i=0;i<idx.length;i+=3){
 int a=2*idx[i],b=2*idx[i+1],c=2*idx[i+2];
 double X=390+p[a]*1536,Y=1446-p[a+1]*1536;
 double u=(p[b]-p[a])*1536,v=(p[a+1]-p[b+1])*1536,s=(p[c]-p[a])*1536,t=(p[a+1]-p[c+1])*1536,det=u*t-v*s;
 double q=((x-X)*t-(y-Y)*s)/det,z=(u*(y-Y)-v*(x-X))/det;if(q<0||z<0||q+z>1)continue;
 int xx=(int)(4096*(uv[a]+q*(uv[b]-uv[a])+z*(uv[c]-uv[a]))),yy=(int)(4096*(uv[a+1]+q*(uv[b+1]-uv[a+1])+z*(uv[c+1]-uv[a+1])));
 double score=d.getOpacity()*(pix[name.startsWith("Detail51")?1:0][(4095-yy)*4096+xx]>>>24);
 if(score>best){best=score;chosen=name+","+xx+","+(4095-yy);}
 }}
 out.println(line+","+chosen);
 }}}}
