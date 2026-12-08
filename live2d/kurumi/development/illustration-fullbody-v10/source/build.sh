#!/bin/sh
set -eu

source_dir=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
base_dir="$source_dir/../../illustration-fullbody-v9/source"
build_dir=$(CDPATH='' cd -- "$1" && pwd)
cubism_dir=${CUBISM_DIR:-/Applications/Live2D Cubism 5.3}
java=${CUBISM_BUILD_JAVA:-java}

python3 "$source_dir/prepare_cels.py" "$build_dir"
cd "$build_dir"
# Source-file mode isolates our classes from the signed Cubism classes.
{
    sed -n '/^import /p' "$source_dir/BuildKurumiPoses.java" "$base_dir/KurumiHeads.java"
    sed -n '/^class BuildKurumiPoses/,$p' "$source_dir/BuildKurumiPoses.java"
    sed -n '/^class KurumiHeads/,$p' "$base_dir/KurumiHeads.java"
} > BuildKurumiPoses.java
"$java" -Djava.awt.headless=true "-Djava.library.path=$cubism_dir/res" -cp "$cubism_dir/res/*" \
    BuildKurumiPoses.java "$base_dir/kurumi-illustration-v9.cmo3"
