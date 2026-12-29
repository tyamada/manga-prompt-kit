set -eu
res="/Applications/Live2D Cubism 5.3/res"
javac -proc:none -cp "$res/*" -d scratch Hair24.java
cd scratch
java -Xmx6g -Djava.awt.headless=true -Djava.library.path="$res" -cp ".:$res/*" koyomi.Hair24 "${1:-1}"
