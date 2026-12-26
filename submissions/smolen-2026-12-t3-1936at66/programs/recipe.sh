#!/bin/sh
# Rebuild CA(66; 3, 1936, 2) from nothing. Run from the repository root:
#   sh submissions/smolen-2026-12-t3-1936at66/programs/recipe.sh
# Needs a C compiler (gcc or clang, for the 128-bit integers of build.c).
# Deterministic: no random numbers, no time limits, no input array.
set -e
S=submissions/smolen-2026-12-t3-1936at66/programs
sha() { if command -v sha256sum >/dev/null 2>&1; then sha256sum "$@"; else shasum -a 256 "$@"; fi; }
D=$(mktemp -d)
echo "program sources"
sha $S/search.c $S/build.c
echo "compiler: $(cc --version | head -1)"
echo "+ cc -O2 -o search search.c"
cc -O2 -o $D/search $S/search.c
echo "+ cc -O2 -o build build.c"
cc -O2 -o $D/build $S/build.c
cd $D
echo "+ ./search 11 0 1 2 4 7 classes.txt"
./search 11 0 1 2 4 7 classes.txt
sha classes.txt
echo "+ ./build classes.txt CA_66_3_1936_2.txt"
./build classes.txt CA_66_3_1936_2.txt
sha CA_66_3_1936_2.txt
echo "output in $D"
