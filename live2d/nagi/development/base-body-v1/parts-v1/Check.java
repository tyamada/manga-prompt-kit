import com.live2d.graphics.psd.CPsdDocument;
import java.io.*;import java.nio.file.*;import javax.imageio.*;
class Check{
 public static void main(String[]args)throws Exception{

 for(String file:args){
 String set=file.startsWith("Reserve")?"reserve":"layers";
 var table=Files.readAllLines(Path.of(set+".csv"));
 var doc=CPsdDocument.a.a(new File(file),false,false);
 var layers=doc.h();int changes=0,n=0;
 if(layers.length!=table.size()-1)throw new IOException();
 for(var layer:layers){
 String name=layer.k();
 if(!table.get(++n).startsWith(name+","))throw new IOException(name);
 var read=layer.c().getBufferedImage();var orig=ImageIO.read(new File(set+"/"+name+".png"));
 if(read.getWidth()!=orig.getWidth()||read.getHeight()!=orig.getHeight())throw new IOException(name);
 for(int y=0;y<read.getHeight();y++)for(int x=0;x<read.getWidth();x++)if(orig.getRGB(x,y)!=read.getRGB(x,y))changes++;
 }
 if(changes!=0)throw new IOException(file);System.out.println(file+" "+layers.length+" changed "+changes);
 }
 System.exit(0);
 }}
