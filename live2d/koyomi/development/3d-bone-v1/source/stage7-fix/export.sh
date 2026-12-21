set -eu
sed 's/f.setOpacity(1);/f.setOpacity(id.startsWith("Gate") \&\& Math.abs(key.values[i])>.0005f ? 0 : 1);/' ../stage6/Integrated.java > "$1/Integrated.java"
sed 's|"$src/Integrated.java"|"$PWD/Integrated.java"|' ../stage6/export.sh > "$1/run.sh"
sh "$1/run.sh" "$1"
