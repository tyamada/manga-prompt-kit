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

runtime_src="${KOYOMI_V70_RUNTIME:-$tool_dir/../../../../../../koyomi-live2d/development/v70-single-left-eyelid/runtime}"
if [[ ! -d "$runtime_src" ]]; then
    printf 'Set KOYOMI_V70_RUNTIME to the v70 runtime folder from %s\n' 'https://github.com/tyamada/koyomi-live2d/tree/57d053836cf6b169c1e3cdc5e6a3a9b3f9d341ff/development/v70-single-left-eyelid/runtime' >&2
    exit 1
fi

work=$(mktemp -d /tmp/koyomi-v70-viewer.XXXXXX)
trap 'rm -rf -- "$work"' EXIT
python3 - "$runtime_src" "$work/runtime" <<'PYTHON'
from hashlib import sha256
from pathlib import Path
import sys

source, target = map(Path, sys.argv[1:])
expected = {
    "breathing.motion3.json": "0e582b182d58993a5a3670982340985827a0465b774dc953b212a25a873e09a1",
    "koyomi-v70.2048/texture_00.png": "2b3e6c9b89ca49937519b37e64e84c47bb7fc6662dae251abd88fc5c1367a1d3",
    "koyomi-v70.cdi3.json": "d2baf3c2ddcf2f230d070598b0724bfc5361ea752f2e5db034745ffe5e96a317",
    "koyomi-v70.moc3": "37ee017f67ca7da30a5db52b5244f78c1c36645eed6b215b75a074ade1567660",
    "koyomi-v70.model3.json": "9f9f3c78aa9c8f1e02d85819d6e7b09d0c50e1cb0b3a8dc1c1e26f947aa6fd97",
    "koyomi-v70.physics3.json": "845a8490d16d6ebabde515df8e22eb0ad3168a9fdf6e7cee4d372ffdbb887af0",
    "smile-blink-check.motion3.json": "575be03e163cb2c1f5417cfba5bffa8cf5f0a9f9819f8bd99a3d66aa63bbb2ff"
}
for name, digest in expected.items():
    path = source / name
    if not path.is_file() or path.is_symlink():
        sys.exit(f"Missing or invalid v70 file: {name}")
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        sys.exit(f"v70 SHA-256 mismatch: {name}")
    copy = target / name
    copy.parent.mkdir(parents=True, exist_ok=True)
    copy.write_bytes(data)
PYTHON

mkdir "$work/classes"
javac --release 17 -d "$work/classes" "$tool_dir/AudioStartup.java"
printf 'Premain-Class: AudioStartup\n' > "$work/agent.mf"
jar cfm "$work/audio-startup.jar" "$work/agent.mf" -C "$work/classes" .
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
trap - EXIT
printf 'Viewer test folder: %s\n' "$work"
