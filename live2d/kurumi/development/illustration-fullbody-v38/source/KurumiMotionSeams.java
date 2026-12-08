package kurumi.yaw;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.HashMap;

import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.drawable.artMesh.CArtMeshSource;
import com.live2d.graphics3d.editableMesh.*;
import com.live2d.cubism.doc.model.exporter.*;

class KurumiMotionSeams {
    private static final float[] ARM_ROWS = {0, .16f, .31f, .41f, .49f, .60f, .75f, .88f, 1};

    private static float[] subdivide(float[] quad) {
        if (quad.length != 8) throw new IllegalArgumentException("Expected a four-vertex arm");
        float[] rows = new float[4 * ARM_ROWS.length];
        for (int row = 0; row < ARM_ROWS.length; row++) {
            for (int axis = 0; axis < 4; axis++) {
                rows[4 * row + axis] = quad[axis] + ARM_ROWS[row] * (quad[axis + 4] - quad[axis]);
            }
        }
        return rows;
    }

    private static void subdivideMesh(CArtMeshSource mesh) {
        var uvs = subdivide(mesh.getUvs());
        var edges = new GEditableMesh2();
        edges.setCoordType(mesh.getDefaultKeyForm().getCoordType());
        edges.setUseDelaunayTriangulation(false);
        var indices = new ArrayList<Integer>();
        for (int at = 0; at < uvs.length / 2; at++) {
            edges.addPoint(uvs[2 * at], uvs[2 * at + 1], MPoint2.PointType.NORMAL, at + 1);
            if (at % 2 == 1) edges.addEdge(at - 1, at, MEdge.EdgeType.USER_TRIANGULATION, false, false);
            if (at >= 2) edges.addEdge(at - 2, at, MEdge.EdgeType.USER_TRIANGULATION, false, false);
            if (at >= 3 && at % 2 == 1) {
                edges.addEdge(at - 3, at, MEdge.EdgeType.USER_TRIANGULATION, false, false);
                indices.addAll(List.of(at - 3, at, at - 2, at - 3, at - 1, at));
            }
        }
        edges.setNextPointUid(uvs.length / 2 + 1);
        mesh.setEditableMesh(edges);
        mesh.setPositions(uvs.clone());
        mesh.setUvs(uvs);
        mesh.setIndices(indices.stream().mapToInt(Integer::intValue).toArray());
    }

    private static float center(float[] xy, int axis) {
        return (xy[axis] + xy[axis + 2] + xy[axis + 4] + xy[axis + 6]) / 4;
    }

    private static void adjustGesture(CModelSource model, CArtMeshSource shoulder) {
        String name = shoulder.getId().toString();
        String prefix = name.substring(0, name.length() - "Shoulder".length());
        var elbow = (CArtMeshSource) model.getObject(prefix + "Elbow");
        var elbows = new HashMap<List<Integer>, KurumiCels.Form>();
        for (var form : KurumiCels.forms(elbow)) elbows.put(form.keys(), form);
        var shoulders = new ArrayList<KurumiCels.Form>();
        var lower = new ArrayList<KurumiCels.Form>();
        for (var original : KurumiCels.forms(shoulder)) {
            var elbowForm = elbows.get(original.keys());
            float[] upper = original.xy().clone();
            float[] forearm = elbowForm.xy().clone();
            if (original.opacity() > 0) {
                float cx = center(upper, 0);
                float cy = center(upper, 1);
                float dx = (center(forearm, 0) - cx) * 1920;
                float dy = (center(forearm, 1) - cy) * 3712;
                float distance = (float) Math.hypot(dx, dy);
                if (distance > 0.01f) {
                    dx /= distance;
                    dy /= distance;
                    for (int i = 0; i < upper.length; i += 2) {
                        float along = (upper[i] - cx) * 1920 * dx + (upper[i + 1] - cy) * 3712 * dy;
                        float proximal = Math.clamp(.5f - along / distance, 0, 1);
                        if (name.contains("_wave_")) {
                            // The inside of the raised right sleeve overlaps the blouse.
                            upper[i] += 22 * proximal / 1920;
                        } else {
                            // The two cuts of the palm sleeve overlap at the elbow.
                            float extension = 21 * (1 - proximal);
                            upper[i] += extension * dx / 1920;
                            upper[i + 1] += extension * dy / 3712;
                            float fromElbow = (forearm[i] - center(elbowForm.xy(), 0)) * 1920 * dx
                                + (forearm[i + 1] - center(elbowForm.xy(), 1)) * 3712 * dy;
                            float backing = 14 * Math.clamp(.5f - fromElbow / distance, 0, 1);
                            forearm[i] -= backing * dx / 1920;
                            forearm[i + 1] -= backing * dy / 3712;
                        }
                    }
                }
            }
            shoulders.add(new KurumiCels.Form(upper, original.order(), original.opacity(), original.coord(), original.keys()));
            lower.add(new KurumiCels.Form(forearm, elbowForm.order(), elbowForm.opacity(), elbowForm.coord(), elbowForm.keys()));
        }
        KurumiCels.setKeys(shoulder, KurumiCels.keys(shoulder), shoulders);
        if (name.contains("_palm_")) KurumiCels.setKeys(elbow, KurumiCels.keys(elbow), lower);
    }

