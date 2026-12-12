import com.live2d.sdk.cubism.core.*;
import java.awt.*;
import java.awt.image.*;
import java.io.*;
import java.nio.file.*;
import java.util.*;
import javax.imageio.ImageIO;
import org.json.simple.*;
import org.json.simple.parser.JSONParser;

public final class RenderSumireCore {
    private static final int WIDTH = 640, HEIGHT = 986;

    record Segment(int type, double[] k) {
        double value(double t) {
            if (type == 2) return k[1];
            if (type == 3) return k[3];
            if (type == 0) return k[1] + (k[3] - k[1]) * (t - k[0]) / (k[2] - k[0]);
            double low = 0, high = 1;
            for (int i = 0; i < 22; i++) {
                double u = (low + high) / 2;
                if (bezier(k[0], k[2], k[4], k[6], u) < t) low = u;
                else high = u;
            }
            return bezier(k[1], k[3], k[5], k[7], (low + high) / 2);
        }
    }

    record Curve(String id, double initial, java.util.List<Segment> segments) {
        double value(double t) {
            double last = initial;
            for (Segment s : segments) {
                if (t < s.k()[s.k().length - 2]) return s.value(t);
                last = s.k()[s.k().length - 1];
            }
            return last;
        }
    }

    static double bezier(double a, double b, double c, double d, double t) {
        double s = 1 - t;
        return s*s*s*a + 3*s*s*t*b + 3*s*t*t*c + t*t*t*d;
    }

    static java.util.List<Curve> readCurves(Path path) throws Exception {
        var json = (JSONObject) new JSONParser().parse(Files.readString(path));
        var curves = new ArrayList<Curve>();
        for (Object obj : (JSONArray) json.get("Curves")) {
            var c = (JSONObject) obj;
            if (!"Parameter".equals(c.get("Target"))) continue;
            var data = ((JSONArray) c.get("Segments")).stream()
                .mapToDouble(o -> ((Number) o).doubleValue()).toArray();
            var segments = new ArrayList<Segment>();
            double x = data[0], y = data[1];
            for (int i = 2; i < data.length;) {
                int type = (int) data[i++];
                double[] k = new double[type == 1 ? 8 : 4];
                k[0] = x;
                k[1] = y;
                System.arraycopy(data, i, k, 2, k.length - 2);
                i += k.length - 2;
                segments.add(new Segment(type, k));
                x = k[k.length - 2];
                y = k[k.length - 1];
            }
            curves.add(new Curve((String) c.get("Id"), data[1], segments));
        }
        return curves;
    }

    static void rasterize(CubismDrawables d, int i, CubismCanvasInfo canvas,
                          BufferedImage tex, int[] raster) {
        float[] p = d.getVertexPositions()[i], uv = d.getVertexUvs()[i];
        short[] indices = d.getIndices()[i];
        double scale = WIDTH / (double) canvas.getSizeInPixels()[0];
        double unit = canvas.getPixelsPerUnit() * scale;
        double ox = canvas.getOriginInPixels()[0] * scale, oy = canvas.getOriginInPixels()[1] * scale;
        for (int n = 0; n < indices.length; n += 3) {
            int a = 2 * indices[n], b = 2 * indices[n+1], c = 2 * indices[n+2];
            double ax = ox + p[a]*unit, ay = oy - p[a+1]*unit;
            double bx = ox + p[b]*unit, by = oy - p[b+1]*unit;
            double cx = ox + p[c]*unit, cy = oy - p[c+1]*unit;
            double area = (by-cy)*(ax-cx) + (cx-bx)*(ay-cy);
            if (Math.abs(area) < 1e-9) continue;
            int x0 = Math.max(0, (int) Math.floor(Math.min(ax, Math.min(bx, cx))));
            int x1 = Math.min(WIDTH, (int) Math.ceil(Math.max(ax, Math.max(bx, cx))));
            int y0 = Math.max(0, (int) Math.floor(Math.min(ay, Math.min(by, cy))));
            int y1 = Math.min(HEIGHT, (int) Math.ceil(Math.max(ay, Math.max(by, cy))));
            for (int y = y0; y < y1; y++) for (int x = x0; x < x1; x++) {
                double wa = ((by-cy)*(x+.5-cx) + (cx-bx)*(y+.5-cy)) / area;
                double wb = ((cy-ay)*(x+.5-cx) + (ax-cx)*(y+.5-cy)) / area;
                double wc = 1 - wa - wb;
                if (wa < -1e-6 || wb < -1e-6 || wc < -1e-6) continue;
                double u = wa*uv[a] + wb*uv[b] + wc*uv[c];
                double v = 1 - (wa*uv[a+1] + wb*uv[b+1] + wc*uv[c+1]);
                int tx = Math.min(tex.getWidth()-1, Math.max(0, (int)(u*tex.getWidth())));
                int ty = Math.min(tex.getHeight()-1, Math.max(0, (int)(v*tex.getHeight())));
                raster[y*WIDTH+x] = tex.getRGB(tx, ty);
            }
        }
    }

