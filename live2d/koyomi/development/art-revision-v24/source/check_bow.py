"""Check that only the exported draw order was repaired."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np

root = Path(__file__).resolve().parents[1]
prior = root.parent / "art-revision-v23/runtime/koyomi-art-revision-v23"
current = Path(sys.argv[1])
adapter = root.parent / "art-revision-v1/source/check_core.py"
spec = importlib.util.spec_from_file_location("core", adapter)
core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(core)
old, new = [core.Model(p) for p in (prior, current)]
parts = ("ForeSleeveR", "ForeSleeveL", "CuffR", "CuffL", "HandR", "HandL")
index = {name: new.names.index(name) for name in (*parts, "Torso")}
bow_checks = []
other_samples = 0
maximum_delta = 0.0
for file in sorted((prior / "motions").glob("*.json")):
    assert file.read_bytes() == (current / "motions" / file.name).read_bytes()
    doc = json.loads(file.read_text())
    duration = doc["Meta"]["Duration"]
    curves = {c["Id"]: core.curve(c["Segments"]) for c in doc["Curves"] if c["Target"] == "Parameter"}
    bow = file.name == "gesture-thanks.motion3.json"
    times = np.linspace(0, duration, round(duration*(120 if bow else 30))+1)
    if bow:
        times = np.unique(np.r_[times,.48,.96,1.43,1.79])
    for time in times:
        pose = {key: curve(time) for key, curve in curves.items()}
        a, b = [model.update(pose) for model in (old,new)]
        maximum_delta = max(maximum_delta, max(float(np.abs(a[k]-b[k]).max()*512) for k in a))
        assert maximum_delta < .002, (file.name,time,maximum_delta)
        if bow:
            torso = pose["ParamRigBowTorso"]
            if torso >= .35:
                assert all(new.orders[index[p]] > new.orders[index["Torso"]] for p in parts)
                assert all(new.opac[index[p]] > .99 for p in parts)
            bow_checks.append(torso)
        else:
            other_samples += 1
assert len(bow_checks) > 250 and max(bow_checks) == 1.5
report = {
    "allMotionFilesByteIdentical":True, "maximumVertexDifferencePx":maximum_delta,
    "otherMotionSamples":other_samples,"bowSamples":len(bow_checks),
    "bowSamplesAboveOne":sum(1 for t in bow_checks if t > 1),
    "forearmCuffAndHandDrawOrderCheckedAboveTorso":list(parts),
}
Path(sys.argv[2]).write_text(json.dumps(report,indent=2)+"\n")
