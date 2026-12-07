import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.artMesh.CArtMeshSource;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.type.CDeformerGuid;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.doc.CoordType;

class BuildKurumiPoses {
    private static final CDeformerGuid ROOT = CDeformerGuid.Companion.a();
    private static final CoordType CANVAS = new CoordType("Canvas");
    private static final CoordType LOCAL = new CoordType("DeformerLocal");
    private static final String VERSION = "kurumi-illustration-v12";

    private static KurumiHeads.Key neutralKeys(KurumiHeads.Key key, int max) {
        return new KurumiHeads.Key(key.parameter(), List.of(0f, .499f, .501f, (float) max), null);
    }

    public static void main(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model = CModelSource.Companion.a(new File(args[0]), false);
        var reference = (CArtMeshSource) model.getObject("Face");
        var pose = KurumiHeads.make(model, "ParamKurumiPoseArt", "全身動作原画", 0, 14,
                                   KurumiHeads.narrowEdges(0, 14));
        var expression = KurumiHeads.make(model, "ParamKurumiExpressionArt", "表情原画", 0, 6,
                                         KurumiHeads.narrowEdges(0, 6));
        var poseNeutral = neutralKeys(pose, 14);
        var expressionNeutral = neutralKeys(expression, 6);
        var gates = new HashMap<CDeformerGuid, CDeformerGuid>();
        var meshes = List.copyOf(model.getAllArtMeshes());
        for (var mesh : meshes) {
            var parent = mesh.getTargetDeformerGuid();
            var finalGate = gates.computeIfAbsent(parent, key -> {
                var suffix = String.valueOf(gates.size());
                var poseGate = KurumiHeads.opacityGate(model, mesh, "KurumiNewPoseGate" + suffix,
                                                        poseNeutral, false, parent);
                return KurumiHeads.opacityGate(model, mesh, "KurumiNewExpressionGate" + suffix,
                                                expressionNeutral, false, poseGate.getGuid()).getGuid();
            });
            if (ROOT.equals(parent)) {
                for (var form : mesh.getKeyforms()) {
                    form.setPositions(KurumiHeads.warpLocal(form.getPositions()));
                    form.setCoordType(LOCAL);
                }
            }
            mesh.setTargetDeformerGuid(finalGate);
        }

        var expressionGate = KurumiHeads.opacityGate(model, reference, "KurumiMotionPriority",
                                                      poseNeutral, false, ROOT);
        var pages = new ArrayList<CTextureAtlas>();
        CTextureAtlas atlas = null;
        int pageX = 8;
        int pageY = 8;
        int rowHeight = 0;
        for (var line : Files.readAllLines(Path.of("cels.tsv"))) {
            var fields = line.split("\t");
            boolean isShoes = fields[0].equals("IdleShoes");
            boolean drivesPose = isShoes || fields[0].equals("Pose");
            int index = Integer.parseInt(fields[1]);
            String name = fields[2];
            float x = Float.parseFloat(fields[3]);
            float y = Float.parseFloat(fields[4]);
            float scale = Float.parseFloat(fields[5]);
            var image = ImageIO.read(new File(name + ".png"));
            if (pageX + image.getWidth() + 8 > 2048) {
                pageX = 8;
                pageY += rowHeight + 8;
                rowHeight = 0;
            }
            if (atlas == null || pageY + image.getHeight() + 8 > 2048) {
                atlas = new CTextureAtlas(model, "くるみ全身動作・表情原画 " + (pages.size() + 1), 2048, 2048);
                pages.add(atlas);
                model.getTextureManager().addTextureAtlas(atlas, model.getTextureManager().getTextureAtlases().size());
                pageX = 8;
                pageY = 8;
                rowHeight = 0;
            }
            var sprite = new KurumiHeads.Sprite(name, x, y, scale, image.getWidth(), image.getHeight());
            float right = x + image.getWidth() * scale;
            float bottom = y + image.getHeight() * scale;
            float[] rect = {x, y, right, y, x, bottom, right, bottom};
            var cel = KurumiHeads.sprite(model, reference, atlas, sprite, pageX, pageY, 1, 1, rect);
            cel.setTargetDeformerGuid(drivesPose ? ROOT : expressionGate.getGuid());
            var key = drivesPose ? pose : expression;
            var forms = new ArrayList<KurumiHeads.Form>();
            for (int i = 0; i < key.values().size(); i++) {
                int state = Math.round(key.values().get(i));
                boolean visible = isShoes ? state >= 5 && state <= 10 : state == index;
                forms.add(new KurumiHeads.Form(drivesPose ? rect.clone() : KurumiHeads.warpLocal(rect),
                    isShoes ? 699 : 700, visible ? 1 : 0,
                    drivesPose ? CANVAS : LOCAL, List.of(i)));
            }
            KurumiHeads.setKeys(cel, List.of(key), forms);
            pageX += image.getWidth() + 8;
            rowHeight = Math.max(rowHeight, image.getHeight());
        }

        var progress = Class.forName("com.live2d.util.a.a");
        var zero = progress.getMethod("e").invoke(null);
        for (var page : pages) {
            page.getClass().getMethod("updateTexture", boolean.class, boolean.class, progress)
                .invoke(page, true, true, zero);
        }
        model.updateModelInstances();
        var output = new File(VERSION + ".cmo3");
        if (!model.saveModel(output, false)) throw new IllegalStateException("CMO3 save failed");
        var reloaded = CModelSource.Companion.a(output, false);
        var settings = new CMocExportSetting();
        settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setExportInvisiblePart(true);
        settings.setExportInvisibleArtMesh(true);
        settings.setOriginX(832);
        settings.setOriginY(1760);
        settings.setPixelsPerUnit(1664);
        var exporter = new com.live2d.cubism.doc.model.exporter.x();
        exporter.a(settings);
        var pack = (dE) exporter.getClass().getMethod("a", CModelSource.class, progress)
                                .invoke(exporter, reloaded, zero);
        var bytes = new byte[pack.a().size()];
        for (int i = 0; i < bytes.length; i++) bytes[i] = pack.a().get(i);
        Files.write(Path.of(VERSION + ".moc3"), bytes);
        Files.writeString(Path.of(VERSION + ".cdi3.json"), new CDisplayInfoJsonParser().a(reloaded, true, true));
        for (int i = 0; i < pack.b().size(); i++) {
            pack.b().get(i).getImage().writeImage(new File("texture_" + i + ".png"));
        }
        System.out.println("EXPORTED");
        System.exit(0);
    }
}
