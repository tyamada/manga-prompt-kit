import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;

// Bake new fabric folds and palm detail in the original, independently rigged cels.
// Coordinates are in the 640 x 960 Core view; only use the shared silhouette.
class ExplainArt {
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
            if(v[0].startsWith("ExplainJoined47_")||v[0].equals("Body0000"))rows.put(Integer.valueOf(v[4]),v);
        }
        // Video ms, first/last cel, central cel, video frame. Pose 104 and idle are shared.
        int[][] keys={
            {300,0,0,0,9},
            {400,73,75,74,12},
            {467,76,78,76,14},
            {567,79,81,79,17},
            {767,84,86,85,23},
            {1200,97,99,98,36},
            {1333,101,103,102,40},
            {1533,104,104,104,46},
            {1633,104,104,104,49},
            {1733,104,104,104,52},
            {1833,104,104,104,55},
            {1900,105,106,105,57},
            {2000,107,109,108,60},
            {2100,110,112,111,63},
            {2200,113,115,114,66},
            {2400,119,121,120,72},
            {2500,122,124,123,75},
            {2600,125,127,126,78},
            {2700,129,129,129,81},
            {2800,0,0,0,84},
            {2900,0,0,0,87}};
        for(int[] k:keys){
            var a=ImageIO.read(art.resolve("explain-%04d.png".formatted(k[0])).toFile());
            for(int id=k[1];id<=k[2];id++){
                var row=rows.get(id);String name=row[0]+".png";
                var cel=ImageIO.read(work.resolve(name).toFile());
                int left=Integer.parseInt(row[1]),top=Integer.parseInt(row[2]);
                boolean shared=id==0 || id==104;
                var patch=new BufferedImage(160,380,BufferedImage.TYPE_INT_ARGB);
                double weight=shared?.62:.68*ramp(1-Math.abs(id-k[3])/(double)(1+(id<k[3]?k[3]-k[1]:k[2]-k[3])));
                int changed=0;
                for(int y=0;y<cel.getHeight();y++)for(int x=0;x<cel.getWidth();x++){
                    double u=(x+left+.5)*.9375+20,v=(y+top+.5)*.9375;
                    if(u<135||v<226||u>=264||v>=569||(v>502 && u>226))continue;
                    int c=cel.getRGB(x,y),kind=type(c);
                    if(kind==0)continue;
                    int ax=(int)(u*1.6),ay=(int)(v*1.6),d=a.getRGB(ax,ay);
                    if(type(d)!=kind)continue;
                    double w=weight*ramp((264-u)/14)*ramp((v-226)/10)*ramp((569-v)/9);
                    for(int j=-2;j<=2;j+=2)for(int i=-2;i<=2;i+=2)
                        if(type(a.getRGB(ax+i,ay+j))!=kind)w*=.74;
                    if(w<.015)continue;
                    int result=c&0xff000000;
                    for(int s=0;s<=16;s+=8)result|=((int)Math.round((1-w)*(c>>s&255)+w*(d>>s&255)))<<s;
                    if(result!=c)changed++;
                    if(shared)patch.setRGB(x+left-120,y+top-232,(d&0xffffff)|((int)(255*w)<<24));
                    else cel.setRGB(x,y,result);
                }
                if(changed==0)throw new IllegalStateException(name);
                ImageIO.write(shared?patch:cel,"png",work.resolve(shared?"ExplainArt"+k[4]+".png":name).toFile());
                System.out.printf(Locale.ROOT,"%d,%d,%d,%.4f%n",k[0],id,changed,weight);
            }
        }
    }
}
