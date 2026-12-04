import argparse
import csv
from itertools import groupby
from pathlib import Path
from statistics import median

OUTPUTS = (
    "ParamAngleX", "ParamAngleY", "ParamAngleZ", "ParamEyeLOpen", "ParamEyeROpen",
    "ParamEyeBallX", "ParamEyeBallY", "ParamMouthSmile", "ParamMouthOpenY",
)
UNIT_RANGE = {"ParamEyeLOpen", "ParamEyeROpen", "ParamMouthOpenY", "ParamMouthSmile"}


def rig_value(row, output):
    value = float(row[output])
    if output in UNIT_RANGE:
        return max(0, min(value, 1))
    return value


def read_run(path):
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError(f"No API samples in {path.name}")
    return rows


def steps(rows):
    previous = None
    for name, group in groupby(rows, key=lambda row: row["case"]):
        samples = list(group)
        if previous is not None:
            sent = float(samples[0]["sent_ms"])
            for output in OUTPUTS:
                target_name = "target_" + output
                old_target = float(previous[target_name])
                target = float(samples[0][target_name])
                if old_target == target:
                    continue
                base = rig_value(previous, output)
                displacement = target - base
                tolerance = 0.5 if output.startswith("ParamAngle") else 0.025
                signed_progress = [
                    (rig_value(row, output) - base) / displacement if abs(displacement) > tolerance else 1
                    for row in samples
                ]
                elapsed = [round(float(row["observed_ms"]) - sent, 2) for row in samples]
                changed = next((t for t, progress in zip(elapsed, signed_progress) if progress >= 0.1), "")
                abs_errors = [abs(rig_value(row, output) - target) for row in samples]
                last_outside = max((i for i, error in enumerate(abs_errors) if error > tolerance), default=-1)
                tail = elapsed[last_outside + 1:]
                settled = tail[0] if tail and (tail[-1] - tail[0] >= 65) else ""
                yield {
                    "run": samples[0]["run"], "case": name, "output": output, "target": target,
                    "response_ms": changed, "settled_ms": settled,
                    "best_error": round(min(abs_errors), 5), "end_error": round(abs_errors[-1], 5),
                    "samples": len(samples),
                }
        previous = samples[-1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    options = parser.parse_args()
    paths = sorted(options.folder.glob("run-*.csv"))
    if not paths:
        raise SystemExit("No VTube Studio run CSVs found.")
    summaries = []
    for path in paths:
        rows = read_run(path)
        duration = (float(rows[-1]["sent_ms"]) - float(rows[0]["sent_ms"])) / 1000
        print(f"{path.name}: {len(rows)} samples over {duration:.2f} s ({(len(rows)-1)/duration:.1f} Hz)")
        summaries.extend(steps(rows))
    with (options.folder / "step-summary.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(summaries[0]))
        writer.writeheader()
        writer.writerows(summaries)

    normal = [
        row for row in summaries
        if not row["case"].startswith(("blink_", "speech_", "combined_blink"))
    ]
    for output in OUTPUTS:
        records = [row for row in normal if row["output"] == output]
        if not records:
            continue
        starts = [row["response_ms"] for row in records if row["response_ms"] != ""]
        settles = [row["settled_ms"] for row in records if row["settled_ms"] != ""]
        onset = f"{median(starts):.1f} ms" if starts else "not observed"
        finish = f"{median(settles):.1f} ms" if settles else "not observed"
        print(f"{output}: onset {onset}; settled {len(settles)}/{len(records)} ({finish}); "
              f"worst final error {max(row['end_error'] for row in records):.4f}")
    for label in ("blink_both", "blink_left", "blink_right", "combined_blink"):
        records = [row for row in summaries if row["case"] == label]
        print(f"{label}: best error range {min(row['best_error'] for row in records):.4f}-"
              f"{max(row['best_error'] for row in records):.4f}")


if __name__ == "__main__":
    main()
