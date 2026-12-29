import java.io.*;import java.awt.image.*;import javax.imageio.*;import java.util.*;import java.nio.file.*;
class Verify{
 public static void main(String[]args)throws Exception{
 var a=ImageIO.read(new File("../front-v1/idle.png"));int w=a.getWidth(),h=a.getHeight();
 var table=Files.readAllLines(Path.of("layers.csv"));
 for(String file:new String[]{"NagiBase.psd","NagiBaseRig.psd"}){
 var d=new DataInputStream(new BufferedInputStream(new FileInputStream(file)));
 if(d.readInt()!=0x38425053)throw new IOException();
 d.skipNBytes(10);int height=d.readInt(),width=d.readInt(),ox=(width-w)/2;
 d.skipNBytes(8);d.skipNBytes(d.readInt());d.skipNBytes(8);int n=-d.readShort();
 int[][] bounds=new int[n][4];if(n!=table.size()-1)throw new IOException();
 for(int i=0;i<n;i++){
 for(int k=0;k<4;k++)bounds[i][k]=d.readInt();
 if(d.readShort()!=4)throw new IOException();
 for(int k=-1;k<3;k++){if(d.readShort()!=k)throw new IOException();d.readInt();}
 d.skipNBytes(8);if(d.readUnsignedByte()!=255)throw new IOException();d.skipNBytes(3);
 int extra=d.readInt();d.skipNBytes(8);int count=d.readUnsignedByte();String name=new String(d.readNBytes(count));
 if(!table.get(i+1).startsWith(name+","))throw new IOException(name);
 d.skipNBytes(extra-9-count);
 }
 int[] pixels=new int[width*height];int overlap=0;
 for(var q:bounds){
 int u=q[3]-q[1],v=q[2]-q[0];int[] data=new int[u*v];
 for(int s:new int[]{24,16,8,0}){if(d.readShort()!=0)throw new IOException();
 for(int i=0;i<data.length;i++)data[i]|=d.readUnsignedByte()<<s;}
 for(int i=0;i<data.length;i++)if(data[i]!=0){
 int idx=(q[0]+i/u)*width+q[1]+i%u;
 if((pixels[idx]>>>24)>0&&(data[i]>>>24)>0)overlap++;
 if(pixels[idx]==0)pixels[idx]=data[i];
 }
 }
 int delta=0,visible=0;var out=new BufferedImage(w,h,2);
 for(int y=0;y<height;y++)for(int x=0;x<width;x++){
 int v=pixels[y*width+x],expected=x<ox||x>=ox+w?0:a.getRGB(x-ox,y);
 if(v!=expected)delta++;if(v>>>24!=0)visible++;
 if(x>=ox&&x<ox+w)out.setRGB(x-ox,y,v);
 }
 if(delta+overlap!=0)throw new IOException(delta+" "+overlap);
 System.out.println(file+" layers="+n+" visible="+visible+" rgba_diff="+delta+" overlap="+overlap);
 ImageIO.write(out,"png",new File("reassembled.png"));d.close();
 }
 }}
