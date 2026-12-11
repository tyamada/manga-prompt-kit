#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
development=$(dirname "$root")
build=$(mkdir -p "${1:-$root/build}" && cd "${1:-$root/build}" && pwd)
base="$development/art-revision-v1"
cubism=${CUBISM_DIR:-/Applications/Live2D Cubism 5.3}
java=${JAVA_BIN:-/opt/homebrew/opt/openjdk/bin/java}
python3 "$development/art-revision-v5/source/prepare.py" "$root" "$build"
for version in 3 6 9; do
    cp "$development/illustration-fullbody-v$version/source/layers/"*.png "$build/layers/"
done
for n in 1 2 3; do
    layer="HandRWaveBridge$n.png"
    if [ ! -f "$build/layers/$layer" ]; then
        cp "$development/illustration-fullbody-v8/source/layers/$layer" "$build/layers/"
    fi
done
python3 "$development/art-revision-v5/source/face_layers.py" "$root" "$build"
cp "$root/verification/edge-fit.tsv" "$build/edge-fit.tsv"
cat "$base/source/parts.tsv" "$build/art.tsv" > "$build/parts.tsv"
(
    cd "$build"
    "$java" -Djava.awt.headless=true -Djogamp.gluegen.UseTempJarCache=false \
        "-Djava.library.path=$cubism/Live2D Cubism Editor 5.3.app/Contents/app" \
        -cp "$cubism/res/*" "$root/source/BuildFresh.java" -16 18
)
mkdir -p "$build/runtime"
python3 "$root/source/derive_runtime.py" \
    "$development/art-revision-v23/runtime/koyomi-art-revision-v23" "$build" \
    "$build/runtime/koyomi-art-revision-v24"
