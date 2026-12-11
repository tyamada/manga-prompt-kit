import com.live2d.sdk.cubism.core.CubismMoc;
import java.nio.file.Files;
import java.nio.file.Path;

public final class VerifyBow {
    public static void main(String[] args) throws Exception {
        var values = Files.readAllLines(Path.of(args[1]));
        try(var moc = CubismMoc.instantiate(Files.readAllBytes(Path.of(args[0])));
            var model = moc.instantiateModel()) {
            var parameter = model.findParameterView("ParamNagiBowFrame");
            var art = model.getDrawables();
            for (String value : values) {
                int current = Integer.parseInt(value);
                parameter.setValue(current);
                model.update();
                int visible = 0;
                for (int mesh=0; mesh<art.getCount(); mesh++) {
                    float opacity = art.getOpacities()[mesh];
                    if (opacity <= .001f) continue;
                    visible++;
                    String id = art.getIds()[mesh];
                    if (!id.equals(String.format("Bow%02d",current)) || opacity < .999f)
                        throw new IllegalStateException("Unexpected overlay at drawing " + current + ": " + id);
                }
                if (visible != 1) throw new IllegalStateException("Wrong visible mesh count: " + visible);
            }
        }
        System.out.println(values.size());
    }
}
