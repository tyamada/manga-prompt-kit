import java.awt.*;import java.io.*;import java.nio.file.*;import java.awt.image.*;import javax.imageio.*;
class Review{
 public static void main(String[] args)throws Exception{
 for(String m:new String[]{"wave","explain"}){
 int count=m.equals("wave")?3:4;
 var b=new BufferedImage(330*count,650,1);var g=b.createGraphics();g.setColor(Color.white);g.fillRect(0,0,330*count,650);g.setColor(new Color(0x26344a));g.setFont(new Font("SansSerif",1,18));
 g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BILINEAR);
 int x=0;
 for(var l:Files.readAllLines(Path.of("references.csv"))){
 var r=l.split(",");int f=Integer.parseInt(r[1]);
 if(!r[1].equals(r[2])||!m.equals(r[0])||!(m.equals("wave")?f>=36&&f<=41:f>=17&&f<=25))continue;
 var a=ImageIO.read(new File(r[3]));int w=a.getWidth(),h=a.getHeight();
 g.drawString(String.format(java.util.Locale.US,"%s    F%d    %.3f s",m,f,f/30.),x+22,26);
 g.drawImage(a,x,35,x+330,330,0,h/10,w*7/10,h*54/100,null);
 var n=ImageIO.read(new File("art/"+m+"-"+String.format("%03d",f)+"-front.png"));
 g.drawImage(n,x,340,x+330,647,0,219,820,982,null);
 x+=330;
 }
 ImageIO.write(b,"jpg",new File(m+".jpg"));
 }
 }}
