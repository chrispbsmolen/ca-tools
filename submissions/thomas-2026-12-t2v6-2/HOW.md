# CA(61; 2, 22, 6), CA(64; 2, 23, 6) and CA(65; 2, 24, 6)

Submitted by email on 2026-12-19 by Ryan Thomas (SoupLabs, independent researcher).

Construction: row deletion and column extension of his earlier arrays, each followed by focused weighted tabu repair (tabu search for covering arrays as in Nurmela 2004). For CA(65; 2, 24, 6) the repair is interleaved with a zero-loss plateau walk.

Built from: all three descend from CA_62_2_21_6.txt of submissions/batzorig-2026-12-t2 (Lkhagvajargal Batzorig), through his CA(62; 2, 22, 6) in submissions/thomas-2026-12-t2v6. CA(61; 2, 22, 6) starts from that 62-row array, CA(64; 2, 23, 6) from the 61-row array, and CA(65; 2, 24, 6) from the 64-row array through a one-gap intermediate. The starting matrix of each successful run is records/<array>/start.txt.

Program: programs/engine_v01.cpp (the same source as the engine of thomas-2026-12-t2v6) and programs/plateau.cpp, which uses programs/engine.cpp. Replay from this folder:

    g++ -O3 -std=c++17 programs/engine_v01.cpp -o engine_v01
    ./engine_v01 61 22 6 500000 1563468223538716486 0 < records/CA_61_2_22_6/start.txt
    ./engine_v01 64 23 6 600000 553008732636284664 22 < records/CA_64_2_23_6/start.txt
    g++ -O3 -std=c++17 programs/plateau.cpp -o plateau
    ./plateau 65 24 6 1200000 735011 < records/CA_65_2_24_6/start.txt

The first output line is the missing count and step count, followed by the array. records/ also holds his result and verification records. The source is under the MIT license and the data under CC BY 4.0, as LICENSES.md says.

AI tools used: yes
