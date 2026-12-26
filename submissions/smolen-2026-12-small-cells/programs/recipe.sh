#!/bin/bash
# recipe.sh rebuilds the six arrays of this submission from scratch and compares each one with the file in this folder.
# Run from the submission folder inside a copy of the repository:   bash programs/recipe.sh
# Needs a C compiler (cc) and python3. About two minutes. Every search stops on a step count, so the result is the same on any machine.
set -eu -o pipefail
cd "$(dirname "$0")/.."
W=$(mktemp -d)
sha(){ if command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | cut -d' ' -f1; else shasum -a 256 "$1" | cut -d' ' -f1; fi; }
check(){ # built file, name of the file in this folder
  echo "output $(sha "$1") $2"
  if cmp -s "$1" "$2"; then echo "identical to $2"; else echo "DIFFERENT from $2"; exit 1; fi
}
echo "== recipe run"
for f in recipe.sh starter3g.c build_cyc.py ck_double.py qdcov2.c qd_develop.py symtabu.c; do echo "source $(sha programs/$f) programs/$f"; done
B=../../table/arrays/CA_15_2_20_3_fd13075b.txt
echo "input  $(sha $B) table/arrays/CA_15_2_20_3_fd13075b.txt"
echo "+ cc -O3 -o starter3g programs/starter3g.c"; cc -O3 -o "$W/starter3g" programs/starter3g.c
echo "+ cc -O3 -o qdcov2 programs/qdcov2.c";       cc -O3 -o "$W/qdcov2" programs/qdcov2.c
echo "+ cc -O3 -o symtabu programs/symtabu.c";     cc -O3 -o "$W/symtabu" programs/symtabu.c

echo "-- CA(45; 3, 14, 3)"
echo "+ starter3g 14 0 1 1"
"$W/starter3g" 14 0 1 1 > "$W/s14.txt"; cat "$W/s14.txt"; s14=$(head -1 "$W/s14.txt")
echo "+ python3 programs/build_cyc.py $s14 3 CA_45_3_14_3.txt"
python3 programs/build_cyc.py "$s14" 3 "$W/CA_45_3_14_3.txt" > /dev/null
check "$W/CA_45_3_14_3.txt" CA_45_3_14_3.txt

echo "-- CA(51; 3, 16, 3)"
echo "+ starter3g 16 0 1 1"
"$W/starter3g" 16 0 1 1 > "$W/s16.txt"; cat "$W/s16.txt"; s16=$(head -1 "$W/s16.txt")
echo "+ python3 programs/build_cyc.py $s16 3 CA_51_3_16_3.txt"
python3 programs/build_cyc.py "$s16" 3 "$W/CA_51_3_16_3.txt" > /dev/null
check "$W/CA_51_3_16_3.txt" CA_51_3_16_3.txt

echo "-- the same exhaustive search at the other lengths from 10 to 17 (no starter exists there)"
for m in 10 11 12 13 15 17; do echo "+ starter3g $m 0 1 1"; "$W/starter3g" $m 0 1 1; done

echo "-- CA(81; 3, 32, 3)"
echo "+ python3 programs/ck_double.py CA_51_3_16_3.txt table/arrays/CA_15_2_20_3_fd13075b.txt 16 3 CA_81_3_32_3.txt"
python3 programs/ck_double.py "$W/CA_51_3_16_3.txt" "$B" 16 3 "$W/CA_81_3_32_3.txt" > /dev/null
check "$W/CA_81_3_32_3.txt" CA_81_3_32_3.txt

echo "-- CA(102; 2, 6, 10)"
echo "+ qdcov2 2,2,2 2 6 12 1 200000n matrix_102.txt"
"$W/qdcov2" 2,2,2 2 6 12 1 200000n "$W/matrix_102.txt" 2>/dev/null | sed -e 's/ time=[0-9.]*s//' -e 's#FOUND -> .*#FOUND#'
echo "matrix $(sha "$W/matrix_102.txt")"; cat "$W/matrix_102.txt"
echo "+ python3 programs/qd_develop.py matrix_102.txt CA_102_2_6_10.txt"
python3 programs/qd_develop.py "$W/matrix_102.txt" "$W/CA_102_2_6_10.txt" > /dev/null
check "$W/CA_102_2_6_10.txt" CA_102_2_6_10.txt

echo "-- CA(109; 2, 7, 10)"
echo "+ qdcov2 3,3 1 7 12 1 5000000n matrix_109.txt"
"$W/qdcov2" 3,3 1 7 12 1 5000000n "$W/matrix_109.txt" 2>/dev/null | sed -e 's/ time=[0-9.]*s//' -e 's#FOUND -> .*#FOUND#'
echo "matrix $(sha "$W/matrix_109.txt")"; cat "$W/matrix_109.txt"
echo "+ python3 programs/qd_develop.py matrix_109.txt CA_109_2_7_10.txt"
python3 programs/qd_develop.py "$W/matrix_109.txt" "$W/CA_109_2_7_10.txt" > /dev/null
check "$W/CA_109_2_7_10.txt" CA_109_2_7_10.txt

echo "-- CA(22; 2, 9, 4)"
echo "+ symtabu 2 4 9 9 4 1 100000n CA_22_2_9_4.txt"
"$W/symtabu" 2 4 9 9 4 1 100000n "$W/CA_22_2_9_4.txt" | sed -e 's/ time=[0-9.]*s//' -e 's#FOUND -> .*#FOUND#'
check "$W/CA_22_2_9_4.txt" CA_22_2_9_4.txt

echo "all six arrays rebuilt and identical"
