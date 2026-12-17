import java.awt.image.BufferedImage;
import java.nio.file.*;
import javax.imageio.ImageIO;
import java.util.*;

// Bake new fabric folds and palm detail in the original, independently rigged cels.
// Coordinates are in the 640 x 960 Core view; only use the shared silhouette.
class ShiftArt {
    static double ramp(double x) { x=Math.min(1,Math.max(0,x));return x*x*(3-2*x); }
    static int type(int c) {
        int r=c>>16&255,g=c>>8&255,b=c&255;
        if((c>>>24)<220)return 0;
        if(r>150 && r-g>17 && r-b>22)return 2;
        if(r<100 && b>r && b-r<53 && b>g)return 3;
        if(r>126 && b>=r && b-g>3 && b-r<49)return 1;
        return 0;
    }
    static int pose(int f){
        if(f<5 || f>=92)return 0;
        if(f<=38)return Math.min(210,182+f);
        if(f<=77)return Math.min(240,172+f);
        return 163+f;
    }
    public static void main(String[] args)throws Exception {
        Path base=Path.of(args[0]),work=Path.of(args[1]),art=Path.of(args[2]);
        // F28..38 and F68..77 hold a single pose. Pose 0 is common to other motions.
        var rows=new HashMap<Integer,List<String[]>>();
        for(String line:Files.readAllLines(base.resolve("sprites.csv"))){
            String[] v=line.split(",");
            int id=Integer.parseInt(v[4]);
            if(v[0].startsWith("Body") && (id==0 || (id>=187 && id<=254)) && Integer.parseInt(v[2])<646)
                rows.computeIfAbsent(id,j->new ArrayList<>()).add(v);
        }
        int[] keys={3,6,9,12,20,23,25,31,34,40,42,45,48,50,56,59,62,65,71,77,80,82,85,88,91,94,96,99};
        for(int f:keys){
            int ms=Math.round(f*1000f/30);
            int center=pose(f);
            boolean shared=center==0 || center==210 || center==240;
            var a=ImageIO.read(art.resolve("shift-%04d.png".formatted(ms)).toFile());
            for(int frame=f-1;frame<=f+1;frame++){
                int id=pose(frame);
                if(shared && frame!=f || !shared && (id==0 || id==210 || id==240))continue;
                var patch=new BufferedImage(320,380,BufferedImage.TYPE_INT_ARGB);
                double weight=frame==f?.64:.30;
                int changed=0;
                for(var row:rows.get(id)){
                String name=row[0]+".png";
                var cel=ImageIO.read(work.resolve(name).toFile());
                int left=Integer.parseInt(row[1]),top=Integer.parseInt(row[2]);
                for(int y=0;y<cel.getHeight();y++)for(int x=0;x<cel.getWidth();x++){
                    double u=(x+left+.5)*.9375+20,v=(y+top+.5)*.9375;
                    if(u<176||v<246||u>=464||v>=565)continue;
                    // Leave the face, tie and skirt hem alone. Only take skin below cuffs.
                    if(v<320 && Math.abs(u-320)<58)continue;
                    int c=cel.getRGB(x,y),kind=type(c);
                    double side=Math.abs(u-320);
                    if(kind==0 || (kind==2 && (v<413 || side<79)))continue;
                    if(kind==3 && (v<378 || v>529 || side>86))continue;
                    int ax=(int)(u*1.6),ay=(int)(v*1.6),d=a.getRGB(ax,ay);
                    if(type(d)!=kind)continue;
                    double w=weight*ramp((144-Math.abs(u-320))/14)*ramp((v-246)/16)*ramp((565-v)/14);
                    if(kind==3)w*=.62*ramp((v-378)/12)*ramp((529-v)/12);
                    for(int j=-2;j<=2;j+=2)for(int i=-2;i<=2;i+=2)
                        if(type(a.getRGB(ax+i,ay+j))!=kind)w*=.74;
                    if(w<.015)continue;
                    int result=c&0xff000000;
                    for(int s=0;s<=16;s+=8)result|=((int)Math.round((1-w)*(c>>s&255)+w*(d>>s&255)))<<s;
                    if(result!=c)changed++;
                    if(shared)patch.setRGB(x+left-160,y+top-232,(d&0xffffff)|((int)(255*w)<<24));
                    else cel.setRGB(x,y,result);
                }
                if(!shared)ImageIO.write(cel,"png",work.resolve(name).toFile());
                }
                if(changed==0)throw new IllegalStateException("Frame "+f);
                if(shared)ImageIO.write(patch,"png",work.resolve("ShiftArt"+f+".png").toFile());
                System.out.printf(Locale.ROOT,"%d,%d,%d,%.4f%n",ms,id,changed,weight);
            }
        }
    }
}
