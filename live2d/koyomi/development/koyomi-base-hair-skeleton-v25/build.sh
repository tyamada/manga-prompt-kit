set -eu
res="/Applications/Live2D Cubism 5.3/res"
javac -proc:none -cp "$res/*" -d scratch Hair25.java
cd scratch
java -Xmx12g -Djava.awt.headless=true -Djava.library.path="$res" -cp ".:$res/*" koyomi.Hair25 "${1:-1}"
