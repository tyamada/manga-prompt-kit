import argparse
from bisect import bisect_right
import json
from pathlib import Path


SMILE_CUES = {
    "ParamMouthSmile": (
        (0.92, None), (1.28, 0.50), (1.53, 0.56), (1.91, 0.53),
        (2.09, 0.49), (2.66, None),
    ),
    "ParamEyeLSmile": (
        (1.03, None), (1.41, 0.22), (1.59, 0.28), (1.96, 0.26),
        (2.11, 0.22), (2.69, None),
    ),
    "ParamEyeRSmile": (
        (1.07, None), (1.44, 0.20), (1.62, 0.26), (1.99, 0.24),
        (2.13, 0.20), (2.72, None),
    ),
}


def sample_linear(times, values, time):
    right = bisect_right(times, time)
    if right == 0:
        return values[0]
    if right == len(times):
        return values[-1]
    previous = right - 1
    fraction = (time - times[previous]) / (times[right] - times[previous])
    return values[previous] + (values[right] - values[previous]) * fraction


def retime(curve, cues):
    segments = curve["Segments"]
    if any(segments[2::3]):
        raise ValueError(f"{curve['Id']} is expected to use linear motion segments.")
    times, values = segments[::3], segments[1::3]
    cue_times = [time for time, _ in cues]
    cue_values = [
        value if value is not None else sample_linear(times, values, time)
        for time, value in cues
    ]
    for index, time in enumerate(times):
        right = bisect_right(cue_times, time)
        if not 0 < right < len(cue_times):
            continue
        left = right - 1
        fraction = (time - cue_times[left]) / (cue_times[right] - cue_times[left])
        ease = fraction * fraction * (3 - 2 * fraction)
        segments[3 * index + 1] = round(
            cue_values[left] + (cue_values[right] - cue_values[left]) * ease, 6
        )


def make_motion(source, output):
    motion = json.loads(source.read_bytes())
    curves = {curve["Id"]: curve for curve in motion["Curves"]}
    for name, cues in SMILE_CUES.items():
        retime(curves[name], cues)
    output.write_text(json.dumps(motion, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Add Seo Nagi's greeting smile to the v29 short motion.")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    make_motion(args.source, args.output)
