set -eu
res="/Applications/Live2D Cubism 5.3/res"
clang++ -std=c++17 -O3 -fobjc-arc -framework Foundation -framework Metal -framework MetalKit Bench.mm "$res/libLive2DCubismCoreJNI.dylib" -Wl,-rpath,"$res" -o scratch/readmetal
DYLD_LIBRARY_PATH="$res" scratch/readmetal capture >scratch/gpu.log
python3 -B gpu.py
