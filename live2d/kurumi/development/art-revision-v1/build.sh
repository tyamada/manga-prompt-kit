#!/bin/sh
set -eu

root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
build_dir="${1:-$root/build}"
mkdir -p "$build_dir"
build_dir=$(CDPATH='' cd -- "$build_dir" && pwd)
cubism=${CUBISM_DIR:-/Applications/Live2D Cubism 5.3}
java="$(/usr/libexec/java_home -v 21)/bin/java"

mkdir -p "$build_dir/java-home/Library"
python3 "$root/source/prepare.py" \
    "$root/input/idle.png" "$root/input/wave" "$root/input/other" "$build_dir/paint"
python3 "$root/source/transitions.py" \
    "$build_dir/paint" "$root/input" "$root/input/pose-manifest.json" "$build_dir/model"
(
    cd "$build_dir/model"
    JAVA_TOOL_OPTIONS="-Duser.home=$build_dir/java-home" "$java" -Djava.awt.headless=true \
        "-Djava.library.path=$cubism/res" -cp "$cubism/res/*" "$root/source/RebuildKurumi.java"
)
python3 "$root/source/package.py" "$build_dir/runtime" "$build_dir/model" "$root/input/v1"
