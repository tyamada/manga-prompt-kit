set -eu
cd "$(dirname "$0")"
test "$#" -eq 3
test ! -e "$3/work"
python3 -B order.py "$2/work" "$3/work"
sh ../stage7-fix/export.sh "$3/work"
python3 -B verify.py "$1" "$2" "$3"
python3 -B coverage.py "$1" "$3"
python3 -B ../stage7/verify.py "$1" "$3/expanded/koyomi-bone-v1-integrated"
python3 -B regression.py "$1" "$2" "$3"
