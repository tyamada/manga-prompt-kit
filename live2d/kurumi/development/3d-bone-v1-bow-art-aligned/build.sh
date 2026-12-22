#!/bin/sh
set -eu
root=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
cd "$root"
# Extract the registered original layers beside the build scripts.
if [ ! -s parts/parts.tsv ]; then
    unzip -qn artifacts/registered-parts.zip -d .
fi
python3 source/bake.py
python3 source/layered_psd.py
editor=${CUBISM_DIR:-/Applications/Live2D Cubism 5.3}
java="$(/usr/libexec/java_home -v 21)/bin/java"
mkdir -p "$root/build/java-home/Library"
(
    cd "$root/parts"
    JAVA_TOOL_OPTIONS="-Xmx5g -Duser.home=$root/build/java-home" "$java" \
        -Djava.awt.headless=true -Djava.library.path="$editor/res" \
        -cp "$editor/res/*" "$root/source/BuildBody.java"
) > "$root/build/export.log" 2>&1
python3 source/preview.py "$@"
