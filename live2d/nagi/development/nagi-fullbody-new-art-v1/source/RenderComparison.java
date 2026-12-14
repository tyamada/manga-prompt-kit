// Adapted from the Nagi Cubism Core preview renderer.
import com.live2d.sdk.cubism.core.*;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;

public class RenderComparison {
    static final int W = 640, H = 960;
    static final int BG = 0xfff4f5f8;
    static double cross(double x, double y, double a, double b) {
        return x*b-y*a;
    }

    public static void main(String[] args) throws Exception {
        var inputAtlases=args[1].split(","); BufferedImage tex = ImageIO.read(Path.of(inputAtlases[0]).toFile());
        int tw = tex.getWidth(), th = tex.getHeight();
        int[][] atlasPixels=new int[inputAtlases.length][]; for(int ai=0;ai<inputAtlases.length;ai++){var atlas=ImageIO.read(Path.of(inputAtlases[ai]).toFile()); if(atlas.getWidth()!=tw||atlas.getHeight()!=th) throw new IllegalStateException("Atlas dimensions"); atlasPixels[ai]=atlas.getRGB(0,0,tw,th,null,0,tw);}
        int[] image = new int[W*H], seen = new int[W*H];
        byte[] rgb = new byte[W*H*3];
        try (CubismMoc moc = CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             CubismModel model = moc.instantiateModel();
             var input = Files.lines(Path.of(args[2]));
             var output = new BufferedOutputStream(System.out)) {
            var attributes = args[3].split(",");
            var controls = Arrays.stream(attributes).map(model::findParameterView)
                                 .map(Objects::requireNonNull).toList();
            var info = model.getCanvasInfo();
            var draw = model.getDrawables();
            var indices = draw.getIndices();
            var uvs = draw.getVertexUvs();
            var origins = info.getOriginInPixels();
            double pixelScale = Math.min((double) W / info.getSizeInPixels()[0], (double) H / info.getSizeInPixels()[1]);
            double scale = pixelScale * info.getPixelsPerUnit();
            double centerX = W / 2.0 + pixelScale * (origins[0] - info.getSizeInPixels()[0] / 2);
            double centerY = H / 2.0 + pixelScale * (origins[1] - info.getSizeInPixels()[1] / 2);
            Integer[] order = new Integer[draw.getCount()];
            Arrays.setAll(order,i->i);
            int[][] maskPixels = new int[order.length][];
            int[][] masks = draw.getMasks();
            for (int i=0;i<order.length;i++) {
                if (draw.getTextureIndices()[i]>=inputAtlases.length || masks[i].length>1 ||
                        (masks[i].length>0 && (draw.getConstantFlags()[i]&8)!=0)) {
                    throw new IllegalStateException("Unexpected atlas or mask for "+draw.getIds()[i]);
                }
                if (masks[i].length==1) maskPixels[masks[i][0]]=new int[W*H];
            }
            for (String sample : (Iterable<String>)input::iterator) {
                var p = sample.split(",");
                if (p.length!=controls.size()) throw new IllegalArgumentException("Wrong curve count");
                for (int k=0;k<p.length;k++) controls.get(k).setValue(Float.parseFloat(p[k]));
                model.update();
                var orders = model.getRenderOrders();
                Arrays.sort(order, Comparator.comparingInt(i->orders[i]));
                Arrays.fill(image,BG);
                Arrays.fill(seen,0);
                var vertices = draw.getVertexPositions();
                for (int[] alpha : maskPixels) if (alpha!=null) Arrays.fill(alpha,0);
                for (int pass=0;pass<2;pass++) for (int i : order) {
                    int[] texture=atlasPixels[draw.getTextureIndices()[i]]; boolean maskPass=pass==0;
                    if (Boolean.getBoolean("hideTemples") && draw.getIds()[i].startsWith("Temple_Hair_")) continue;
                    if (System.getProperty("layer")!=null && !draw.getIds()[i].matches(System.getProperty("layer"))) continue;
                    if (maskPass && maskPixels[i]==null) continue;
                    float opacity = draw.getOpacities()[i];
                    if (opacity<=0) continue;
                    var v = vertices[i];
                    var uv = uvs[i];
                    var ix = indices[i];
                    for (int j=0;j<draw.getIndexCounts()[i];j+=3) {
                        int a=2*ix[j], b=2*ix[j+1], c=2*ix[j+2];
                        double ax=centerX+v[a]*scale, ay=centerY-v[a+1]*scale;
                        double bx=centerX+v[b]*scale, by=centerY-v[b+1]*scale;
                        double cx=centerX+v[c]*scale, cy=centerY-v[c+1]*scale;
                        double det=cross(bx-ax,by-ay,cx-ax,cy-ay);
                        if (Math.abs(det)<0.00001) continue;
                        int x0=Math.max(0,(int)Math.floor(Math.min(ax,Math.min(bx,cx))));
                        int y0=Math.max(0,(int)Math.floor(Math.min(ay,Math.min(by,cy))));
                        int x1=Math.min(W-1,(int)Math.ceil(Math.max(ax,Math.max(bx,cx))));
                        int y1=Math.min(H-1,(int)Math.ceil(Math.max(ay,Math.max(by,cy))));
                        for (int y=y0;y<=y1;y++) for (int x=x0;x<=x1;x++) {
                            int n=y*W+x;
                            int mark=i+1+pass*order.length;
                            if (seen[n]==mark) continue;
                            double px=x+.5-ax,py=y+.5-ay;
                            double vb=cross(px,py,cx-ax,cy-ay)/det;
                            double vc=cross(bx-ax,by-ay,px,py)/det;
                            double va=1-vb-vc;
                            if (Math.min(va,Math.min(vb,vc))<-.000001) continue;
                            seen[n]=mark;
                            double u=va*uv[a]+vb*uv[b]+vc*uv[c];
                            double t=va*uv[a+1]+vb*uv[b+1]+vc*uv[c+1];
                            double tu=u*tw-.5, tv=(1-t)*th-.5;
                            int xBase=(int)Math.floor(tu), yBase=(int)Math.floor(tv);
                            double dx=tu-xBase,dy=tv-yBase;
                            int left=Math.max(0,Math.min(tw-1,xBase));
                            int right=Math.max(0,Math.min(tw-1,xBase+1));
                            int top=Math.max(0,Math.min(th-1,yBase))*tw;
                            int bottom=Math.max(0,Math.min(th-1,yBase+1))*tw;
                            int ul=texture[top+left],ur=texture[top+right];
                            int ll=texture[bottom+left],lr=texture[bottom+right];
                            double wa=(ul>>>24)*(1-dx)*(1-dy), wb=(ur>>>24)*dx*(1-dy);
                            double wc=(ll>>>24)*(1-dx)*dy, wd=(lr>>>24)*dx*dy;
                            double sum=wa+wb+wc+wd;
                            int alpha=(int)Math.round(sum*opacity);
                            if(maskPass){
                                maskPixels[i][n]=alpha;
                                continue;
                            }
                            if(masks[i].length==1)alpha=(alpha*maskPixels[masks[i][0]][n]+127)/255;
                            if(alpha==0)continue;
                            int bg=image[n], inv=255-alpha;
                            double weight=alpha/sum;
                            int red=(int)Math.round((weight*(wa*((ul>>16)&255)+wb*((ur>>16)&255)+wc*((ll>>16)&255)+wd*((lr>>16)&255))+((bg>>16)&255)*inv)/255);
                            int green=(int)Math.round((weight*(wa*((ul>>8)&255)+wb*((ur>>8)&255)+wc*((ll>>8)&255)+wd*((lr>>8)&255))+((bg>>8)&255)*inv)/255);
                            int blue=(int)Math.round((weight*(wa*(ul&255)+wb*(ur&255)+wc*(ll&255)+wd*(lr&255))+(bg&255)*inv)/255);
                            image[n]=0xff000000|red<<16|green<<8|blue;
                        }
                    }
                }
                for(int i=0;i<image.length;i++){
                    rgb[3*i]=(byte)(image[i]>>16);
                    rgb[3*i+1]=(byte)(image[i]>>8);
                    rgb[3*i+2]=(byte)image[i];
                }
                output.write(rgb);
            }
        }
    }
}
