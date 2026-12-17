import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;

class MouthArt {
    static double ease(double x){x=Math.max(0,Math.min(1,x));return x*x*(3-2*x);}
    // Integrate the high resolution ink across the Core pixel footprint.
    // Blend the surrounding skin tone into the neutral head plate.
    static int lipTexel(BufferedImage src,double x,double y){
        double r=0,g=0,b=0;
        for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
            int c=src.getRGB((int)((x+.29*i)*src.getWidth()/320),(int)((y+.29*j)*src.getHeight()/384));
            r+=(c>>16)&255;g+=(c>>8)&255;b+=c&255;
        }
        r/=9;g/=9;b/=9;
        double skin=ease((g-145)/56);
        double edge=ease((Math.abs(x-163)-6)/2.4);
        double t=skin*(.45+.55*Math.max(edge,Math.max(ease((167-y)/2),ease((y-176)/3))));
        int R=(int)Math.round(r+(250-r)*t),G=(int)Math.round(g+(218-g)*t),B=(int)Math.round(b+(205-b)*t);
        return 0xff000000|(R<<16)|(G<<8)|B;
    }
    static int extract(BufferedImage src,Path target,int x0,int y0,int w,int h,boolean eye,int frame)throws Exception{
        var result=new BufferedImage(w*4,h*4,BufferedImage.TYPE_INT_ARGB);
        int count=0;
        for(int j=0;j<h*4;j++)for(int i=0;i<w*4;i++){
            double x=x0+(i+.5)/4,y=y0+(j+.5)/4;
            int c=src.getRGB((int)(x*src.getWidth()/320),(int)(y*src.getHeight()/384));
            double alpha;
            if(eye){
                double dx=Math.abs(Math.abs(x-162.5)-21.5);
                boolean shut=frame==11||frame==13;
                alpha=ease((13-dx)/3)*ease(((shut?6:7)-Math.abs(y-(shut?144:138)))/2);
                alpha*=shut?.80:.46;
            }else{
                c=lipTexel(src,x,y);
                alpha=ease((11.4-Math.abs(x-163))/3.7)*ease((y-163)/4)*ease((181-y)/4)*.86;
            }
            if(alpha<.004||(c>>>24)<250)continue;
            result.setRGB(i,j,((int)Math.round(alpha*255)<<24)|(c&0xffffff));
            count++;
        }
        ImageIO.write(result,"png",target.toFile());
        return count;
    }
    public static void main(String[] args)throws Exception{
        var work=Path.of(args[1]);
        for(var path:Files.list(Path.of(args[0])).sorted().toList()){
            int f=Math.round(Integer.parseInt(path.getFileName().toString().substring(6,10))*.03f);
            var src=ImageIO.read(path.toFile());
            int lips=extract(src,work.resolve("MouthArt"+f+".png"),151,162,24,20,false,f);
            int eyes=0;
            if(f>=9 && f<=15)eyes=extract(src,work.resolve("BlinkArt"+f+".png"),127,130,72,22,true,f);
            System.out.printf("%d,%d,%d%n",f,lips,eyes);
        }
    }
}
