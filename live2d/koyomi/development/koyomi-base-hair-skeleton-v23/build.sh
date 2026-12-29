set -eu
res="/Applications/Live2D Cubism 5.3/res"
javac -proc:none -cp "$res/*" -d scratch Hair23.java
cd scratch
java -Xmx6g -Djava.awt.headless=true -Djava.library.path="$res" -cp ".:$res/*" koyomi.Hair23 "${1:-1}"
