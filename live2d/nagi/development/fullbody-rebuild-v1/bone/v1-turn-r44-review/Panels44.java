package fresh;import java.nio.file.*;
import java.awt.*;import java.awt.image.*;import java.io.*;import javax.imageio.*;import java.util.*;
class Panels44{
 public static void main(String[] args)throws Exception{
 File root=new File(args[0],"../v1-turn-r44-review");
 try(var log=new PrintWriter(new File(root,"isolate.csv"));var raw=new PrintWriter(new File(root,"original.csv"))){
 var core=com.live2d.sdk.cubism.core.CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0],"viewer/Nagi.moc3"))).instantiateModel();
 try(var f=new PrintWriter(new File(root,"opacity.csv"))){
 f.println("frame,Face,Chin,JawLine,Under_Face,Hair_BangLong_C");
 for(int i=0;i<=96;i++){
 core.findParameterView("ParamBoneFrame").setValue(398+i);core.update();f.print(i);
 for(String id:new String[]{"Face","Chin","JawLine","Under_Face","Hair_BangLong_C"})f.print(","+core.findDrawableView(id).getOpacity());f.println();
 }}
 raw.println("id,width,height,opaque,partial,alpha1to239,alpha240to254");
 for(String id:new String[]{"Face","Chin","JawLine","Hair_BangLong_C","Hair_BangOuter_L","Hair_BangTemple_R"}){var im=ImageIO.read(new File(args[0],"../../artwork/parts-v2/parts/original/"+id+".png"));int o=0,p=0,l=0;
 for(int y=0;y<im.getHeight();y++)for(int x=0;x<im.getWidth();x++){int a=im.getRGB(x,y)>>>24;if(a==255)o++;else if(a>0){p++;if(a<240)l++;}}
 raw.println(id+","+im.getWidth()+","+im.getHeight()+","+o+","+p+","+l+","+(p-l));}
 log.println("frame,mode,pixelDiff,nonzeroAlpha,innerAlphaUnder120");
 for(int i:new int[]{0,23,72}){
 var out=new BufferedImage(1440,1300,1);var g=out.createGraphics();g.setColor(new Color(0xd7e1e8));g.fillRect(0,0,1440,1300);
 g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING,RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
 g.setFont(new Font("Meiryo",1,21));int col=0;
 var base=ImageIO.read(new File("test44base"+i+".png"));
 for(String key:new String[]{"base","hi","over","under","chin","jaw","face","bang","art"}){
 var im=key.equals("art")?ImageIO.read(new File(args[0],"../v1-turn-r13/hair-art/"+(i==0?"N0278":i==23?"N0157":"N0172")+"-plain.png")):ImageIO.read(new File("test44"+key+i+".png"));
 int k=key.equals("hi")?2:1,x=480*(col%3),y=430*(col/3);
 g.setColor(new Color(0x1b3047));g.fillRect(x,y,480,44);g.setColor(Color.WHITE);
 g.drawString(new String[]{"改訂44　"+String.format(Locale.ROOT,"%.3f 秒",i/30.),"縦横2倍で描画後に縮小","追加の髪補正群を非表示","下地群を非表示","顎の塗りを非表示","顎線を非表示","顔のベース単独","前髪・こめかみ・短い横髪単独","同時刻の正面原画"}[col],14+x,30+y);
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 g.drawImage(im,x+5,y+44,x+475,y+428,190*k,139*k,590*k,466*k,null);col++;
 if(k==1){int diff=0,alpha=0,low=0;for(int v=139;v<466;v++)for(int u=190;u<590;u++){
 int b=im.getRGB(u,v);if(b!=base.getRGB(u,v))diff++;if((b>>>24)>0)alpha++;if(u>=305&&u<475&&v>=240&&v<395&&(b>>>24)<120)low++;}
 log.println(i+","+key+","+diff+","+alpha+","+low);}
 }
 g.dispose();ImageIO.write(out,"png",new File(root,"inspect-"+i+".png"));
 }}}}
