import com.live2d.sdk.cubism.core.CubismMoc;
import com.live2d.sdk.cubism.core.CubismModel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** Compare the eye drawables at the exact inputs used by the two previews. */
public final class VerifyEyeGeometry {
    private static final List<String> PREFIXES =
        List.of("Sclera", "UpperLid", "LowerLid", "Blink", "Iris");

    private static Map<String, Integer> eyes(CubismModel model) {
        var result = new HashMap<String, Integer>();
        var names = model.getDrawables().getIds();
        for (int i = 0; i < names.length; i++) {
            String name = names[i];
            if (PREFIXES.stream().anyMatch(p -> name.equals(p + "L") || name.equals(p + "R"))
                    || name.equals("ThinkingBrowL") || name.equals("BrowL")) {
                result.put(name, i);
            }
        }
        return result;
    }

    public static void main(String[] args) throws Exception {
        try (var oldMoc = CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
             var newMoc = CubismMoc.instantiate(Files.readAllBytes(Path.of(args[1])));
             var oldModel = oldMoc.instantiateModel();
             var newModel = newMoc.instantiateModel();
             var inputs = Files.lines(Path.of(args[2]))) {
            String[] keys = args[3].split(",");
            var oldParameters = Arrays.stream(keys).map(oldModel::findParameterView).toList();
            var newParameters = Arrays.stream(keys).map(newModel::findParameterView).toList();
            var oldEyes = eyes(oldModel);
            var newEyes = eyes(newModel);
            if (oldEyes.size() != 12 || !oldEyes.keySet().equals(newEyes.keySet())) {
                throw new IllegalStateException("Could not find the eyes and the protected screen-right eyebrow");
            }
            int frames = 0;
            float vertexDelta = 0, opacityDelta = 0;
            for (String row : (Iterable<String>) inputs::iterator) {
                String[] fields = row.split(",");
                if (fields.length != keys.length) throw new IllegalArgumentException("Invalid input row");
                for (int i = 0; i < fields.length; i++) {
                    float value = Float.parseFloat(fields[i]);
                    oldParameters.get(i).setValue(value);
                    newParameters.get(i).setValue(value);
                }
                oldModel.update();
                newModel.update();
                var a = oldModel.getDrawables();
                var b = newModel.getDrawables();
                var oldVertices = a.getVertexPositions();
                var newVertices = b.getVertexPositions();
                var oldOpacities = a.getOpacities();
                var newOpacities = b.getOpacities();
                for (var item : oldEyes.entrySet()) {
                    int i = item.getValue(), j = newEyes.get(item.getKey());
                    var points = oldVertices[i];
                    var current = newVertices[j];
                    if (points.length != current.length) throw new IllegalStateException("Eye mesh topology changed");
                    for (int k = 0; k < points.length; k++) {
                        vertexDelta = Math.max(vertexDelta, Math.abs(points[k] - current[k]));
                    }
                    opacityDelta = Math.max(opacityDelta, Math.abs(oldOpacities[i] - newOpacities[j]));
                }
                frames++;
            }
            if (vertexDelta > .000001f || opacityDelta > .000001f) {
                throw new IllegalStateException("Eye shape or opacity changed");
            }
            System.out.printf(java.util.Locale.ROOT,
                "{\"frames\":%d,\"protected_artmeshes\":%d,\"max_vertex_delta\":%g,\"max_opacity_delta\":%g}%n",
                frames, oldEyes.size(), vertexDelta, opacityDelta);
        }
    }
}
