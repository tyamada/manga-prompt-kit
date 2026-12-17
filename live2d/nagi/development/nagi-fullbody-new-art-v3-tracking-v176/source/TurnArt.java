import java.awt.image.BufferedImage;
import java.nio.file.*;
import java.io.*;
import javax.imageio.ImageIO;

class TurnArt {
    static double ease(double x){x=Math.max(0,Math.min(x,1));return x*x*(3-2*x);}
    static int material(int r,int g,int b){
        if(b>r+7 && b>=g && r<147)return 1;
        if(g>r+15 && b>r+15 && g<185)return 2;
        if(r>135 && b>r+1 && g<230 && b>g+4)return 3;
        return 0;
    }
    public static void main(String[] args)throws Exception{
        var work=Path.of(args[1]);
        try(var raw=new RandomAccessFile(Path.of(args[0],"compare","turn-v175.rgb").toFile(),"r")){
            var data=new byte[640*384*3];
            for(var file:Files.list(Path.of(args[2])).sorted().toList()){
                int ms=Integer.parseInt(file.getFileName().toString().substring(5,9));
                int f=Math.round(ms*.03f);
                raw.seek(640L*960*3*f);raw.readFully(data);
                var ref=ImageIO.read(file.toFile());
                var patch=new BufferedImage(640,768,BufferedImage.TYPE_INT_ARGB);
                int[] count=new int[4];
                for(int j=0;j<768;j++)for(int i=0;i<640;i++){
                    double x=(i+.5)/2,y=(j+.5)/2;
                    if(y<43||y>=364||x<36||x>=284)continue;
                    int c=ref.getRGB((int)(x*ref.getWidth()/320),(int)(y*ref.getHeight()/384));
                    if((c>>>24)<235)continue;
                    int r=c>>16&255,g=c>>8&255,b=c&255;
                    int k=material(r,g,b);
                    if(k==0)continue;
                    int pos=((j/2)*640+i/2+160)*3;
                    int R=data[pos]&255,G=data[pos+1]&255,B=data[pos+2]&255;
                    if(material(R,G,B)!=k)continue;
                    // Preserve live eyes, brows, skin, lips and moving jaw.
                    double facial=ease((Math.abs(x-160)-72)/13);
                    double keep=Math.max(facial,Math.max(ease((112-y)/14)*ease((93-y)/12+ease((Math.abs(x-160)-59)/10)),ease((y-185)/17)));
                    double edge=ease((364-y)/26)*ease((y-43)/12)*ease((124-Math.abs(x-160))/15);
                    int diff=Math.max(Math.abs(r-R),Math.max(Math.abs(g-G),Math.abs(b-B)));
                    double a=(k==1?.63:k==2?.52:.45)*keep*edge*(1-ease((diff-36)/58.));
                    int alpha=(int)Math.round(a*255);
                    if(alpha<3)continue;
                    patch.setRGB(i,j,(alpha<<24)|(c&0xffffff));
                    count[g>r+15 && b>r+15 && g<185 ? 2 : k]++;
                }
                ImageIO.write(patch,"png",work.resolve("TurnArt"+f+".png").toFile());
                System.out.printf("%d,%d,%d,%d%n",f,count[1],count[2],count[3]);
            }
        }
    }
}
