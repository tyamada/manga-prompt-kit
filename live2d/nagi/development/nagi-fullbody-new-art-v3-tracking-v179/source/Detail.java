import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
class Detail {
    static double ease(double v){v=Math.max(0,Math.min(1,v));return v*v*(3-2*v);}
    public static void main(String[] args)throws Exception{
        for(int f:new int[]{14,28,48}){
            boolean eye=f==14;
            String source=eye?"mouth-midpoints-v1/art/mouth-0500.png":
                "expression-art-v2/art/mouth-"+(f==28?"100":"018")+".png";
            var im=ImageIO.read(Path.of(args[0],"nagi-fullbody-new-art-v3-"+source).toFile());
            var tex=new BufferedImage(eye?288:96,eye?88:80,BufferedImage.TYPE_INT_ARGB);
            for(int j=0;j<tex.getHeight();j++)for(int i=0;i<tex.getWidth();i++){
                double x=(eye?254:302)+(i+.5)/2,y=(eye?260:324)+(j+.5)/2;
                double dx=eye?Math.abs(Math.abs(x-325)-43):Math.abs(x-326);
                double alpha=eye?ease((26-dx)/5)*ease((y-266)/6)*ease((297-y)/5):
                    ease((22-dx)/5)*ease((y-326)/5)*ease((361-y)/6);
                if(alpha<=0)continue;
                double sy=eye?(276+Math.max(-10,Math.min(15,(y-282)*1.65)))*im.getHeight()/768:y-82;
                int c=im.getRGB((int)(eye?x*im.getWidth()/640:x-66),(int)sy);
                double t=ease((((c>>8)&255)-170)/38);
                if(!eye && f==28 && y<337 && dx<12)t*=1-ease(((c&255)-215)/20.);
                int rgb=0;
                for(int ch=0;ch<3;ch++){
                    int a=(c>>(8*ch))&255,b=new int[]{205,218,250}[ch];
                    rgb|=((int)Math.round(a+(b-a)*t))<<(8*ch);
                }
                tex.setRGB(i,j,((int)Math.round(255*alpha)<<24)|rgb);
            }
            ImageIO.write(tex,"png",Path.of(args[1],"Detail"+f+".png").toFile());
        }
    }
}
