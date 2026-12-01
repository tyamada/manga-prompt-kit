"""Add Sumire v07 eye, brow and hair choreography to the v04 motion."""

import argparse
import json
from pathlib import Path


# Seconds are aligned to the original narration. Positive gaze X is screen-right.
CHOREOGRAPHY = {
    "ParamEyeBallX": [(0, 0), (2.95, 0), (3.36, .61), (4.30, .56), (4.85, .12),
                      (5.27, 0), (6.35, -.21), (7.40, -.15), (8.14, 0),
                      (9.56, .1), (10.78, 0), (19.7, 0)],
    "ParamEyeBallY": [(0, 0), (.62, -.07), (1.17, 0), (3.33, -.1), (4.20, -.16),
                      (5.20, 0), (6.57, -.2), (7.67, -.13), (8.46, 0),
                      (9.69, .22), (10.38, .12), (11.20, 0), (19.7, 0)],
    "ParamBrowLY": [(0, 0), (3.50, .13), (5.20, 0), (6.55, -.21), (8.10, -.1),
                    (9.68, .57), (10.72, .38), (11.60, .06), (12.49, .34),
                    (14.21, .14), (16.10, .12), (18.90, 0), (19.7, 0)],
    "ParamBrowRY": [(0, 0), (3.53, .05), (5.18, 0), (6.55, -.12), (8.15, -.08),
                    (9.71, .48), (10.82, .32), (11.57, .05), (12.51, .14),
                    (14.23, .06), (16.09, .09), (18.90, 0), (19.7, 0)],
    "ParamEyeLSmile": [(0, 0), (5.85, 0), (6.57, .42), (7.66, .28), (8.71, 0),
                       (14.80, 0), (16.08, .62), (17.83, .51), (19.7, .34)],
    "ParamEyeRSmile": [(0, 0), (5.87, 0), (6.61, .39), (7.70, .23), (8.74, 0),
                       (14.89, 0), (16.12, .55), (17.90, .47), (19.7, .30)],
    "ParamHairSideL": [(0, 0), (.48, 0), (.76, -.38), (1.07, .23), (1.58, 0),
                       (3.55, .23), (4.09, -.14), (4.75, 0), (9.44, 0),
                       (9.88, .39), (10.26, -.22), (10.85, 0), (12.58, .18),
                       (13.31, 0), (19.7, 0)],
    "ParamHairSideR": [(0, 0), (.52, 0), (.82, -.30), (1.19, .19), (1.69, 0),
                       (3.66, -.17), (4.13, .12), (4.82, 0), (9.52, 0),
                       (9.96, .31), (10.36, -.15), (10.95, 0), (12.68, -.13),
                       (13.37, 0), (19.7, 0)],
}


def eased_curve(parameter, knots):
    """Use restricted Cubism Béziers with level tangents at the cue points."""
    segments = list(knots[0])
    for (start, a), (end, b) in zip(knots, knots[1:]):
        third = (end - start) / 3
        segments.extend([1, round(start + third, 6), a, round(end - third, 6), b, end, b])
    return {"Target": "Parameter", "Id": parameter, "Segments": segments}


def build(source, destination):
    motion = json.loads(source.read_text(encoding="utf-8-sig"))
    additions = [eased_curve(parameter, knots) for parameter, knots in CHOREOGRAPHY.items()]
    existing = {curve["Id"] for curve in motion["Curves"]}
    if existing & CHOREOGRAPHY.keys():
        raise ValueError("Expected the original v04 motion with no duplicate parameter IDs.")
    if motion["Meta"]["Duration"] != 19.7:
        raise ValueError("Unexpected v04 duration. Recheck the cue timings.")
    added_segments = sum(len(knots) - 1 for knots in CHOREOGRAPHY.values())
    motion["Curves"].extend(additions)
    motion["Meta"]["CurveCount"] = len(motion["Curves"])
    motion["Meta"]["TotalSegmentCount"] += added_segments
    motion["Meta"]["TotalPointCount"] += 3 * added_segments + len(additions)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(motion, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    arguments = parser.parse_args()
    build(arguments.source, arguments.destination)