    static void render(CubismModel model, BufferedImage[] atlas, BufferedImage frame) {
        var d = model.getDrawables();
        var canvas = model.getCanvasInfo();
        int[] renderOrder = model.getRenderOrders();
        var ordering = new ArrayList<Integer>();
        for (int i=0; i<d.getCount(); i++) ordering.add(i);
        ordering.sort(Comparator.comparingInt(i -> renderOrder[i]));
        int[] dst = ((DataBufferInt) frame.getRaster().getDataBuffer()).getData();
        Arrays.fill(dst, 0xfff8f6fa);
        int[] drawing = new int[dst.length];
        Map<Integer, int[]> maskRasters = new HashMap<>();
        for (int i : ordering) {
            float opacity = d.getOpacities()[i];
            if (opacity == 0) continue;
            Arrays.fill(drawing, 0);
            rasterize(d, i, canvas, atlas[d.getTextureIndices()[i]], drawing);
            var masks = new ArrayList<int[]>();
            for (int m : d.getMasks()[i]) {
                masks.add(maskRasters.computeIfAbsent(m, key -> {
                    int[] raster = new int[dst.length];
                    rasterize(d, key, canvas, atlas[d.getTextureIndices()[key]], raster);
                    return raster;
                }));
            }
            for (int n = 0; n < dst.length; n++) {
                int pix = drawing[n], alpha = pix >>> 24;
                if (alpha == 0) continue;
                if (!masks.isEmpty()) {
                    double visible = 0;
                    for (int[] mask : masks) visible = 1 - (1-visible)*(1-(mask[n]>>>24)/255.0);
                    alpha = (int) Math.round(alpha * visible);
                }
                alpha = (int) Math.round(alpha * opacity);
                if (alpha == 0) continue;
                int bg = dst[n], inverse = 255 - alpha;
                int r = (((pix>>16)&255)*alpha + ((bg>>16)&255)*inverse + 127)/255;
                int g = (((pix>>8)&255)*alpha + ((bg>>8)&255)*inverse + 127)/255;
                int b = ((pix&255)*alpha + (bg&255)*inverse + 127)/255;
                dst[n] = (r<<16) | (g<<8) | b;
            }
        }
        frame.setRGB(0, 0, frame.getRGB(0, 0));
    }

    public static void main(String[] args) throws Exception {
        Path runtime = Path.of(args[0]);
        var curves = readCurves(Path.of(args[3]));
        try (var moc = CubismMoc.instantiate(Files.readAllBytes(runtime.resolve(args[4] + ".moc3")));
             var model = moc.instantiateModel()) {
            var parameters = model.getParameters();
            var ids = Arrays.asList(parameters.getIds());
            for (int i=0; i<ids.size(); i++) {
                System.err.printf("%s\t%s\t%s\t%s%n", ids.get(i),
                    parameters.getDefaultValues()[i], parameters.getMinimumValues()[i], parameters.getMaximumValues()[i]);
            }
            var pages = new ArrayList<BufferedImage>();
            for(int page=0;;page++){
                var file = runtime.resolve(args[4]+".2048").resolve(String.format("texture_%02d.png",page));
                if(!Files.exists(file))break;
                pages.add(ImageIO.read(file.toFile()));
            }
            var atlas=pages.toArray(BufferedImage[]::new);
            var frame = new BufferedImage(WIDTH, HEIGHT, BufferedImage.TYPE_INT_RGB);
            Path out = Path.of(args[1]);
            Files.createDirectories(out);
            int count=Integer.parseInt(args[2]);
            int skip=args.length>5?Integer.parseInt(args[5]):1;
            for (int i=0; i<count; i+=skip) {
                System.arraycopy(parameters.getDefaultValues(), 0, parameters.getValues(), 0, ids.size());
                for (Curve c : curves) {
                    int n = ids.indexOf(c.id());
                    if (n >= 0) parameters.getValues()[n] = (float)c.value(i/24.0);
                }
                model.update();
                render(model, atlas, frame);
                ImageIO.write(frame, "png", out.resolve(String.format("frame-%04d.png", i)).toFile());
            }
        }
    }
}
