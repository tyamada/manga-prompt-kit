#!/bin/bash
set -euo pipefail

if [[ $# != 1 || ! -f "$1" ]]; then
    printf 'Usage: %s /path/to/voicevox-narration.wav\n' "$0" >&2
    exit 2
fi

tool_dir=$(cd "$(dirname "$0")" && pwd)
voice_file=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
cubism='/Applications/Live2D Cubism 5.3'
app="$cubism/Live2D Cubism Viewer 5.3.app"
library="$cubism/res/basicplayer3.0.jar"
expected='0bd7af2ddf937e2b887a6c8653bc95dbff8d46109c86070b4cd0c0f76b161c12'
if [[ ! -f "$library" || $(shasum -a 256 "$library" | cut -d ' ' -f 1) != "$expected" ]]; then
    printf 'This startup fix was verified with the BasicPlayer library from Cubism Viewer 5.3.05.\n' >&2
    exit 1
fi

for cmd in ffmpeg javac jar python3; do
    command -v "$cmd" >/dev/null
done

work=$(mktemp -d /tmp/koyomi-v70-viewer.XXXXXX)
mkdir "$work/classes"
javac --release 17 -d "$work/classes" "$tool_dir/AudioStartup.java"
printf 'Premain-Class: AudioStartup\n' > "$work/agent.mf"
jar cfm "$work/audio-startup.jar" "$work/agent.mf" -C "$work/classes" .
cp -R "$tool_dir/../runtime" "$work/runtime"
ffmpeg -v error -i "$voice_file" -t 12 -c:a pcm_s16le "$work/runtime/narration.wav"
model="$work/runtime/koyomi-v70.model3.json"
python3 - "$model" <<'PY'
from pathlib import Path
import json
import sys

file = Path(sys.argv[1])
model = json.loads(file.read_text())
model["FileReferences"]["Motions"]["SmileBlinkCheck"][0]["Sound"] = "narration.wav"
file.write_text(json.dumps(model, indent=2) + "\n")
PY

open -n -a "$app" --env "JAVA_TOOL_OPTIONS=-javaagent:$work/audio-startup.jar=$work/agent.log" "$model"
printf 'Viewer test folder: %s\n' "$work"
