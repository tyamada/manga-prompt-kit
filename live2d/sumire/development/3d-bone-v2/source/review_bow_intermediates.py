"""Regression check for the two painted phases of the bow, using Core renders."""
import csv
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from review_bow_seam import frame, original, rgb
from review_bow_upper import FPS, FRAME_COUNT, OUT, ROOT, count_difference, panel

BASE = "863570bc"
REL = "live2d/sumire/development/3d-bone-v2"


def previous(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{REL}/{path}"], cwd=ROOT)


def review(before, after):
    if previous("source/projection.csv") != (ROOT / "source/projection.csv").read_bytes():
        raise ValueError("An original deformer projection changed")
    motion = "runtime/full-body-acceptance.motion3.json"
    old = json.loads(previous(motion))["Curves"]
    new = json.loads((ROOT / motion).read_bytes())["Curves"]
    if old != new[:-1] or new[-1]["Id"] != "ParamBowRise":
        raise ValueError("An original motion curve changed")
    idle = frame(after, 0)
    changed_below_head = max(
        count_difference(frame(before, n), frame(after, n), 325) for n in range(FRAME_COUNT))
    untouched_end = count_difference(idle, frame(after, 204))
    unchanged_peak = count_difference(frame(before, 148), frame(after, 148))
    with (OUT / "contacts-core.csv").open(encoding="utf-8") as f:
        core = {k: float(v) for k, v in next(csv.DictReader(f)).items()}
    result = dict(baseline=BASE, frames=FRAME_COUNT, fps=FPS,
                  body_projection_and_original_curves_unchanged=True,
                  max_changed_pixels_y325_to_floor=changed_below_head,
                  before_after_peak_pixel_difference=unchanged_peak,
                  idle_after_bow_pixel_difference=untouched_end, core=core)
    if (changed_below_head or untouched_end or core["entry_cel_frames"] == 0
            or core["rise_cel_frames"] == 0 or core["head_switch_overlap_frames_24fps"] > 0):
        raise ValueError(result)
    (OUT / "bow-intermediate-rig-results.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    entry, rise = (rgb(ROOT / f"art/bow-{name}.png") for name in ("entry", "rise"))
    panel([[(label, art), (f"BEFORE {n/FPS:.3f} s", frame(before, n)),
            (f"AFTER {n/FPS:.3f} s", frame(after, n))]
           for n, label, art in ((134,"ENTRY ART",entry),(148,"BOW ART",original()),(173,"RETURN ART",rise))],
          "bow-intermediate-rig-full.jpg", scale=.43)
    indices=(0,131,134,137,148,171,174,204)
    panel([[(f"{title} {n/FPS:.3f} s",frame(folder,n)) for n in indices]
           for title,folder in (("BEFORE",before),("AFTER",after))],
          "bow-intermediate-rig-steps.jpg",scale=.31)
    for label, indices in (("entry", range(131, 138)), ("rise", range(169, 176))):
        panel([[(f"{title} {n/FPS:.3f} s",frame(folder,n)) for n in indices]
               for title,folder in (("BEFORE",before),("AFTER",after))],
              f"bow-intermediate-rig-{label}.jpg", box=(122,45,390,336), scale=.72)


def video(before,after,out):
    out.mkdir(parents=True,exist_ok=True)
    for n in range(FRAME_COUNT):
        pair=Image.new("RGB",(1024,1048),"#f6f4f8")
        labels=ImageDraw.Draw(pair)
        for i,(title,folder) in enumerate((("BEFORE",before),("AFTER",after))):
            x=i*512
            pair.paste(frame(folder,n),(x,24))
            labels.text((x+12,6),f"{title}  {n/FPS:.3f} s  /  {n:03}",fill="#2f2835")
        pair.save(out/f"frame-{n:04}.png")


if __name__ == "__main__":
    before,after=map(Path,sys.argv[1:3])
    review(before,after)
    if len(sys.argv)>3:
        video(before,after,Path(sys.argv[3]))
