import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;

// Bake new fabric folds and palm detail in the original, independently rigged cels.
// Coordinates are in the 640 x 960 Core view; only use the shared silhouette.
class WaveArt {
    static double ramp(double x) { x=Math.min(1,Math.max(0,x));return x*x*(3-2*x); }
    static int type(int c) {
        int r=c>>16&255,g=c>>8&255,b=c&255;
        if((c>>>24)<220)return 0;
        if(r>150 && r-g>17 && r-b>22)return 2;
        if(r>126 && b>=r && b-g>3 && b-r<49)return 1;
        return 0;
    }
    public static void main(String[] args)throws Exception {
        Path base=Path.of(args[0]),work=Path.of(args[1]),art=Path.of(args[2]);
        Map<Integer,String[]> rows=new HashMap<>();
        for(String line:Files.readAllLines(base.resolve("sprites.csv"))){
            String[] v=line.split(",");
            if(v[0].startsWith("WaveJoined19_")||v[0].equals("Body0000"))rows.put(Integer.valueOf(v[4]),v);
        }
        // Source artwork, first/last exposure, strongest exposure, sleeve bounds.
        int[][] keys={
          {567,0,0,0,190,228,260,493},{700,1,4,2,182,224,262,554},
          {942,6,12,9,118,220,263,516},{1292,17,24,20,176,213,264,462},
          {1525,25,28,27,172,213,264,444},{1642,29,32,30,152,217,264,443},
          {1783,33,36,35,80,215,264,351},{1950,38,41,40,160,190,264,354},
          {2075,42,44,43,170,190,264,363},{2158,45,47,46,171,210,264,375},
          {2217,47,48,48,150,222,264,380},{2250,48,51,49,130,221,264,380},
          {2500,52,60,56,30,217,264,405},{2967,67,72,70,164,218,263,567}};
        // Accumulate contributions at shared samples on freshly copied v167 textures.
        for(int[] k:keys){
            var a=ImageIO.read(art.resolve("wave-%04d.png".formatted(k[0])).toFile());
            for(int id=k[1];id<=k[2];id++){
                var row=rows.get(id);String name=row[0]+".png";
                var cel=ImageIO.read(work.resolve(name).toFile());
                int left=Integer.parseInt(row[1]),top=Integer.parseInt(row[2]);
                var patch=new BufferedImage(88,300,BufferedImage.TYPE_INT_ARGB);
                double weight=id==0?.42:(id==48?.36:id==47||id==49?.48:.70)*ramp(1-Math.abs(id-k[3])/(double)(1+(id<k[3]?k[3]-k[1]:k[2]-k[3])));
                int changed=0;
                for(int y=0;y<cel.getHeight();y++)for(int x=0;x<cel.getWidth();x++){
                    double u=(x+left+.5)*.9375+20,v=(y+top+.5)*.9375;
                    if(u<k[4]||v<k[5]||u>=k[6]||v>=k[7])continue;
                    int c=cel.getRGB(x,y),kind=type(c);
                    if(kind==0)continue;
                    int ax=(int)(u*1.6),ay=(int)(v*1.6),d=a.getRGB(ax,ay);
                    if(type(d)!=kind)continue;
                    double w=weight*ramp((k[6]-u)/14)*ramp((v-k[5])/10)*ramp((k[7]-v)/9);
                    for(int j=-2;j<=2;j+=2)for(int i=-2;i<=2;i+=2)
                        if(type(a.getRGB(ax+i,ay+j))!=kind)w*=.74;
                    if(w<.015)continue;
                    int result=c&0xff000000;
                    for(int s=0;s<=16;s+=8)result|=((int)Math.round((1-w)*(c>>s&255)+w*(d>>s&255)))<<s;
                    if(result!=c)changed++;
                    if(id==0)patch.setRGB(x+left-179,y+top-240,(d&0xffffff)|((int)(255*w)<<24));
                    else cel.setRGB(x,y,result);
                }
                if(changed==0)throw new IllegalStateException(name);
                ImageIO.write(id==0?patch:cel,"png",work.resolve(id==0?"WaveLeadArt.png":name).toFile());
                System.out.printf(Locale.ROOT,"%d,%d,%d,%.4f%n",k[0],id,changed,weight);
            }
        }
    }
}
