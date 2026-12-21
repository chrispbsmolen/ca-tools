# Reproduce CA(12058; 3, 12, 22)

Jamie Aten · Astra & Fable · December 2026  
[Verified submission #315](https://github.com/chrispbsmolen/ca-tools/pull/315) · [Published matrix](https://github.com/chrispbsmolen/ca-tools/blob/main/submissions/aten-2026-12-t3v22/CA_12058_3_12_22.txt)

The three C++17 files generate the array from scratch using the standard library. Keep them together. The generator `conic.cpp` includes `orbits.cpp`, which includes `search.cpp`. Compile two executables as shown below. The three stages use the following seeds in order.

| Stage | Seed | Output | Rows |
|---|---:|---|---:|
| Construct and repair using fourfold symmetry | 6190 | `h_12060.txt` | 12,060 |
| Delete one row and repair | 7612 | `i_12059.txt` | 12,059 |
| Delete one more row and repair | 5544 | `j_12058.txt` | 12,058 |

## Exact commands

Run this block from the directory containing the three source files in a POSIX shell. It leaves binaries, intermediate arrays and the final result in a fresh temporary directory. The tested environment was Apple Clang 17.0.0 on arm64 macOS. Use these arguments and trusted inputs. The programs are research tools with fixed dimensions.

```sh
set -eu
src=$(pwd)
run=$(mktemp -d)
cd "$run"
c++ -O3 -std=c++17 "$src/conic.cpp" -o conic
c++ -O3 -std=c++17 "$src/search.cpp" -o search
./conic h_ 4 -1 12 22 6190 107 140000 -9 45 1
./search h_12060.txt i_ 0 0 7612 500000 -6 30 2 88
./search i_12059.txt j_ 0 0 5544 500000 -207 50 2 9
if command -v sha256sum >/dev/null 2>&1
then
    sha256sum j_12058.txt
else
    shasum -a 256 j_12058.txt
fi
if test -f "$src/../CA_12058_3_12_22.txt"
then
    cmp j_12058.txt "$src/../CA_12058_3_12_22.txt"
fi
printf 'Output directory %s\n' "$run"
cd "$src"
```

The expected SHA-256 of `j_12058.txt` is `a2c017f9adad31f33101f27f27ce5a05193e8671bda5d44a3fa491a5880ea8ea`. In the submission folder, `cmp` also checks the generated file against the listed array byte for byte. The file has 12,058 lines, each with 12 integers from 0 to 21. To check coverage with the repository verifier from the output directory, run `ca_verify j_12058.txt 3 22 2` with the compiled verifier on your PATH.

## Construction and attribution

The generator evaluates affine functions on 12 points of a conic over the field of order 23. It treats zero entries as free, removes 107 rows in symmetry orbits and repairs the array over 22 symbols. The two subsequent runs each remove and repair a single row using tabu search.

Separate experiments used projections of the [14-column array credited to Craig Vander Galien and Bai XunDi](https://github.com/chrispbsmolen/ca-tools/pull/272). The commands above use no external input array. Related methods include [orthogonal arrays](https://doi.org/10.1214/aoms/1177729387), [symbol fusion](https://doi.org/10.1016/j.dam.2010.03.008), [post-optimization](https://doi.org/10.1016/j.ejc.2012.07.017) and [tabu search](https://doi.org/10.1016/S0166-218X(03)00291-9).

AI tools used: yes. Jamie Aten directed the search. OpenAI Codex generated the C++ implementation and ran the experiments. Claude separately checked the resulting array.

## License

The three C++ files and these reproduction instructions are offered under the [MIT License](LICENSE-MIT.txt) to the extent of the rights held by Jamie Aten. The published array remains under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) under the [table’s data policy](https://github.com/chrispbsmolen/ca-tools/blob/main/LICENSE-DATA).
