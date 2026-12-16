import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;

// Bake new fabric folds and palm detail in the original, independently rigged cels.
// Coordinates are in the 640 x 960 Core view; only use the shared silhouette.
class BowArt {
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
            if(v[0].startsWith("BowJoined53_")||v[0].equals("Body0000"))rows.put(Integer.valueOf(v[4]),v);
        }
        // Milliseconds, first and last selector, central selector and local video frame.
        int[][] keys={
            {100,0,0,0,3},{200,130,132,131,6},{367,135,137,136,11},
            {533,140,142,141,16},{667,144,146,145,20},{900,151,153,152,27},
            {1067,156,158,157,32},{1167,159,161,160,35},{1300,162,162,162,39},
            {1400,162,162,162,42},{1567,163,164,163,47},{1733,167,169,168,52},
            {1833,170,172,171,55},{2000,175,177,176,60},{2100,178,180,179,63},
            {2233,182,184,183,67},{2333,0,0,0,70},{2500,0,0,0,75},{2567,0,0,0,77}};
        for(int[] k:keys){
            var a=ImageIO.read(art.resolve("bow-%04d.png".formatted(k[0])).toFile());
            for(int id=k[1];id<=k[2];id++){
                var row=rows.get(id);String name=row[0]+".png";
                var cel=ImageIO.read(work.resolve(name).toFile());
                int left=Integer.parseInt(row[1]),top=Integer.parseInt(row[2]);
                boolean shared=id==0 || id==162;
                var patch=new BufferedImage(320,380,BufferedImage.TYPE_INT_ARGB);
                double weight=shared?.62:.68*ramp(1-Math.abs(id-k[3])/(double)(1+(id<k[3]?k[3]-k[1]:k[2]-k[3])));
                int changed=0;
                for(int y=0;y<cel.getHeight();y++)for(int x=0;x<cel.getWidth();x++){
                    double u=(x+left+.5)*.9375+20,v=(y+top+.5)*.9375;
                    if(u<176||v<246||u>=464||v>=565)continue;
                    // Leave the face, tie and skirt hem alone. Only take skin below cuffs.
                    if(v<320 && Math.abs(u-320)<58)continue;
                    int c=cel.getRGB(x,y),kind=type(c);
                    if(kind==0 || (kind==2 && (v<413 || (v>524 && Math.abs(u-320)<82))))continue;
                    int ax=(int)(u*1.6),ay=(int)(v*1.6),d=a.getRGB(ax,ay);
                    if(type(d)!=kind)continue;
                    double w=weight*ramp((144-Math.abs(u-320))/14)*ramp((v-246)/16)*ramp((565-v)/14);
                    for(int j=-2;j<=2;j+=2)for(int i=-2;i<=2;i+=2)
                        if(type(a.getRGB(ax+i,ay+j))!=kind)w*=.74;
                    if(w<.015)continue;
                    int result=c&0xff000000;
                    for(int s=0;s<=16;s+=8)result|=((int)Math.round((1-w)*(c>>s&255)+w*(d>>s&255)))<<s;
                    if(result!=c)changed++;
                    if(shared)patch.setRGB(x+left-160,y+top-232,(d&0xffffff)|((int)(255*w)<<24));
                    else cel.setRGB(x,y,result);
                }
                if(changed==0)throw new IllegalStateException(name);
                ImageIO.write(shared?patch:cel,"png",work.resolve(shared?"BowArt"+k[4]+".png":name).toFile());
                System.out.printf(Locale.ROOT,"%d,%d,%d,%.4f%n",k[0],id,changed,weight);
            }
        }
    }
}
