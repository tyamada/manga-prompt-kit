"""Review the palm action and its effect on the existing full-body motion."""
import csv
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from review_bow_seam import frame
from review_bow_upper import OUT, ROOT, count_difference, panel

BASE = "baae2c70"
REL = "live2d/sumire/development/3d-bone-v2"


def verify(played, before, after):
    motion = "runtime/full-body-acceptance.motion3.json"
    old = subprocess.check_output(["git","show",f"{BASE}:{REL}/{motion}"],cwd=ROOT)
    if old != (ROOT/motion).read_bytes():
        raise ValueError("The existing acceptance motion changed")
    neutral = frame(played,0)
    end = count_difference(neutral,frame(played,108))
    lower = max(count_difference(neutral, frame(played,n), 560) for n in range(109))
    legacy = max(count_difference(frame(before,n),frame(after,n)) for n in range(205))
    margin = min(int(np.where(np.any(np.asarray(frame(played,n)) != np.asarray(frame(played,n))[0,0],axis=-1))[1].min())
                 for n in range(109))
    with (OUT/"palm-core.csv").open(encoding="utf-8") as f:
        core={key:float(value) for key,value in next(csv.DictReader(f)).items()}
    result=dict(baseline=BASE,fps=24,palm_frames=109,full_body_regression_frames=205,
        final_idle_pixel_difference=end,max_lower_body_difference=lower,
        max_existing_motion_pixel_difference=legacy,min_screen_left_margin=margin,core=core)
    if end or lower or margin<2 or legacy>12:
        raise ValueError(result)
    (OUT/"palm-presentation-results.json").write_text(
        json.dumps(result,indent=2)+"\n",encoding="utf-8",newline="\n")
    frames=(0,19,30,38,48,67,80,108)
    panel([[(f"{n/24:.3f} s",frame(played,n)) for n in frames]],"palm-presentation-frames.jpg",scale=.29)
    panel([[(f"{n/24:.3f} s",frame(played,n)) for n in indices]
           for indices in (range(29,36),range(64,71))],
          "palm-presentation-wrist.jpg",box=(0,205,226,464),scale=.82)
    art=Image.open(ROOT/"art/palm-present-raw.png").convert("RGB")
    panel([[("PALM ART",art),("CORE AT 2.000 s",frame(played,48))]],
          "palm-presentation-art-comparison.jpg",scale=.69)


if __name__=="__main__":
    verify(*map(Path,sys.argv[1:]))
