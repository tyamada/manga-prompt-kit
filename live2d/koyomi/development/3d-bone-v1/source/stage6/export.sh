set -eu
src=$(cd "$(dirname "$0")" && pwd)
cd "$1"
cubism="${CUBISM_DIR:-/Applications/Live2D Cubism 5.3}"
"${JAVA_BIN:-/opt/homebrew/opt/openjdk/bin/java}" -Xmx4g -Djava.awt.headless=true -Djogamp.gluegen.UseTempJarCache=false \
 "-Djava.library.path=$cubism/Live2D Cubism Editor 5.3.app/Contents/app" -cp "$cubism/res/*" "$src/Integrated.java"
