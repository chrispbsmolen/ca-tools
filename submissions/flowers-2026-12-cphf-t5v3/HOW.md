Construction: Three-stage construction from scratch without starting arrays for the 14 strength-5, 3-symbol covering arrays (k=66..68 and k=71..81), following the three-stage CPHF + greedy + metaheuristic pipeline of Izquierdo-Marquez, Torres-Jimenez, Acevedo-Juarez and Avila-George 2018 (cphf-itaa2018). (1) Affine Galois-field covering perfect hash family (CPHF) search over GF(3)^5 with m=8 blocks (base N0 = 8*(3^5 - 3) + 3 = 1923 sharing the 3 constant rows) using multi-threaded PAWS/Tabu local search (Sherwood, Martirosyan and Colbourn 2006, cphf-smc2006). (2) Coordinate-descent greedy completion over uncovered 5-tuples (Sarkar and Colbourn 2019, twostage-sc2019). (3) Multi-row-drop pruning with exact joint-delta 2-cell + 1-cell PAWS/Tabu repair (Nurmela 2004, tabu-n2004) until 0 uncovered 5-tuples remain.

Built from: nothing (all 14 arrays constructed from scratch; no borrowed starting arrays and no withdrawn or Torres-Jimenez arrays).

Program: https://github.com/jareth89-gif/Syndicate-Sovereign-Ai-Systems (three-stage affine GF(3) CPHF m=8 + coordinate-descent greedy completion + PAWS/2-cell multi-row-drop tabu pruning; arrays exported as 0-based space-separated text).

AI tools used: yes
