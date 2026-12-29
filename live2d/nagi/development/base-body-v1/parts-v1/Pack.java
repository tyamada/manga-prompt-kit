import java.io.*;import java.awt.image.*;import javax.imageio.*;import java.util.*;import java.nio.file.*;
class Pack{
 static int w=992,h=1586;static int[] shifts={24,16,8,0};
 record Layer(String name,int x,int y,int width,int height,int[] pixels){}
 static ArrayList<Layer> layers=new ArrayList<>();
 static void write(String file,int offset)throws Exception{
 int width=w+offset*2;
 int[] composite=new int[width*h];
 var buffer=new ByteArrayOutputStream();var d=new DataOutputStream(buffer);
 d.writeShort(-layers.size());
 for(var l:layers){
 d.writeInt(l.y);d.writeInt(l.x+offset);d.writeInt(l.y+l.height);d.writeInt(l.x+l.width+offset);
 d.writeShort(4);
 for(int k=-1;k<=2;k++){d.writeShort(k);d.writeInt(2+l.pixels.length);}
 d.writeBytes("8BIMnorm");d.write(new byte[]{-1,0,8,0});
 int len=(l.name.length()+4)&~3;d.writeInt(8+len);d.writeLong(0);d.writeByte(l.name.length());d.writeBytes(l.name);
 d.write(new byte[len-l.name.length()-1]);
 }
 for(var l:layers){
 for(int s:shifts){d.writeShort(0);for(int v:l.pixels)d.writeByte(v>>>s);}
 for(int i=0;i<l.pixels.length;i++){
 int x=l.x+offset+i%l.width,y=l.y+i/l.width;
 if(l.pixels[i]!=0&&composite[y*width+x]==0)composite[y*width+x]=l.pixels[i];
 }
 }
 if(buffer.size()%2!=0)d.writeByte(0);
 try(var out=new DataOutputStream(new BufferedOutputStream(new FileOutputStream(file)))){
 out.writeBytes("8BPS");out.writeShort(1);out.write(new byte[6]);out.writeShort(4);out.writeInt(h);out.writeInt(width);out.writeShort(8);out.writeShort(3);out.writeInt(0);out.writeInt(28);out.writeBytes("8BIM");out.writeShort(1005);out.writeShort(0);out.writeInt(16);for(int axis=0;axis<2;axis++){out.writeInt(72<<16);out.writeShort(1);out.writeShort(1);}
 out.writeInt(buffer.size()+8);out.writeInt(buffer.size());buffer.writeTo(out);out.writeInt(0);
 out.writeShort(0);
 for(int s:new int[]{16,8,0,24})for(int v:composite)out.writeByte(v>>>s);
 }
 }
 static void read(String csv,String folder)throws Exception{
 layers.clear();
 for(String line:Files.readAllLines(Path.of(csv)).subList(1,Files.readAllLines(Path.of(csv)).size())){
 String[] a=line.split(",");var b=ImageIO.read(new File(folder+"/"+a[0]+".png"));int u=b.getWidth(),v=b.getHeight();
 layers.add(new Layer(a[0],Integer.parseInt(a[2]),Integer.parseInt(a[3]),u,v,b.getRGB(0,0,u,v,null,0,u)));
 }
 }
 public static void main(String[]args)throws Exception{
 read("layers.csv","layers");write("NagiBase.psd",0);write("NagiBaseRig.psd",96);
 if(Files.exists(Path.of("reserve.csv"))){read("reserve.csv","reserve");write("Reserve.psd",96);}
 }
}
