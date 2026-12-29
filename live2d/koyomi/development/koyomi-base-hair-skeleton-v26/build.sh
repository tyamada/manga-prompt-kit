set -eu
res="/Applications/Live2D Cubism 5.3/res"
javac -proc:none -cp "$res/*" -d scratch Hair26.java
cd scratch
java -Xmx12g -Djava.awt.headless=true -Djava.library.path="$res" -cp ".:$res/*" koyomi.Hair26 "${1:-1}"