    private static void adjustBow(CArtMeshSource mesh) {
        String id = mesh.getId().toString();
        var forms = KurumiCels.forms(mesh);
        var keys = KurumiCels.keys(mesh);
        boolean skirt = id.startsWith("BowSkirt");
        boolean subdivide = !skirt && !id.startsWith("BowUpper1");
        if (subdivide) subdivideMesh(mesh);
        var updated = new ArrayList<KurumiCels.Form>();
        for (var form : forms) {
            float[] xy = subdivide ? subdivide(form.xy()) : form.xy().clone();
            if (form.opacity() > 0 && skirt) {
                // The skirt stays in front of the thigh at intermediate bow depths.
                float middle = (xy[0] + xy[2]) / 2;
                for (int i = 0; i < xy.length; i += 2) {
                    float hem = Math.max(0, i / 4 / 4f - .45f) / .55f;
                    xy[i] += (xy[i] - middle) * .045f * hem;
                    xy[i + 1] += 22 * hem / 3712;
                }
            } else if (form.opacity() > 0) {
                float direction = id.endsWith("R") ? 1 : -1;
                for (int r = 0; r < ARM_ROWS.length; r++) {
                    float weight = Math.clamp((.64f - ARM_ROWS[r]) / .20f, 0, 1);
                    float offset = direction * 16 * weight / 1920;
                    xy[4 * r] += offset;
                    xy[4 * r + 2] += offset;
                }
            }
            updated.add(new KurumiCels.Form(xy, form.order(), form.opacity(), form.coord(), form.keys()));
        }
        KurumiCels.setKeys(mesh, keys, updated);
    }

    private static void install(CModelSource model) {
        for (var mesh : model.getAllArtMeshes()) {
            String id = mesh.getId().toString();
            if (id.matches("Gesture_Cel_(wave|palm)_[A-Za-z0-9_]+_Shoulder")) adjustGesture(model, mesh);
            if (id.matches("BowUpper[1-4]_Arm[RL]|BowSkirt[1-4]")) adjustBow(mesh);
        }
    }

    public static void main(String[] args) throws Exception {
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        var model = CModelSource.Companion.a(new File(args[0]), false);
        var task = Class.forName("com.live2d.util.a.a");
        var progress = task.getMethod("e").invoke(null);
        install(model);
        model.updateModelInstances();
        var output = new File("kurumi-illustration-v38.cmo3");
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
        var pack = (dE) exporter.getClass().getMethod("a", CModelSource.class, task)
            .invoke(exporter, reloaded, progress);
        var bytes = new byte[pack.a().size()];
        for (int i = 0; i < bytes.length; i++) bytes[i] = pack.a().get(i);
        Files.write(Path.of("kurumi-illustration-v38.moc3"), bytes);
        Files.writeString(Path.of("kurumi-illustration-v38.cdi3.json"),
            new CDisplayInfoJsonParser().a(reloaded, true, true));
        for (int i = 0; i < pack.b().size(); i++) {
            pack.b().get(i).getImage().writeImage(new File("texture_" + i + ".png"));
        }
        System.exit(0);
    }
}
