"""Add registered point-rise art meshes to the existing v6 reconstruction."""
import re
import sys
from pathlib import Path

base_path, template_path, output = map(Path, sys.argv[1:])
base=base_path.read_text()
template=template_path.read_text()
key="        ApplyShowcaseKnee.apply(model);"
assert base.count(key)==1
base=base.replace(key,key+"\n        InstallPointRise.apply(model,Path.of(args[6]));")
base=base.replace("koyomi-showcase-weight-v6.","koyomi-point-intro-v23.")
imports=sorted(set(re.findall(r"^import .+;$",base+"\n"+template,re.M)))
base=base[base.index("class AddBowSleeveCels"):]
body=template[template.index("class InstallRegisteredArt"):template.index("    public static void main")]
body=body.replace("InstallRegisteredArt","InstallPointRise")
body=body.replace("ParamKoyomiRegisteredPose","ParamKoyomiPointRiseCel")
body=body.replace("登録原画の確認姿勢","指立ての上げ始めの中間原画")
body=body.replace("原画確認時の通常モデル表示","指立ての元の袖と手の表示")
body=body.replace("登録原画 ","指立ての中間原画 ")
body=body.replace("こよみ登録原画","こよみの指立て中間原画")
body=body.replace('String id="KoyomiRegistered"+index+label;','String id="KoyomiPointRise"+index+label;')
body=body.replace('CDeformerGuid hideWhenEnabled(CDeformerGuid parent)',
                  'CDeformerGuid hideWhenEnabled(CDeformerGuid parent, int number)')
body=body.replace('"KoyomiRegisteredBaseGate"','"KoyomiPointRiseMute"+number')
gate_start=body.index("    CDeformerGuid hideWhenEnabled")
gate_end=body.index("    record Tile",gate_start)
handoff_gate=body[gate_start:gate_end].replace("hideWhenEnabled","hideDuringHandoff").replace("KoyomiPointRiseMute","KoyomiHandoffMute")
handoff_gate=handoff_gate.replace("new float[]{0,1}","new float[]{0,125,126}").replace("i<2;i++","i<3;i++").replace("form.setOpacity(1-i);","form.setOpacity(i<2?1:0);")
body+=handoff_gate
body+='''    static void apply(CModelSource model, Path cels) throws Exception {
        var builder = new InstallPointRise(model, 258);
        var gates = new HashMap<CDeformerGuid,CDeformerGuid>();
        int order = -1;
        var alreadyMuted = new HashSet<String>();
        for (int art : java.util.stream.Stream.of(new int[]{6,30}, new int[]{43,137})
                        .flatMapToInt(range -> java.util.stream.IntStream.rangeClosed(range[0],range[1])).toArray()) {
            String id = String.format(Locale.ROOT, "PointArmArt%02d", art);
            alreadyMuted.add(id);
            var mesh = (CArtMeshSource) model.getAllDrawables().stream()
                .filter(d -> d.getId().toString().equals(id)).findFirst().orElseThrow();
            var parent = mesh.getTargetDeformerGuid();
            var gate = gates.computeIfAbsent(parent,
                key -> builder.hideWhenEnabled(key, gates.size()));
            mesh.setTargetDeformerGuid(gate);
            int meshOrder = mesh.getKeyforms().getFirst().getDrawOrder();
            if (order != -1 && order != meshOrder) throw new IllegalStateException("Point arm draw order changed");
            order = meshOrder;
        }
        var handoffGates = new HashMap<CDeformerGuid,CDeformerGuid>();
        var stock = Set.of("UpperSleeveR","ForeSleeveR","ElbowUnderR","CuffR","FrontCuffR");
        for (var drawable : model.getAllDrawables()) {
            if (!(drawable instanceof CArtMeshSource mesh)) continue;
            var id = mesh.getId().toString();
            boolean unmutedPointPose=id.startsWith("PointArmArt") && !alreadyMuted.contains(id);
            if (!(stock.contains(id) || id.startsWith("HandR") || id.startsWith("FistArmArt") || unmutedPointPose))
                continue;
            var parent = mesh.getTargetDeformerGuid();
            var gate = handoffGates.computeIfAbsent(parent,
                key -> builder.hideDuringHandoff(key, handoffGates.size()));
            mesh.setTargetDeformerGuid(gate);
        }
        var rows = Files.readAllLines(cels.resolve("point-cels.tsv"));
        if (rows.size() != 258) throw new IllegalStateException("Expected 258 pose in-betweens");
        for (int i=0;i<258;i++) {
            var row = rows.get(i).split("\\t");
            builder.add(cels.resolve("layers").resolve(row[0]+".png"),i+1,258,order,"Arm",
                        Integer.parseInt(row[1]),Integer.parseInt(row[2]));
        }
    }
}
'''
output.write_text("\n".join(imports)+"\n\n"+base.rstrip()+"\n\n"+body)
